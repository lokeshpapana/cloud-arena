#!/usr/bin/env python3
"""
Cloud Arena Proxy Server
Routes HTTP registry API and proxies WebSocket to Godot
Runs on single port (required for Render.com free tier)

URL Routing:
- /registry/* → Room registry HTTP API (handled here)
- /* (WebSocket) → Godot game server (proxied to internal port)
"""

import json
import time
import threading
import os
import socket
import select
import hashlib
import base64
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
from socketserver import ThreadingMixIn

# In-memory room registry
rooms = {}
rooms_lock = threading.Lock()
ROOM_EXPIRY_SECONDS = 600

# Godot server internal port
GODOT_PORT = int(os.environ.get('GODOT_PORT', 10001))


class ProxyHandler(BaseHTTPRequestHandler):
    """Handle HTTP API and proxy WebSocket to Godot"""
    
    protocol_version = 'HTTP/1.1'
    
    def log_message(self, format, *args):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {format % args}")
    
    def _set_headers(self, status=200, content_type='application/json', content_length=0):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(content_length))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_OPTIONS(self):
        """Handle CORS preflight"""
        self._set_headers(200, 'application/json', 0)
    
    def do_GET(self):
        """Handle GET - Registry API or WebSocket proxy"""
        path = urlparse(self.path).path
        
        # Check for WebSocket upgrade
        if self.headers.get('Upgrade', '').lower() == 'websocket':
            self._proxy_websocket()
            return
        
        # Health check
        if path == '/' or path == '/health':
            response = b'OK - Cloud Arena Proxy'
            self._set_headers(200, 'text/plain', len(response))
            self.wfile.write(response)
            self.wfile.flush()
            return
        
        # Registry: Get room by code
        if path.startswith('/registry/rooms/') and len(path.split('/')) == 4:
            code = path.split('/')[-1]
            self._handle_room_lookup(code)
            return
        
        # Registry: List rooms
        if path == '/registry/rooms':
            self._handle_list_rooms()
            return
        
        # Unknown
        response = json.dumps({'ok': False, 'error': 'Not found'}).encode()
        self._set_headers(404, 'application/json', len(response))
        self.wfile.write(response)
        self.wfile.flush()
    
    def do_POST(self):
        """Handle POST - Registry API or ignore unknown endpoints"""
        path = urlparse(self.path).path
        print(f"[PROXY] POST {path} from {self.client_address[0]}")
        
        if path == '/registry/rooms/register':
            self._handle_room_register()
        elif path == '/registry/rooms/heartbeat':
            self._handle_room_heartbeat()
        elif path == '/registry/rooms/unregister':
            self._handle_room_unregister()
        elif path in ['/api/ingest', '/api/commands']:
            # Consume request body to avoid corrupting the connection
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length > 0:
                self.rfile.read(content_length)
            # Return 404 silently for telemetry endpoints (not supported)
            response = json.dumps({'ok': False, 'error': 'Not found'}).encode()
            self._set_headers(404, 'application/json', len(response))
            self.wfile.write(response)
            self.wfile.flush()
        else:
            # Consume request body for unknown endpoints
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length > 0:
                self.rfile.read(content_length)
            print(f"[PROXY] Unknown POST path: {path}")
            response = json.dumps({'ok': False, 'error': 'Not found'}).encode()
            self._set_headers(404, 'application/json', len(response))
            self.wfile.write(response)
            self.wfile.flush()
    
    def _proxy_websocket(self):
        """
        Proxy WebSocket connection to Godot server.
        
        Requirements:
        1. Send ONE WebSocket upgrade request to Godot with ALL required headers.
        2. Preserve client path and query parameters.
        3. Read complete response without losing bytes.
        4. Validate HTTP 101, Upgrade: websocket, Connection: Upgrade.
        5. Validate Sec-WebSocket-Accept against client key (RFC 6455).
        6. NEVER fabricate a response if Godot rejects the connection.
        7. Forward Godot's original response exactly once.
        """
        godot_sock = None
        try:
            # Validate client has required WebSocket key
            client_key = self.headers.get('Sec-WebSocket-Key', '')
            if not client_key:
                print("[PROXY] ERROR: Client missing Sec-WebSocket-Key header")
                self.send_error(400, "Bad Request - Missing Sec-WebSocket-Key")
                return
            
            # Connect to Godot server
            godot_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            godot_sock.settimeout(10.0)
            try:
                godot_sock.connect(('127.0.0.1', GODOT_PORT))
            except (socket.timeout, ConnectionRefusedError, OSError) as e:
                print(f"[PROXY] ERROR: Cannot connect to Godot at 127.0.0.1:{GODOT_PORT}: {e}")
                self.send_error(502, "Bad Gateway - Godot unavailable")
                return
            
            print(f"[PROXY] Connected to Godot at 127.0.0.1:{GODOT_PORT}")
            
            # Build WebSocket upgrade request with ALL required headers (RFC 6455)
            # Preserve client's path and query parameters exactly
            request_parts = [
                f"{self.command} {self.path} HTTP/1.1",
                "Host: 127.0.0.1",
                "Upgrade: websocket",
                "Connection: Upgrade",
            ]
            
            # Copy all client headers except Host (which we control)
            for header_name, header_value in self.headers.items():
                if header_name.lower() not in ('host', 'connection', 'upgrade'):
                    request_parts.append(f"{header_name}: {header_value}")
            
            # Build final request
            request_str = "\r\n".join(request_parts) + "\r\n\r\n"
            request_bytes = request_str.encode('utf-8')
            
            print(f"[PROXY] Sending WebSocket upgrade request to Godot:")
            for line in request_str.split('\r\n'):
                if line:
                    print(f"[PROXY]   > {line}")
            
            # Send request
            try:
                godot_sock.sendall(request_bytes)
            except (socket.timeout, BrokenPipeError) as e:
                print(f"[PROXY] ERROR: Failed to send request to Godot: {e}")
                self.send_error(502, "Bad Gateway - Send failed")
                return
            
            # Read Godot response headers (up to \r\n\r\n)
            print("[PROXY] Waiting for Godot response...")
            godot_response = b""
            header_terminator = b"\r\n\r\n"
            max_header_size = 16384  # Reasonable limit for HTTP headers
            
            while len(godot_response) < max_header_size:
                try:
                    chunk = godot_sock.recv(4096)
                    if not chunk:
                        print("[PROXY] ERROR: Godot closed connection (no response)")
                        self.send_error(502, "Bad Gateway - Godot rejected connection")
                        return
                    godot_response += chunk
                    
                    if header_terminator in godot_response:
                        break
                        
                except socket.timeout:
                    print("[PROXY] ERROR: Timeout waiting for Godot response")
                    self.send_error(502, "Bad Gateway - Godot timeout")
                    return
            
            if header_terminator not in godot_response:
                print(f"[PROXY] ERROR: Godot response incomplete (got {len(godot_response)} bytes, no \\r\\n\\r\\n)")
                self.send_error(502, "Bad Gateway - Invalid response")
                return
            
            print(f"[PROXY] Received Godot response ({len(godot_response)} bytes)")
            
            # Split headers from any WebSocket frames received
            header_end = godot_response.find(header_terminator)
            response_headers_bytes = godot_response[:header_end + len(header_terminator)]
            response_frames = godot_response[header_end + len(header_terminator):]
            
            # Parse response headers
            headers_str = godot_response[:header_end].decode('utf-8', errors='ignore')
            header_lines = headers_str.split('\r\n')
            
            print(f"[PROXY] Godot response headers:")
            for line in header_lines:
                if line:
                    print(f"[PROXY]   < {line}")
            
            # VALIDATE: Status line must contain 101
            status_line = header_lines[0] if header_lines else ""
            if "101" not in status_line:
                print(f"[PROXY] ERROR: Godot did not return 101 Switching Protocols: {status_line}")
                self.send_error(502, "Bad Gateway - No 101 response")
                return
            
            # VALIDATE: Must have Upgrade: websocket header
            has_upgrade_websocket = False
            for header_line in header_lines[1:]:
                if ':' in header_line:
                    name, value = header_line.split(':', 1)
                    if name.lower().strip() == 'upgrade' and 'websocket' in value.lower():
                        has_upgrade_websocket = True
                        print(f"[PROXY] Validated: {header_line}")
                        break
            
            if not has_upgrade_websocket:
                print("[PROXY] ERROR: Godot response missing 'Upgrade: websocket' header")
                self.send_error(502, "Bad Gateway - Missing Upgrade header")
                return
            
            # VALIDATE: Must have Connection: Upgrade header
            has_connection_upgrade = False
            for header_line in header_lines[1:]:
                if ':' in header_line:
                    name, value = header_line.split(':', 1)
                    if name.lower().strip() == 'connection' and 'upgrade' in value.lower():
                        has_connection_upgrade = True
                        print(f"[PROXY] Validated: {header_line}")
                        break
            
            if not has_connection_upgrade:
                print("[PROXY] ERROR: Godot response missing 'Connection: Upgrade' header")
                self.send_error(502, "Bad Gateway - Missing Connection header")
                return
            
            # VALIDATE: Sec-WebSocket-Accept must be present and correct
            godot_accept = None
            for header_line in header_lines[1:]:
                if ':' in header_line:
                    name, value = header_line.split(':', 1)
                    if name.lower().strip() == 'sec-websocket-accept':
                        godot_accept = value.strip()
                        break
            
            if not godot_accept:
                print("[PROXY] ERROR: Godot response missing 'Sec-WebSocket-Accept' header")
                print("[PROXY] NEVER fabricate a successful handshake - connection FAILED")
                self.send_error(502, "Bad Gateway - Missing Accept header")
                return
            
            # Calculate expected Accept (RFC 6455)
            magic = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
            expected_accept = base64.b64encode(
                hashlib.sha1((client_key + magic).encode()).digest()
            ).decode('ascii')
            
            if godot_accept != expected_accept:
                print(f"[PROXY] ERROR: Sec-WebSocket-Accept validation FAILED")
                print(f"[PROXY]   Expected: {expected_accept}")
                print(f"[PROXY]   Got:      {godot_accept}")
                self.send_error(502, "Bad Gateway - Accept mismatch")
                return
            
            print(f"[PROXY] Validated Sec-WebSocket-Accept: {godot_accept}")
            
            # All validations passed - forward Godot's ORIGINAL response (never modified)
            print(f"[PROXY] WebSocket handshake VALID - forwarding Godot response to client")
            try:
                self.wfile.write(response_headers_bytes)
                self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError) as e:
                print(f"[PROXY] ERROR: Cannot send response to client: {e}")
                return
            
            print(f"[PROXY] Forwarded headers to client, {len(response_frames)} buffered frame bytes")
            
            # Start bidirectional frame forwarding
            print("[PROXY] Starting bidirectional WebSocket frame proxy")
            self._bidirectional_proxy(self.connection, godot_sock, response_frames)
            
        except Exception as e:
            print(f"[PROXY] WebSocket proxy exception: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            try:
                self.send_error(502, "Bad Gateway")
            except:
                pass
        finally:
            if godot_sock:
                try:
                    godot_sock.close()
                except:
                    pass
    
    def _bidirectional_proxy(self, client, server, initial_frames=b""):
        """
        Proxy WebSocket frames between client and server.
        
        Preserves every byte in WebSocket frames without interpretation.
        """
        print("[PROXY] Bidirectional proxy started")
        frames_proxied = [0, 0]  # [client->server, server->client]
        
        try:
            # Forward any frames buffered during header parsing
            if initial_frames:
                print(f"[PROXY] Forwarding {len(initial_frames)} pre-buffered bytes from server to client")
                client.sendall(initial_frames)
                frames_proxied[1] += 1
            
            while True:
                readable, _, exceptional = select.select([client, server], [], [client, server], 1.0)
                
                if exceptional:
                    print("[PROXY] Exception on sockets, closing")
                    break
                
                for sock in readable:
                    try:
                        data = sock.recv(4096)
                        if not data:
                            print("[PROXY] Socket closed by remote end")
                            return
                        
                        # Preserve every byte without interpretation
                        if sock is client:
                            server.sendall(data)
                            frames_proxied[0] += 1
                        else:
                            client.sendall(data)
                            frames_proxied[1] += 1
                            
                    except (BrokenPipeError, ConnectionResetError) as e:
                        print(f"[PROXY] Connection broken: {e}")
                        return
                    except Exception as e:
                        print(f"[PROXY] Error proxying data: {e}")
                        return
                        
        except Exception as e:
            print(f"[PROXY] Bidirectional proxy error: {e}")
        finally:
            print(f"[PROXY] Bidirectional proxy ended (proxied {frames_proxied[0]} client->server, {frames_proxied[1]} server->client packets)")
            try:
                client.close()
            except:
                pass
            try:
                server.close()
            except:
                pass
    
    def _handle_room_lookup(self, code):
        """Look up room by code"""
        with rooms_lock:
            room = rooms.get(code)
            if room and (time.time() - room['last_heartbeat']) < ROOM_EXPIRY_SECONDS:
                response = json.dumps({
                    'ok': True,
                    'code': code,
                    'host': room['host_ip'],
                    'port': room['port'],
                    'host_name': room['host_name'],
                    'players': room['current_players'],
                    'max_players': room['max_players']
                }).encode()
                self._set_headers(200, 'application/json', len(response))
                self.wfile.write(response)
                self.wfile.flush()
            else:
                if room:
                    del rooms[code]
                response = json.dumps({
                    'ok': False,
                    'error': 'Room not found'
                }).encode()
                self._set_headers(404, 'application/json', len(response))
                self.wfile.write(response)
                self.wfile.flush()
    
    def _handle_list_rooms(self):
        """List all active rooms"""
        with rooms_lock:
            now = time.time()
            expired = [code for code, room in rooms.items() 
                      if (now - room['last_heartbeat']) >= ROOM_EXPIRY_SECONDS]
            for code in expired:
                del rooms[code]
            
            active_rooms = [
                {
                    'code': code,
                    'host_name': room['host_name'],
                    'players': room['current_players'],
                    'max_players': room['max_players']
                }
                for code, room in rooms.items()
            ]
            
            response = json.dumps({
                'ok': True,
                'rooms': active_rooms,
                'count': len(active_rooms)
            }).encode()
            self._set_headers(200, 'application/json', len(response))
            self.wfile.write(response)
            self.wfile.flush()
    
    def _handle_room_register(self):
        """Register room"""
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length)
        
        try:
            data = json.loads(body.decode())
            code = str(data.get('code', '')).strip()
            
            if not code or len(code) != 6 or not code.isdigit():
                response = json.dumps({
                    'ok': False,
                    'error': 'Invalid room code (must be 6 digits)'
                }).encode()
                self._set_headers(400, 'application/json', len(response))
                self.wfile.write(response)
                return
            
            host_ip = data.get('host_ip', self.client_address[0])
            
            with rooms_lock:
                rooms[code] = {
                    'code': code,
                    'host_ip': host_ip,
                    'port': int(data.get('port', 10000)),
                    'host_name': str(data.get('host_name', 'Unknown')),
                    'created_at': time.time(),
                    'last_heartbeat': time.time(),
                    'max_players': int(data.get('max_players', 8)),
                    'current_players': int(data.get('current_players', 1))
                }
            
            print(f"[ROOM] Registered: {code} by {host_ip}")
            
            response_body = json.dumps({
                'ok': True,
                'code': code,
                'message': 'Room registered'
            })
            response_bytes = response_body.encode()
            
            print(f"[PROXY] Sending response:")
            print(f"[PROXY]   Body: {response_body}")
            print(f"[PROXY]   Size: {len(response_bytes)} bytes")
            print(f"[PROXY]   Setting Content-Length: {len(response_bytes)}")
            
            self._set_headers(200, 'application/json', len(response_bytes))
            self.wfile.write(response_bytes)
            self.wfile.flush()
            
            print(f"[PROXY] Response sent and flushed")
        except Exception as e:
            print(f"[ERROR] Register failed: {e}")
            response = json.dumps({
                'ok': False,
                'error': str(e)
            }).encode()
            self._set_headers(500, 'application/json', len(response))
            self.wfile.write(response)
    
    def _handle_room_heartbeat(self):
        """Update heartbeat"""
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length)
        
        try:
            data = json.loads(body.decode())
            code = str(data.get('code', '')).strip()
            
            with rooms_lock:
                if code in rooms:
                    rooms[code]['last_heartbeat'] = time.time()
                    rooms[code]['current_players'] = int(data.get('current_players', 
                                                                   rooms[code]['current_players']))
                    response = json.dumps({'ok': True}).encode()
                    self._set_headers(200, 'application/json', len(response))
                    self.wfile.write(response)
                    self.wfile.flush()
                else:
                    response = json.dumps({
                        'ok': False,
                        'error': 'Room not found'
                    }).encode()
                    self._set_headers(404, 'application/json', len(response))
                    self.wfile.write(response)
                    self.wfile.flush()
        except Exception as e:
            response = json.dumps({'ok': False, 'error': str(e)}).encode()
            self._set_headers(500, 'application/json', len(response))
            self.wfile.write(response)
            self.wfile.flush()
    
    def _handle_room_unregister(self):
        """Unregister room"""
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length)
        
        try:
            data = json.loads(body.decode())
            code = str(data.get('code', '')).strip()
            
            with rooms_lock:
                if code in rooms:
                    del rooms[code]
                    print(f"[ROOM] Unregistered: {code}")
                    response = json.dumps({'ok': True}).encode()
                    self._set_headers(200, 'application/json', len(response))
                    self.wfile.write(response)
                    self.wfile.flush()
                else:
                    response = json.dumps({'ok': False, 'error': 'Not found'}).encode()
                    self._set_headers(404, 'application/json', len(response))
                    self.wfile.write(response)
                    self.wfile.flush()
        except Exception as e:
            response = json.dumps({'ok': False, 'error': str(e)}).encode()
            self._set_headers(500, 'application/json', len(response))
            self.wfile.write(response)
            self.wfile.flush()


class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True


def cleanup_expired_rooms():
    """Background cleanup"""
    while True:
        time.sleep(60)
        now = time.time()
        with rooms_lock:
            expired = [code for code, room in rooms.items() 
                      if (now - room['last_heartbeat']) >= ROOM_EXPIRY_SECONDS]
            for code in expired:
                print(f"[ROOM] Expired: {code}")
                del rooms[code]


def run_proxy():
    """Run proxy server"""
    port = int(os.environ.get('PORT', 10000))
    
    print(f"[PROXY] Cloud Arena Proxy Server")
    print(f"[PROXY] Port: {port}")
    print(f"[PROXY] Registry: /registry/*")
    print(f"[PROXY] Game WebSocket: / (proxied to :{GODOT_PORT})")
    
    # Start cleanup thread
    threading.Thread(target=cleanup_expired_rooms, daemon=True).start()
    
    # Start server
    server = ThreadedHTTPServer(('', port), ProxyHandler)
    
    print(f"[PROXY] Ready!")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[PROXY] Shutting down...")
        server.shutdown()


if __name__ == '__main__':
    run_proxy()
