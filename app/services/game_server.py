import asyncio
import time
import uuid
import math
import logging
from typing import Dict, List, Optional, Any, Set
from collections import deque
from fastapi import WebSocket

logger = logging.getLogger("cloudarena.game")

# World constants
ARENA_WIDTH = 800.0
ARENA_HEIGHT = 600.0
TANK_RADIUS = 18.0
MAX_TANK_SPEED = 200.0  # Pixels per second
TICK_RATE = 20  # 20 Hz (50 ms per tick)
TICK_INTERVAL = 1.0 / TICK_RATE

DISTINCT_COLORS = [
    "#00FFCC",  # Neon Cyan
    "#FF3366",  # Vibrant Red
    "#FFCC00",  # Amber Gold
    "#3399FF",  # Royal Blue
    "#99FF33",  # Electric Lime
    "#FF9933",  # Tangerine Orange
    "#CC33FF",  # Neon Purple
    "#00FFFF",  # Aqua Teal
    "#FF66B2",  # Hot Pink
    "#66FF66",  # Bright Mint
    "#FFD700",  # Bright Gold
    "#00BFFF",  # Deep Sky Blue
]

class Player:
    def __init__(
        self,
        player_id: str,
        name: str,
        color: str,
        x: float,
        y: float,
        is_human: bool = True,
        client_type: str = "android",
        is_host: bool = False,
        device_id: Optional[str] = None
    ):
        self.player_id = player_id
        self.name = name
        self.color = color
        self.x = x
        self.y = y
        self.vx = 0.0
        self.vy = 0.0
        self.angle = 0.0  # degrees
        self.is_human = is_human
        self.client_type = client_type
        self.is_host = is_host
        self.device_id = device_id or player_id
        self.connected = True
        self.latency_ms = 0.0
        self.last_input_time = time.time()
        self.last_heartbeat = time.time()
        self.input_seq = 0
        self.inputs_processed = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "player_id": self.player_id,
            "name": self.name,
            "color": self.color,
            "x": round(self.x, 2),
            "y": round(self.y, 2),
            "vx": round(self.vx, 2),
            "vy": round(self.vy, 2),
            "angle": round(self.angle, 1),
            "is_human": self.is_human,
            "client_type": self.client_type,
            "is_host": self.is_host,
            "connected": self.connected,
            "latency_ms": round(self.latency_ms, 1),
            "inputs_processed": self.inputs_processed
        }

