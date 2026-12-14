import asyncio
import time
import uuid
import math
import logging
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException, Query, Request
from pydantic import BaseModel, Field

from app.services.game_server import GameServer, GameRoom

logger = logging.getLogger("cloudarena.game_api")

router = APIRouter(prefix="/api/game", tags=["Multiplayer Game Server"])
ws_router = APIRouter(tags=["Multiplayer Game Stream"])

# Simulated client background tasks
SIMULATED_CLIENT_TASKS: Dict[str, List[asyncio.Task]] = {}

class CreateRoomRequest(BaseModel):
    room_id: Optional[str] = Field(None, description="Optional custom room code (e.g. ARENA1)")
    name: Optional[str] = Field(None, description="Human-readable room name")
    owner_id: Optional[str] = Field("host_player", description="Initial creator player ID")

class SimulateClientsRequest(BaseModel):
    count: int = Field(8, ge=1, le=32, description="Number of simulated bot clients to spawn")
    prefix: Optional[str] = Field("SimBot", description="Name prefix for simulated clients")

@router.get("/rooms")
def list_rooms():
    """Lists all active game rooms with player counts and stats."""
    server = GameServer.get_instance()
    return {
        "status": "success",
        "rooms": server.list_rooms()
    }

@router.post("/rooms")
def create_room(payload: CreateRoomRequest):
    """Creates a new unique game room."""
    server = GameServer.get_instance()
    room = server.create_room(room_id=payload.room_id, name=payload.name, owner_id=payload.owner_id)
    return {
        "status": "success",
        "room_id": room.room_id,
        "name": room.name,
        "created_at": room.created_at
    }

@router.get("/rooms/{room_id}")
def get_room_details(room_id: str):
    """Retrieves room state, active players, and settings."""
    server = GameServer.get_instance()
    room = server.get_room(room_id)
    if not room:
        raise HTTPException(status_code=404, detail=f"Room '{room_id}' not found")
    return room.get_state()

@router.get("/metrics")
def get_game_metrics():
    """Returns real-time game performance and player metrics."""
    server = GameServer.get_instance()
    return server.get_metrics()

@router.get("/logs")
def get_game_logs(limit: int = 50):
    """Retrieves authoritative server event logs."""
    server = GameServer.get_instance()
    events = list(server.global_events)
    # Also collect room events
    for room in server.rooms.values():
        events.extend(list(room.event_log))
    events.sort(key=lambda x: x["timestamp"], reverse=True)
    return {
        "status": "success",
        "events": events[:limit]
    }

@router.post("/rooms/{room_id}/simulate")
async def start_simulated_clients(room_id: str, payload: SimulateClientsRequest):
    """Spawns N simulated clients moving autonomously in the room for load testing."""
    server = GameServer.get_instance()
    room = server.get_room(room_id)
    if not room:
        room = server.create_room(room_id=room_id, name=f"Simulation Arena {room_id}")

    stop_simulation(room_id)
    tasks = []
    
    for i in range(payload.count):
        bot_id = f"sim_{uuid.uuid4().hex[:6]}"
        bot_name = f"{payload.prefix}-{i+1}"
        player = room.add_player(player_id=bot_id, name=bot_name, is_human=False, client_type="simulated")
        task = asyncio.create_task(_run_simulated_bot(room, player))
        tasks.append(task)

    SIMULATED_CLIENT_TASKS[room.room_id] = tasks
    return {
        "status": "success",
        "message": f"Spawned {payload.count} simulated clients in room {room.room_id}",
        "room_id": room.room_id,
        "active_simulated_count": payload.count
    }

@router.delete("/rooms/{room_id}/simulate")
def stop_simulation(room_id: str):
    """Stops all simulated bots in the specified room."""
    server = GameServer.get_instance()
    rid = room_id.strip().upper()
    tasks = SIMULATED_CLIENT_TASKS.pop(rid, [])
    for t in tasks:
        t.cancel()
    
    room = server.get_room(rid)
    if room:
        sim_pids = [pid for pid, p in room.players.items() if not p.is_human]
        for pid in sim_pids:
            room.remove_player(pid, "Simulation terminated")
            
    return {"status": "success", "message": f"Terminated simulated clients in room {rid}"}

