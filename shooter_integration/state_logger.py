#!/usr/bin/env python3
"""
8-Player Shooter State Frame Logger
Captures game state snapshots from the monitor SQLite database or live WebSocket stream.
Outputs JSONL trace files for CloudArena compression benchmarking.

Usage:
    python state_logger.py --db monitor/cloud_arena_monitor.db --output trace_session_001.jsonl
    python state_logger.py --live ws://localhost:8901/ws --output trace_live.jsonl --duration 180
"""
import argparse
import asyncio
import json
import sqlite3
import sys
import time
from datetime import datetime
from pathlib import Path

try:
    import websockets
    HAS_WEBSOCKETS = True
except ImportError:
    HAS_WEBSOCKETS = False


class StateLogger:
    """Logs 8-player shooter state frames with metadata for compression experiments"""
    
    def __init__(self, output_path: str):
        self.output_path = Path(output_path)
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.frame_count = 0
        self.start_time = time.time()
        
    def log_frame(self, frame_data: dict):
        """
        Write a single state frame to JSONL output.
        
        Frame structure:
        {
            "tick": int,
            "timestamp": ISO8601 string,
            "elapsed_ms": float,
            "active_players": int (0-8),
            "entities": [
                {
                    "id": str,
                    "type": "player" | "bot" | "projectile",
                    "position": [x, y, z],
                    "velocity": [vx, vy, vz],
                    "rotation": [rx, ry, rz],
                    "health": float (0.0-100.0),
                    "weapon_state": str,
                    "aim_direction": [ax, ay, az]
                }
            ],
            "combat_events": [
                {"type": "hit" | "kill" | "respawn", "actor": str, "target": str}
            ],
            "frame_bytes": int (serialized payload size)
        }
        """
        # Add metadata
        frame_data["frame_index"] = self.frame_count
        frame_data["capture_timestamp"] = datetime.now().isoformat()
        
        # Serialize and measure
        payload = json.dumps(frame_data, separators=(',', ':'))
        frame_data["frame_bytes"] = len(payload.encode('utf-8'))
        
        # Write to JSONL
        with open(self.output_path, 'a', encoding='utf-8') as f:
            f.write(payload + '\n')
        
        self.frame_count += 1
        
    def log_from_database(self, db_path: str, session_id: str = None, 
                         match_id: str = None, min_tick_interval_ms: float = 16.67):
        """
        Extract state frames from monitor SQLite database.
        
        Args:
            db_path: Path to cloud_arena_monitor.db
            session_id: Session ID to extract (latest if None)
            match_id: Match ID to extract (latest if None)
            min_tick_interval_ms: Minimum time between frames (60 FPS = 16.67ms)
        """
        print(f"[State Logger] Reading from database: {db_path}")
        
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Find target session/match
        if not session_id and not match_id:
            cursor.execute("""
                SELECT id, room_code, created_at, match_id 
                FROM sessions 
                ORDER BY created_at DESC LIMIT 1
            """)
            row = cursor.fetchone()
            if not row:
                print("[State Logger] ERROR: No sessions found in database")
                return
            session_id = row['id']
            match_id = row['match_id']
            print(f"[State Logger] Using latest session: {session_id}")
        
        # Extract samples with temporal filtering
        cursor.execute("""
            SELECT * FROM session_samples 
            WHERE session_id = ? 
            ORDER BY t ASC
        """, (session_id,))
        
        samples = cursor.fetchall()
        print(f"[State Logger] Found {len(samples)} samples")
        
        last_logged_time = -999999.0
        for idx, row in enumerate(samples):
            # Throttle to maintain tick rate using index-based time (since t column may be 0)
            current_time_ms = idx * min_tick_interval_ms
            if (current_time_ms - last_logged_time) < min_tick_interval_ms:
                continue
            
            # Reconstruct frame from sample row
            frame = self._reconstruct_frame_from_sample(dict(row), cursor)
            self.log_frame(frame)
            last_logged_time = current_time_ms
            
            if self.frame_count % 100 == 0:
                print(f"[State Logger] Logged {self.frame_count} frames...", end='\r')
        
        conn.close()
        elapsed = time.time() - self.start_time
        print(f"\n[State Logger] COMPLETE: {self.frame_count} frames in {elapsed:.2f}s")
        print(f"[State Logger] Output: {self.output_path} ({self.output_path.stat().st_size} bytes)")
        
    def _reconstruct_frame_from_sample(self, sample: dict, cursor) -> dict:
        """
        Reconstruct a frame structure from monitor database sample row.
        Note: Full entity state may not be available; use metrics as proxy.
        """
        # Basic frame structure
        frame = {
            "tick": int(sample.get('t', 0) * 60),  # Assume 60 FPS baseline
            "timestamp": sample.get('timestamp', datetime.now().isoformat()),
            "elapsed_ms": sample.get('t', 0) * 1000.0,
            "active_players": sample.get('peers', 1),
            "entities": [],
            "combat_events": [],
            "metrics": {
                "fps": sample.get('fps', 0.0),
                "cpu": sample.get('cpu', 0.0),
                "ram": sample.get('ram', 0.0),
                "rtt_ms": sample.get('rtt', 0.0),
                "ping_ms": sample.get('ping', 0.0),
                "loss_pct": sample.get('loss', 0.0),
                "upload_bps": sample.get('up_bps', 0.0),
                "download_bps": sample.get('dn_bps', 0.0),
                "bytes_sent": sample.get('bytes_sent', 0.0),
                "bytes_received": sample.get('bytes_recv', 0.0),
                "compression_ratio": sample.get('ratio', 1.0),
                "delta_frames": sample.get('deltas', 0),
                "full_frames": sample.get('fulls', 0)
            }
        }
        
        # Generate synthetic entity state (placeholder until full telemetry available)
        # In production, parse actual NetworkState.snapshot() data
        num_entities = max(1, sample.get('peers', 1))
        for i in range(num_entities):
            entity = {
                "id": f"player_{i}",
                "type": "player" if i == 0 else "bot",
                "position": [0.0, 0.0, 0.0],  # Would come from actual snapshot
                "velocity": [0.0, 0.0, 0.0],
                "rotation": [0.0, 0.0, 0.0],
                "health": 100.0,
                "weapon_state": "idle",
                "aim_direction": [1.0, 0.0, 0.0]
            }
            frame["entities"].append(entity)
        
        return frame
    
    async def log_from_websocket(self, ws_url: str, duration_seconds: float = None):
        """
        Capture live state frames from monitor WebSocket stream.
        
        Args:
            ws_url: WebSocket URL (e.g., ws://localhost:8901/ws)
            duration_seconds: Capture duration (None = infinite)
        """
        if not HAS_WEBSOCKETS:
            print("[State Logger] ERROR: websockets library not installed")
            print("               Install with: pip install websockets")
            return
        
        print(f"[State Logger] Connecting to WebSocket: {ws_url}")
        start = time.time()
        
        try:
            async with websockets.connect(ws_url) as ws:
                print("[State Logger] Connected! Capturing frames...")
                
                while True:
                    # Check duration limit
                    if duration_seconds and (time.time() - start) > duration_seconds:
                        print(f"\n[State Logger] Duration limit reached ({duration_seconds}s)")
                        break
                    
                    try:
                        msg = await asyncio.wait_for(ws.recv(), timeout=1.0)
                        data = json.loads(msg)
                        
                        # Filter for telemetry updates
                        if data.get('type') == 'LIVE' and data.get('telemetry'):
                            tel = data['telemetry']
                            frame = self._reconstruct_frame_from_telemetry(tel)
                            self.log_frame(frame)
                            
                            if self.frame_count % 10 == 0:
                                elapsed = time.time() - self.start_time
                                rate = self.frame_count / elapsed if elapsed > 0 else 0
                                print(f"[State Logger] {self.frame_count} frames | "
                                      f"{rate:.1f} FPS | {elapsed:.1f}s", end='\r')
                    
                    except asyncio.TimeoutError:
                        continue
                        
        except Exception as e:
            print(f"\n[State Logger] ERROR: {e}")
        
        elapsed = time.time() - self.start_time
        print(f"\n[State Logger] COMPLETE: {self.frame_count} frames in {elapsed:.2f}s")
        print(f"[State Logger] Output: {self.output_path} ({self.output_path.stat().st_size} bytes)")
    
    def _reconstruct_frame_from_telemetry(self, tel: dict) -> dict:
        """Reconstruct frame from live WebSocket telemetry message"""
        frame = {
            "tick": int(tel.get('t', 0) * 60),
            "timestamp": datetime.now().isoformat(),
            "elapsed_ms": tel.get('t', 0) * 1000.0,
            "active_players": tel.get('peers', 1),
            "entities": [],
            "combat_events": [],
            "metrics": {
                "fps": tel.get('fps', 0.0),
                "cpu": tel.get('cpu', 0.0),
                "ram": tel.get('ram', 0.0),
                "rtt_ms": tel.get('rtt', 0.0),
                "ping_ms": tel.get('ping', 0.0),
                "loss_pct": tel.get('loss', 0.0),
                "upload_bps": tel.get('up_bps', 0.0),
                "download_bps": tel.get('dn_bps', 0.0),
                "bytes_sent": tel.get('bytes_sent', 0.0),
                "bytes_received": tel.get('bytes_recv', 0.0),
                "compression_ratio": tel.get('ratio', 1.0)
            }
        }
        
        # Synthetic entity state (replace with actual when available)
        num_entities = max(1, tel.get('peers', 1))
        for i in range(num_entities):
            entity = {
                "id": f"entity_{i}",
                "type": "player" if i == 0 else "bot",
                "position": [0.0, 0.0, 0.0],
                "velocity": [0.0, 0.0, 0.0],
                "rotation": [0.0, 0.0, 0.0],
                "health": 100.0,
                "weapon_state": "idle",
                "aim_direction": [1.0, 0.0, 0.0]
            }
            frame["entities"].append(entity)
        
        return frame