class GameRoom:
    def __init__(self, room_id: str, name: str, owner_id: str):
        self.room_id = room_id
        self.name = name
        self.owner_id = owner_id
        self.created_at = time.time()
        self.players: Dict[str, Player] = {}
        self.connections: Dict[str, WebSocket] = {}  # player_id -> WebSocket
        self.color_index = 0
        self.tick_counter = 0
        self.is_running = True
        self.loop_task: Optional[asyncio.Task] = None
        self.event_log: deque = deque(maxlen=100)
        
        # Metrics
        self.messages_received = 0
        self.messages_sent = 0
        self.bytes_received = 0
        self.bytes_sent = 0
        self.last_processing_duration_ms = 0.0
        self.total_processing_time_ms = 0.0

    def get_next_color(self) -> str:
        color = DISTINCT_COLORS[self.color_index % len(DISTINCT_COLORS)]
        self.color_index += 1
        return color

    def log_event(self, event_type: str, details: str, player_id: Optional[str] = None):
        event = {
            "timestamp": time.time(),
            "time_iso": time.strftime("%H:%M:%S", time.localtime()),
            "room_id": self.room_id,
            "event_type": event_type,
            "player_id": player_id,
            "details": details
        }
        self.event_log.append(event)
        logger.info(f"[{self.room_id}] {event_type}: {details}")

    def add_player(
        self,
        player_id: str,
        name: str,
        is_human: bool = True,
        client_type: str = "android",
        ws: Optional[WebSocket] = None,
        device_id: Optional[str] = None
    ) -> Player:
        # Check if reconnecting
        if player_id in self.players:
            p = self.players[player_id]
            p.connected = True
            p.last_heartbeat = time.time()
            if ws:
                self.connections[player_id] = ws
            self.log_event("player_reconnected", f"Player '{p.name}' reconnected ({client_type})", player_id)
            return p

        # Position new player in arena
        num = len(self.players)
        spawn_x = 100.0 + (num * 70.0) % (ARENA_WIDTH - 200.0)
        spawn_y = 100.0 + (num * 60.0) % (ARENA_HEIGHT - 200.0)
        color = self.get_next_color()
        is_host = (len(self.players) == 0) or (player_id == self.owner_id)

        player = Player(
            player_id=player_id,
            name=name,
            color=color,
            x=spawn_x,
            y=spawn_y,
            is_human=is_human,
            client_type=client_type,
            is_host=is_host,
            device_id=device_id
        )
        self.players[player_id] = player
        if ws:
            self.connections[player_id] = ws

        self.log_event("player_joined", f"Player '{name}' joined room (Host: {is_host}, Human: {is_human})", player_id)
        return player

    def remove_player(self, player_id: str, reason: str = "Disconnected"):
        if player_id in self.players:
            p = self.players[player_id]
            p.connected = False
            p.vx = 0.0
            p.vy = 0.0
            if player_id in self.connections:
                del self.connections[player_id]
            self.log_event("player_disconnected", f"Player '{p.name}' left: {reason}", player_id)
            
            # If host left, elect new active host
            if p.is_host:
                p.is_host = False
                for other_p in self.players.values():
                    if other_p.connected:
                        other_p.is_host = True
                        self.log_event("host_migrated", f"New room host is '{other_p.name}'", other_p.player_id)
                        break

    def apply_input(self, player_id: str, dx: float, dy: float, angle: float, seq: int, client_time: float) -> bool:
        if player_id not in self.players:
            return False

        t0 = time.perf_counter()
        p = self.players[player_id]
        p.input_seq = seq
        p.last_input_time = time.time()
        p.inputs_processed += 1

        # Authoritative input validation: prevent speed hacking / invalid magnitudes
        mag = math.hypot(dx, dy)
        if mag > 1.0:
            dx = dx / mag
            dy = dy / mag
        elif mag < 0.05:
            dx = 0.0
            dy = 0.0

        p.vx = dx * MAX_TANK_SPEED
        p.vy = dy * MAX_TANK_SPEED
        if angle is not None:
            p.angle = angle % 360.0

        proc_ms = (time.perf_counter() - t0) * 1000.0
        self.last_processing_duration_ms = proc_ms
        self.total_processing_time_ms += proc_ms
        return True

    def update_physics(self, dt: float):
        """Authoritative physics update tick."""
        t0 = time.perf_counter()
        self.tick_counter += 1

        for p in self.players.values():
            if not p.connected:
                p.vx = 0.0
                p.vy = 0.0
                continue

            # Move
            new_x = p.x + p.vx * dt
            new_y = p.y + p.vy * dt

            # Clamp to arena boundary walls
            min_x = TANK_RADIUS
            max_x = ARENA_WIDTH - TANK_RADIUS
            min_y = TANK_RADIUS
            max_y = ARENA_HEIGHT - TANK_RADIUS

            p.x = max(min_x, min(max_x, new_x))
            p.y = max(min_y, min(max_y, new_y))

        proc_ms = (time.perf_counter() - t0) * 1000.0
        self.last_processing_duration_ms = proc_ms

    def get_state(self) -> Dict[str, Any]:
        return {
            "type": "game_state",
            "room_id": self.room_id,
            "room_name": self.name,
            "tick": self.tick_counter,
            "server_time": time.time(),
            "arena_width": ARENA_WIDTH,
            "arena_height": ARENA_HEIGHT,
            "player_count": len([p for p in self.players.values() if p.connected]),
            "human_count": len([p for p in self.players.values() if p.connected and p.is_human]),
            "simulated_count": len([p for p in self.players.values() if p.connected and not p.is_human]),
            "players": [p.to_dict() for p in self.players.values()]
        }

    async def broadcast_state(self):
        if not self.connections:
            return

        state = self.get_state()
        dead_conns = []

        for pid, ws in list(self.connections.items()):
            try:
                await ws.send_json(state)
                self.messages_sent += 1
            except Exception:
                dead_conns.append(pid)

        for pid in dead_conns:
            self.remove_player(pid, "Connection closed during broadcast")

