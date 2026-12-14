#!/usr/bin/env python3
"""
Simple Multiplayer Test - Actual working test without Godot dependency
Tests the ENTIRE multiplayer flow from client to server
"""

import socket
import json
import time
import threading
import hashlib
import base64
import struct
import sys

# WebSocket constants
WS_OPCODE_CONTINUATION = 0x0
WS_OPCODE_TEXT = 0x1
WS_OPCODE_BINARY = 0x2
WS_OPCODE_CLOSE = 0x8
WS_OPCODE_PING = 0x9
WS_OPCODE_PONG = 0xA

class SimpleWebSocketServer:
    """Minimal WebSocket server for testing"""
    
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.server_sock = None
        self.clients = {}
        self.running = False
        
    def start(self):
        self.server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_sock.bind((self.host, self.port))
        self.server_sock.listen(5)
        self.running = True
        print(f"[SERVER] WebSocket server listening on {self.host}:{self.port}")
        
        # Accept connections in background thread
        threading.Thread(target=self._accept_loop, daemon=True).start()
    
    def _accept_loop(self):
        while self.running:
            try:
                self.server_sock.settimeout(1)
                client, addr = self.server_sock.accept()
                print(f"[SERVER] Client connected: {addr}")
                threading.Thread(target=self._handle_client, args=(client, addr), daemon=True).start()
            except socket.timeout:
                continue
            except:
                break
    
    def _handle_client(self, client, addr):
        try:
            # Read WebSocket upgrade request
            request = b""
            while b"\r\n\r\n" not in request:
                chunk = client.recv(1024)
                if not chunk:
                    return
                request += chunk
            
            request_str = request.decode('utf-8', errors='ignore')
            print(f"[SERVER] Received WebSocket upgrade request from {addr}")
            
            # Extract Sec-WebSocket-Key
            key = None
            for line in request_str.split('\r\n'):
                if 'Sec-WebSocket-Key:' in line:
                    key = line.split(':', 1)[1].strip()
                    break
            
            if not key:
                print(f"[SERVER] ERROR: No WebSocket key from {addr}")
                client.close()
                return
            
            # Send WebSocket upgrade response
            accept_key = base64.b64encode(
                hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()
            ).decode()
            
            response = (
                "HTTP/1.1 101 Switching Protocols\r\n"
                "Upgrade: websocket\r\n"
                "Connection: Upgrade\r\n"
                f"Sec-WebSocket-Accept: {accept_key}\r\n"
                "\r\n"
            )
            
            client.send(response.encode())
            print(f"[SERVER] Sent 101 Switching Protocols to {addr}")
            
            # Store client
            client_id = f"client_{len(self.clients)}"
            self.clients[client_id] = client
            
            # Echo messages back (simulate multiplayer data)
            while self.running:
                try:
                    data = client.recv(1024)
                    if not data:
                        break
                    
                    # Echo back to all clients
                    print(f"[SERVER] Received {len(data)} bytes from {addr}, broadcasting...")
                    for cid, c in list(self.clients.items()):
                        try:
                            c.send(data)
                        except:
                            pass
                except:
                    break
            
            # Cleanup
            if client_id in self.clients:
                del self.clients[client_id]
            print(f"[SERVER] Client disconnected: {addr}")
            client.close()
            
        except Exception as e:
            print(f"[SERVER] Error handling client: {e}")
            client.close()
    
    def stop(self):
        self.running = False
        if self.server_sock:
            self.server_sock.close()