async def _run_simulated_bot(room: GameRoom, player):
    """Autonomous movement loop for a simulated client."""
    angle = 0.0
    seq = 0
    try:
        while room.is_running and player.connected:
            seq += 1
            # Wander around arena
            angle = (angle + 15.0) % 360.0
            rad = math.radians(angle)
            dx = math.cos(rad) * 0.75
            dy = math.sin(rad) * 0.75
            
            room.apply_input(
                player_id=player.player_id,
                dx=dx,
                dy=dy,
                angle=angle,
                seq=seq,
                client_time=time.time()
            )
            # Simulated ping
            player.latency_ms = 15.0 + (seq % 10) * 1.5
            await asyncio.sleep(0.1)  # 10 Hz simulated input rate
    except asyncio.CancelledError:
        pass

@ws_router.websocket("/ws/game/{room_id}")
async def websocket_game_endpoint(websocket: WebSocket, room_id: str):
    """
    Primary real-time game stream.
    Transports client inputs, authoritative server ticks, ping/pong RTT, and room events.
    """
    await websocket.accept()
    server = GameServer.get_instance()
    room = server.get_room(room_id)
    if not room:
        room = server.create_room(room_id=room_id)

    player_id = None
    try:
        # Await initial handshake / join message
        init_data = await websocket.receive_json()
        room.messages_received += 1
        
        player_id = init_data.get("player_id") or f"p_{uuid.uuid4().hex[:6]}"
        player_name = init_data.get("name") or f"Pilot-{player_id[-4:]}"
        is_human = bool(init_data.get("is_human", True))
        client_type = init_data.get("client_type", "android")
        device_id = init_data.get("device_id", player_id)

        player = room.add_player(
            player_id=player_id,
            name=player_name,
            is_human=is_human,
            client_type=client_type,
            ws=websocket,
            device_id=device_id
        )

        # Send welcome handshake with initial state and assigned color
        await websocket.send_json({
            "type": "welcome",
            "player_id": player.player_id,
            "name": player.name,
            "color": player.color,
            "is_host": player.is_host,
            "room_id": room.room_id,
            "room_name": room.name,
            "arena_width": 800.0,
            "arena_height": 600.0,
            "server_time": time.time()
        })
        room.messages_sent += 1

        # Continuous message processing loop
        while True:
            msg = await websocket.receive_json()
            room.messages_received += 1
            msg_type = msg.get("type", "")

            if msg_type == "input":
                # Movement input: dx, dy, angle, seq, client_time with safe fallback parsing
                try:
                    dx = float(msg.get("dx") or 0.0)
                    dy = float(msg.get("dy") or 0.0)
                    angle = float(msg.get("angle", 0.0)) if "angle" in msg and msg.get("angle") is not None else None
                    seq = int(msg.get("seq") or 0)
                    client_time = float(msg.get("client_time") or time.time())
                    room.apply_input(player.player_id, dx, dy, angle, seq, client_time)
                except (ValueError, TypeError):
                    # Gracefully ignore malformed movement values without dropping client
                    pass

            elif msg_type == "ping":
                # Latency measurement
                client_time = float(msg.get("client_time", time.time()))
                now = time.time()
                await websocket.send_json({
                    "type": "pong",
                    "client_time": client_time,
                    "server_time": now
                })
                room.messages_sent += 1
                # If client reported its measured RTT
                if "reported_rtt_ms" in msg:
                    player.latency_ms = float(msg["reported_rtt_ms"])

            elif msg_type == "heartbeat":
                player.last_heartbeat = time.time()
                if "latency_ms" in msg:
                    player.latency_ms = float(msg["latency_ms"])

    except WebSocketDisconnect:
        if player_id:
            room.remove_player(player_id, "WebSocket disconnected")
    except Exception as e:
        logger.error(f"WebSocket error in room {room_id}: {e}")
        if player_id:
            room.remove_player(player_id, f"Error: {str(e)}")