def main():
    parser = argparse.ArgumentParser(
        description="8-Player Shooter State Frame Logger for CloudArena Compression Benchmarking"
    )
    parser.add_argument('--output', '-o', required=True,
                       help='Output JSONL trace file path')
    parser.add_argument('--db', help='SQLite database path (monitor/cloud_arena_monitor.db)')
    parser.add_argument('--session', help='Session ID to extract from database')
    parser.add_argument('--match', help='Match ID to extract from database')
    parser.add_argument('--live', help='WebSocket URL for live capture (ws://localhost:8901/ws)')
    parser.add_argument('--duration', type=float, default=None,
                       help='Live capture duration in seconds (default: infinite)')
    parser.add_argument('--tick-ms', type=float, default=16.67,
                       help='Minimum tick interval in milliseconds (default: 16.67 = 60 FPS)')
    
    args = parser.parse_args()
    
    logger = StateLogger(args.output)
    
    if args.db:
        # Database extraction mode
        logger.log_from_database(
            db_path=args.db,
            session_id=args.session,
            match_id=args.match,
            min_tick_interval_ms=args.tick_ms
        )
    elif args.live:
        # Live WebSocket capture mode
        asyncio.run(logger.log_from_websocket(
            ws_url=args.live,
            duration_seconds=args.duration
        ))
    else:
        print("ERROR: Must specify either --db or --live mode")
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()