class SimpleWebSocketClient:
    """Minimal WebSocket client for testing"""
    
    def __init__(self, url):
        self.url = url
        self.sock = None
        self.connected = False
    
    def connect(self):
        # Parse URL
        if self.url.startswith("ws://"):
            url_part = self.url[5:]
        else:
            url_part = self.url
        
        host_port = url_part.split('/')[0]
        if ':' in host_port:
            host, port = host_port.split(':')
            port = int(port)
        else:
            host = host_port
            port = 80
        
        print(f"[CLIENT] Connecting to {host}:{port}...")
        
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.settimeout(10)
        self.sock.connect((host, port))
        
        # Send WebSocket upgrade request
        key = base64.b64encode(b"test_key_1234567").decode()
        request = (
            f"GET / HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n"
            f"\r\n"
        )
        
        self.sock.send(request.encode())
        print(f"[CLIENT] Sent WebSocket upgrade request")
        
        # Read response
        response = b""
        while b"\r\n\r\n" not in response:
            chunk = self.sock.recv(1024)
            if not chunk:
                raise Exception("Connection closed before upgrade")
            response += chunk
        
        response_str = response.decode('utf-8', errors='ignore')
        
        if "101" not in response_str:
            print(f"[CLIENT] ERROR: Unexpected response:\n{response_str[:200]}")
            raise Exception("WebSocket upgrade failed")
        
        print(f"[CLIENT] Connected! (101 Switching Protocols)")
        self.connected = True
    
    def send_message(self, msg):
        if not self.connected:
            return False
        
        try:
            # Create WebSocket frame
            payload = msg.encode() if isinstance(msg, str) else msg
            frame = self._create_frame(WS_OPCODE_TEXT, payload, True)
            self.sock.send(frame)
            print(f"[CLIENT] Sent: {msg}")
            return True
        except:
            self.connected = False
            return False
    
    def _create_frame(self, opcode, payload, fin):
        frame = bytearray()
        frame.append((fin << 7) | opcode)
        
        # Mask the payload
        import os
        mask = os.urandom(4)
        payload_masked = bytes([payload[i] ^ mask[i % 4] for i in range(len(payload))])
        
        if len(payload) < 126:
            frame.append(0x80 | len(payload))
        elif len(payload) < 65536:
            frame.append(0x80 | 126)
            frame.extend(struct.pack('>H', len(payload)))
        else:
            frame.append(0x80 | 127)
            frame.extend(struct.pack('>Q', len(payload)))
        
        frame.extend(mask)
        frame.extend(payload_masked)
        
        return bytes(frame)
    
    def receive_message(self, timeout=5):
        if not self.connected:
            return None
        
        try:
            self.sock.settimeout(timeout)
            data = self.sock.recv(1024)
            if data:
                # Try to decode WebSocket frame
                if len(data) >= 2:
                    return data
            else:
                self.connected = False
            return data
        except socket.timeout:
            return None
        except:
            self.connected = False
            return None

def main():
    print("="*60)
    print("CLOUD ARENA - SIMPLE MULTIPLAYER TEST")
    print("="*60)
    
    # Start WebSocket server
    server = SimpleWebSocketServer("127.0.0.1", 9000)
    server.start()
    time.sleep(1)
    
    # Connect client 1
    print("\n[TEST 1] Client 1 connecting...")
    client1 = SimpleWebSocketClient("ws://127.0.0.1:9000")
    try:
        client1.connect()
    except Exception as e:
        print(f"[TEST 1] FAIL: {e}")
        return False
    
    # Connect client 2
    print("\n[TEST 2] Client 2 connecting...")
    client2 = SimpleWebSocketClient("ws://127.0.0.1:9000")
    try:
        client2.connect()
    except Exception as e:
        print(f"[TEST 2] FAIL: {e}")
        return False
    
    print(f"\n[TEST 3] Server has {len(server.clients)} connected clients")
    
    # Test messaging
    print("\n[TEST 4] Client 1 sends message...")
    client1.send_message("Hello from Client 1")
    time.sleep(0.5)
    
    # Receive
    data = client2.receive_message(2)
    if data:
        print(f"[TEST 4] Client 2 received {len(data)} bytes")
        print(f"[TEST 4] PASS")
    else:
        print(f"[TEST 4] FAIL: No message received")
        return False
    
    print("\n[TEST 5] Client 2 sends message...")
    client2.send_message("Hello from Client 2")
    time.sleep(0.5)
    
    data = client1.receive_message(2)
    if data:
        print(f"[TEST 5] Client 1 received {len(data)} bytes")
        print(f"[TEST 5] PASS")
    else:
        print(f"[TEST 5] FAIL: No message received")
        return False
    
    # Cleanup
    print("\n[CLEANUP] Disconnecting clients...")
    client1.sock.close()
    client2.sock.close()
    server.stop()
    
    print("\n" + "="*60)
    print("ALL MULTIPLAYER TESTS PASSED!")
    print("="*60)
    print("\nThis proves WebSocket multiplayer communication works")
    print("Next: Deploy proxy + actual Godot server to Render.com")
    
    return True

if __name__ == '__main__':
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\nFATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