class GameServer:
    """Singleton authoritative game server managing rooms and connections."""
    _instance: Optional['GameServer'] = None

    def __init__(self):
        self.rooms: Dict[str, GameRoom] = {}
        self.active_tasks: Set[Any] = set()
        self.global_events: deque = deque(maxlen=200)
        self.server_start_time = time.time()
        self.event_loop: Optional[asyncio.AbstractEventLoop] = None
        
        # Pre-create default primary arena
        self.create_room("ARENA1", "CloudArena Alpha 1", "server_host")

    @classmethod
    def get_instance(cls) -> 'GameServer':
        if cls._instance is None:
            cls._instance = GameServer()
        return cls._instance

    def log_global_event(self, event_type: str, details: str, room_id: Optional[str] = None):
        ev = {
            "timestamp": time.time(),
            "time_iso": time.strftime("%H:%M:%S", time.localtime()),
            "event_type": event_type,
            "room_id": room_id,
            "details": details
        }
        self.global_events.append(ev)

    def ensure_room_loop(self, room: GameRoom):
        """Guarantees the authoritative physics and broadcast loop is active for a room."""
        if room.loop_task is not None and not (hasattr(room.loop_task, 'done') and room.loop_task.done()):
            return

        target_loop = None
        try:
            target_loop = asyncio.get_running_loop()
        except RuntimeError:
            target_loop = self.event_loop

        if target_loop and target_loop.is_running():
            try:
                # If currently executing inside the running event loop thread
                if asyncio.get_running_loop() is target_loop:
                    task = target_loop.create_task(self._room_game_loop(room))
                    room.loop_task = task
                    self.active_tasks.add(task)
                    task.add_done_callback(self.active_tasks.discard)
                    return
            except RuntimeError:
                pass
            
            # Running on a worker thread: schedule safely on main event loop
            try:
                future = asyncio.run_coroutine_threadsafe(self._room_game_loop(room), target_loop)
                room.loop_task = future
            except Exception as e:
                logger.error(f"Failed to start loop for room {room.room_id}: {e}")

    def create_room(self, room_id: Optional[str] = None, name: Optional[str] = None, owner_id: str = "host") -> GameRoom:
        rid = (room_id or uuid.uuid4().hex[:6].upper()).strip().upper()
        if rid in self.rooms:
            r = self.rooms[rid]
            self.ensure_room_loop(r)
            return r

        rname = name or f"Arena Room {rid}"
        room = GameRoom(room_id=rid, name=rname, owner_id=owner_id)
        self.rooms[rid] = room
        self.log_global_event("room_created", f"Created room {rid} ('{rname}')", rid)
        self.ensure_room_loop(room)
        return room

    def get_room(self, room_id: str) -> Optional[GameRoom]:
        r = self.rooms.get(room_id.strip().upper())
        if r:
            self.ensure_room_loop(r)
        return r

    def list_rooms(self) -> List[Dict[str, Any]]:
        result = []
        for r in self.rooms.values():
            active_p = [p for p in r.players.values() if p.connected]
            humans = [p for p in active_p if p.is_human]
            sims = [p for p in active_p if not p.is_human]
            result.append({
                "room_id": r.room_id,
                "name": r.name,
                "owner_id": r.owner_id,
                "created_at": r.created_at,
                "uptime_seconds": int(time.time() - r.created_at),
                "total_players": len(active_p),
                "human_players": len(humans),
                "simulated_players": len(sims),
                "tick_counter": r.tick_counter,
                "messages_sent": r.messages_sent,
                "messages_received": r.messages_received,
                "avg_processing_ms": round(r.last_processing_duration_ms, 3)
            })
        return result

    def get_metrics(self) -> Dict[str, Any]:
        total_rooms = len(self.rooms)
        total_humans = 0
        total_simulated = 0
        total_msgs_sent = 0
        total_msgs_recv = 0
        latencies = []

        for r in self.rooms.values():
            for p in r.players.values():
                if p.connected:
                    if p.is_human:
                        total_humans += 1
                    else:
                        total_simulated += 1
                    if p.latency_ms > 0:
                        latencies.append(p.latency_ms)
            total_msgs_sent += r.messages_sent
            total_msgs_recv += r.messages_received

        avg_lat = sum(latencies) / len(latencies) if latencies else 0.0

        return {
            "uptime_seconds": int(time.time() - self.server_start_time),
            "total_rooms": total_rooms,
            "connected_human_players": total_humans,
            "connected_simulated_players": total_simulated,
            "total_active_players": total_humans + total_simulated,
            "total_messages_sent": total_msgs_sent,
            "total_messages_received": total_msgs_recv,
            "average_roundtrip_latency_ms": round(avg_lat, 1),
            "arena_dimensions": {"width": ARENA_WIDTH, "height": ARENA_HEIGHT},
            "server_tick_rate_hz": TICK_RATE
        }

    async def _room_game_loop(self, room: GameRoom):
        """Authoritative physics and broadcast loop for a room."""
        last_tick = time.perf_counter()
        while room.is_running:
            now = time.perf_counter()
            dt = now - last_tick
            last_tick = now

            try:
                # Update player positions
                room.update_physics(dt)
                # Broadcast updated authoritative world state
                await room.broadcast_state()
            except Exception as e:
                logger.error(f"Error in room {room.room_id} loop: {e}")

            # Maintain stable 20 Hz tick rate
            elapsed = time.perf_counter() - now
            sleep_time = max(0.001, TICK_INTERVAL - elapsed)
            await asyncio.sleep(sleep_time)

    def start_all_rooms(self, loop: asyncio.AbstractEventLoop):
        """Starts background loops for all initialized rooms."""
        self.event_loop = loop
        for room in self.rooms.values():
            self.ensure_room_loop(room)
