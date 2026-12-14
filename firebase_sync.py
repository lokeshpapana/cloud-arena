#!/usr/bin/env python3
"""
Firebase Sync Module for CloudArena + Shooter Game
Handles authentication, room management, and match statistics synchronization.

Free Tier Optimization:
- Aggregates data before pushing to Firebase (reduces writes)
- Uses local SQLite as primary storage
- Pushes summaries only (avg, min, max)
"""

import os
import json
from datetime import datetime, timezone
from typing import Dict, List, Optional
import firebase_admin
from firebase_admin import credentials, db, auth

# Global Firebase app instance
_firebase_app = None


def initialize_firebase():
    """Initialize Firebase Admin SDK with service account"""
    global _firebase_app
    
    if _firebase_app is not None:
        return _firebase_app
    
    # Try to load service account from file
    service_account_path = os.getenv('FIREBASE_SERVICE_ACCOUNT', 'firebase-service-account.json')
    
    if os.path.exists(service_account_path):
        cred = credentials.Certificate(service_account_path)
    else:
        # Fallback: use environment variables
        project_id = os.getenv('FIREBASE_PROJECT_ID')
        if not project_id:
            raise ValueError("FIREBASE_PROJECT_ID not set and service account file not found")
        
        # Use default credentials (works in Cloud Run, GCE, etc.)
        cred = credentials.ApplicationDefault()
    
    _firebase_app = firebase_admin.initialize_app(cred, {
        'databaseURL': f'https://{os.getenv("FIREBASE_PROJECT_ID")}.firebaseio.com'
    })
    
    print(f"[Firebase] Initialized with project: {os.getenv('FIREBASE_PROJECT_ID')}")
    return _firebase_app


# ═══════════════════════════════════════════════════════════
# Room Management
# ═══════════════════════════════════════════════════════════

def check_game_server_health(docker_ip: str, docker_port: int = 7777) -> bool:
    """
    Check if Docker game server is alive and responding.
    
    Args:
        docker_ip: Public IP of Docker host
        docker_port: Game server port (default: 7777)
    
    Returns:
        True if server is reachable, False otherwise
    """
    import socket
    
    try:
        # Attempt TCP connection with 3 second timeout
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        result = sock.connect_ex((docker_ip, docker_port))
        sock.close()
        
        if result == 0:
            print(f"[Firebase] Game server is ACTIVE: {docker_ip}:{docker_port}")
            return True
        else:
            print(f"[Firebase] Game server is DOWN: {docker_ip}:{docker_port}")
            return False
    except Exception as e:
        print(f"[Firebase] Game server health check FAILED: {e}")
        return False


def create_room(room_id: str, host_uid: str, docker_ip: str, 
                compression_mode: str = "delta_zstandard") -> Dict:
    """
    Create a new game room in Firebase with server health check.
    
    Args:
        room_id: 6-digit room code
        host_uid: Firebase UID of room creator
        docker_ip: Public IP of Docker host
        compression_mode: Compression technique to use
    
    Returns:
        Room data dictionary or error dict with 'error' key
    """
    initialize_firebase()
    
    # HEALTH CHECK: Verify Docker game server is active
    if not check_game_server_health(docker_ip):
        return {
            'error': 'SERVER_NOT_FOUND',
            'message': 'Game server is not responding. Please check Docker deployment.',
            'docker_ip': docker_ip
        }
    
    room_data = {
        'host': host_uid,
        'created_at': datetime.now(timezone.utc).isoformat(),
        'status': 'waiting',
        'max_players': int(os.getenv('MAX_PLAYERS', 8)),
        'current_players': 1,
        'ready_count': 0,  # NEW: Track ready players
        'docker_ip': docker_ip,
        'docker_port': 7777,
        'compression_mode': compression_mode,
        'players': {
            host_uid: {
                'display_name': 'Host',
                'joined_at': datetime.now(timezone.utc).isoformat(),
                'ready': False,
                'is_host': True
            }
        }
    }
    
    ref = db.reference(f'rooms/{room_id}')
    ref.set(room_data)
    
    print(f"[Firebase] Room created: {room_id} by {host_uid}")
    return room_data


def get_room(room_id: str) -> Optional[Dict]:
    """Get room data by ID"""
    initialize_firebase()
    
    ref = db.reference(f'rooms/{room_id}')
    room_data = ref.get()
    
    if room_data:
        print(f"[Firebase] Room found: {room_id}")
    else:
        print(f"[Firebase] Room not found: {room_id}")
    
    return room_data


def join_room(room_id: str, player_uid: str, display_name: str = "Player") -> Dict:
    """
    Add player to room with real-time broadcast to all players.
    
    Args:
        room_id: 6-digit room code
        player_uid: Firebase UID of joining player
        display_name: Player's display name
    
    Returns:
        Dictionary with 'success' or 'error' key
    """
    initialize_firebase()
    
    ref = db.reference(f'rooms/{room_id}')
    room_data = ref.get()
    
    if not room_data:
        return {'error': 'ROOM_NOT_FOUND', 'message': f'Room {room_id} does not exist'}
    
    if room_data['current_players'] >= room_data['max_players']:
        return {'error': 'ROOM_FULL', 'message': f'Room {room_id} is full'}
    
    if room_data['status'] != 'waiting':
        return {'error': 'MATCH_IN_PROGRESS', 'message': 'Cannot join: match already started'}
    
    # Add player to players dictionary
    players = room_data.get('players', {})
    if player_uid not in players:
        players[player_uid] = {
            'display_name': display_name,
            'joined_at': datetime.now(timezone.utc).isoformat(),
            'ready': False,
            'is_host': False
        }
        
        # Update room
        ref.update({
            'players': players,
            'current_players': len(players),
            'updated_at': datetime.now(timezone.utc).isoformat()
        })
        
        print(f"[Firebase] Player {player_uid} ({display_name}) joined room {room_id}")
        print(f"[Firebase] Room {room_id} now has {len(players)} players")
        
        # Firebase Realtime Database automatically broadcasts this update to all listeners
        return {
            'success': True,
            'room_id': room_id,
            'current_players': len(players),
            'ready_count': room_data.get('ready_count', 0)
        }
    else:
        print(f"[Firebase] Player {player_uid} already in room {room_id}")
        return {'success': True, 'message': 'Already in room'}


def update_room_status(room_id: str, status: str):
    """Update room status (waiting|active|finished)"""
    initialize_firebase()
    
    ref = db.reference(f'rooms/{room_id}')
    ref.update({'status': status})
    print(f"[Firebase] Room {room_id} status: {status}")


def delete_room(room_id: str):
    """Delete room (call after match ends)"""
    initialize_firebase()
    
    ref = db.reference(f'rooms/{room_id}')
    ref.delete()
    print(f"[Firebase] Room {room_id} deleted")


# ═══════════════════════════════════════════════════════════
# Match Statistics
# ═══════════════════════════════════════════════════════════

def push_match_stats(match_id: str, stats: Dict):
    """
    Push aggregated match statistics to Firebase.
    
    Args:
        match_id: Unique match identifier
        stats: Dictionary containing:
            - room_id
            - started_at, ended_at
            - players (list of UIDs)
            - compression_stats:
                - avg_fps, avg_cpu, avg_ram
                - technique, compression_ratio
                - total_bytes_original, total_bytes_compressed
                - avg_encode_ms, avg_decode_ms
                - total_transfer_time_ms (NEW: measured socket timing)
                - socket_timing (measured: bool, avg_send_ms, avg_recv_ms)
    """
    initialize_firebase()
    
    # Add metadata
    stats['synced_at'] = datetime.now(timezone.utc).isoformat()
    
    ref = db.reference(f'matches/{match_id}')
    ref.set(stats)
    
    print(f"[Firebase] Match stats pushed: {match_id}")
    print(f"  Technique: {stats.get('compression_stats', {}).get('technique')}")
    print(f"  Compression Ratio: {stats.get('compression_stats', {}).get('compression_ratio', 0):.2f}x")
    print(f"  Total Transfer Time: {stats.get('compression_stats', {}).get('total_transfer_time_ms', 0):.2f} ms")


def get_match_stats(match_id: str) -> Optional[Dict]:
    """Retrieve match statistics"""
    initialize_firebase()
    
    ref = db.reference(f'matches/{match_id}')
    return ref.get()


def get_recent_matches(limit: int = 10) -> List[Dict]:
    """Get most recent matches"""
    initialize_firebase()
    
    ref = db.reference('matches')
    matches = ref.order_by_child('synced_at').limit_to_last(limit).get()
    
    if matches:
        return list(matches.values())
    return []


# ═══════════════════════════════════════════════════════════
# Leaderboards
# ═══════════════════════════════════════════════════════════

def update_leaderboard_kills(user_id: str, kills: int, deaths: int):
    """Update kills leaderboard"""
    initialize_firebase()
    
    ref = db.reference(f'leaderboards/kills/{user_id}')
    
    # Get current stats
    current = ref.get() or {'kills': 0, 'deaths': 0}
    
    # Update
    ref.update({
        'user_id': user_id,
        'kills': current['kills'] + kills,
        'deaths': current['deaths'] + deaths,
        'kd_ratio': (current['kills'] + kills) / max(1, current['deaths'] + deaths),
        'updated_at': datetime.now(timezone.utc).isoformat()
    })
    
    print(f"[Firebase] Leaderboard updated: {user_id} (+{kills} kills)")


def update_leaderboard_compression(technique: str, compression_ratio: float):
    """Update compression efficiency leaderboard (aggregated)"""
    initialize_firebase()
    
    ref = db.reference(f'leaderboards/compression_efficiency/{technique}')
    
    # Get current aggregation
    current = ref.get() or {'avg_ratio': 0.0, 'sample_count': 0}
    
    # Incremental average
    n = current['sample_count']
    new_avg = (current['avg_ratio'] * n + compression_ratio) / (n + 1)
    
    ref.update({
        'technique': technique,
        'avg_ratio': new_avg,
        'sample_count': n + 1,
        'updated_at': datetime.now(timezone.utc).isoformat()
    })
    
    print(f"[Firebase] Compression leaderboard updated: {technique} ({new_avg:.2f}x avg)")


def get_leaderboard_kills(limit: int = 100) -> List[Dict]:
    """Get top players by kills"""
    initialize_firebase()
    
    ref = db.reference('leaderboards/kills')
    players = ref.order_by_child('kills').limit_to_last(limit).get()
    
    if players:
        # Reverse to get highest first
        return list(reversed(list(players.values())))
    return []


def get_leaderboard_compression() -> List[Dict]:
    """Get compression technique leaderboard"""
    initialize_firebase()
    
    ref = db.reference('leaderboards/compression_efficiency')
    techniques = ref.get()
    
    if techniques:
        # Sort by avg_ratio descending
        sorted_techniques = sorted(techniques.values(), 
                                   key=lambda x: x.get('avg_ratio', 0), 
                                   reverse=True)
        return sorted_techniques
    return []


# ═══════════════════════════════════════════════════════════
# User Management
# ═══════════════════════════════════════════════════════════

def create_or_update_user(uid: str, display_name: str):
    """Create or update user profile"""
    initialize_firebase()
    
    ref = db.reference(f'users/{uid}')
    current = ref.get() or {}
    
    ref.update({
        'display_name': display_name,
        'total_matches': current.get('total_matches', 0),
        'total_playtime_minutes': current.get('total_playtime_minutes', 0),
        'last_seen': datetime.now(timezone.utc).isoformat()
    })
    
    print(f"[Firebase] User profile updated: {uid}")


def increment_user_stats(uid: str, playtime_minutes: int):
    """Increment user match count and playtime"""
    initialize_firebase()
    
    ref = db.reference(f'users/{uid}')
    current = ref.get() or {'total_matches': 0, 'total_playtime_minutes': 0}
    
    ref.update({
        'total_matches': current['total_matches'] + 1,
        'total_playtime_minutes': current['total_playtime_minutes'] + playtime_minutes
    })


# ═══════════════════════════════════════════════════════════
# Utility Functions
# ═══════════════════════════════════════════════════════════

def verify_id_token(id_token: str) -> Optional[Dict]:
    """
    Verify Firebase ID token from client.
    
    Returns:
        Decoded token (contains uid, email, etc.) or None if invalid
    """
    initialize_firebase()
    
    try:
        decoded_token = auth.verify_id_token(id_token)
        return decoded_token
    except Exception as e:
        print(f"[Firebase] Token verification failed: {e}")
        return None


def cleanup_old_rooms(hours: int = 24):
    """
    Delete rooms older than specified hours.
    Call this periodically to stay within Firebase free tier.
    """
    initialize_firebase()
    
    cutoff = datetime.now(timezone.utc).timestamp() - (hours * 3600)
    
    ref = db.reference('rooms')
    rooms = ref.get()
    
    if not rooms:
        return
    
    deleted_count = 0
    for room_id, room_data in rooms.items():
        created_at = datetime.fromisoformat(room_data['created_at'].replace('Z', '+00:00'))
        if created_at.timestamp() < cutoff:
            db.reference(f'rooms/{room_id}').delete()
            deleted_count += 1
            print(f"[Firebase] Deleted old room: {room_id}")
    
    print(f"[Firebase] Cleanup complete: {deleted_count} rooms deleted")


# ═══════════════════════════════════════════════════════════
# Testing
# ═══════════════════════════════════════════════════════════

if __name__ == '__main__':
    # Test Firebase connection
    print("Testing Firebase connection...")
    
    try:
        initialize_firebase()
        
        # Test room creation
        test_room_id = "TEST01"
        create_room(test_room_id, "test_user_123", "127.0.0.1")
        
        # Test room retrieval
        room = get_room(test_room_id)
        print(f"Retrieved room: {room}")
        
        # Cleanup
        delete_room(test_room_id)
        print("Test successful!")
        
    except Exception as e:
        print(f"Test failed: {e}")


# ═══════════════════════════════════════════════════════════
# Ready State Management (NEW)
# ═══════════════════════════════════════════════════════════

def set_player_ready(room_id: str, player_uid: str, ready: bool = True) -> Dict:
    """
    Set player's ready state and check if match can start.
    
    Args:
        room_id: 6-digit room code
        player_uid: Firebase UID
        ready: True to mark ready, False to unready
    
    Returns:
        {
            'success': bool,
            'ready_count': int,
            'can_start_match': bool  # True if all players ready and >= 2 players
        }
    """
    initialize_firebase()
    
    ref = db.reference(f'rooms/{room_id}')
    room_data = ref.get()
    
    if not room_data:
        return {'error': 'ROOM_NOT_FOUND'}
    
    players = room_data.get('players', {})
    if player_uid not in players:
        return {'error': 'PLAYER_NOT_IN_ROOM'}
    
    # Update player's ready state
    players[player_uid]['ready'] = ready
    
    # Count ready players
    ready_count = sum(1 for p in players.values() if p.get('ready', False))
    total_players = len(players)
    
    # Can start if: >= 2 players AND all players ready
    can_start = total_players >= 2 and ready_count == total_players
    
    # Update Firebase
    ref.update({
        'players': players,
        'ready_count': ready_count,
        'can_start_match': can_start,
        'updated_at': datetime.now(timezone.utc).isoformat()
    })
    
    print(f"[Firebase] Player {player_uid} ready={ready} in room {room_id}")
    print(f"[Firebase] Ready: {ready_count}/{total_players}, Can start: {can_start}")
    
    return {
        'success': True,
        'ready_count': ready_count,
        'total_players': total_players,
        'can_start_match': can_start
    }


def start_match(room_id: str, host_uid: str) -> Dict:
    """
    Start match (host only, requires all players ready).
    
    Args:
        room_id: 6-digit room code
        host_uid: Firebase UID of host (only host can start)
    
    Returns:
        {
            'success': bool,
            'match_id': str,
            'error': str (if failed)
        }
    """
    initialize_firebase()
    
    ref = db.reference(f'rooms/{room_id}')
    room_data = ref.get()
    
    if not room_data:
        return {'error': 'ROOM_NOT_FOUND'}
    
    # Verify host
    players = room_data.get('players', {})
    if host_uid not in players or not players[host_uid].get('is_host', False):
        return {'error': 'NOT_HOST', 'message': 'Only host can start match'}
    
    # Check if match can start
    if not room_data.get('can_start_match', False):
        ready_count = room_data.get('ready_count', 0)
        total_players = room_data.get('current_players', 0)
        return {
            'error': 'CANNOT_START',
            'message': f'Not all players ready ({ready_count}/{total_players})'
        }
    
    # Generate match ID
    import uuid
    match_id = str(uuid.uuid4())
    
    # Update room status
    ref.update({
        'status': 'active',
        'match_id': match_id,
        'match_started_at': datetime.now(timezone.utc).isoformat(),
        'updated_at': datetime.now(timezone.utc).isoformat()
    })
    
    # Initialize match record
    match_ref = db.reference(f'matches/{match_id}')
    match_ref.set({
        'room_id': room_id,
        'started_at': datetime.now(timezone.utc).isoformat(),
        'status': 'in_progress',
        'players': list(players.keys()),
        'per_player': {}  # Will be populated at match end
    })
    
    print(f"[Firebase] Match started: {match_id} in room {room_id}")
    print(f"[Firebase] Players: {list(players.keys())}")
    
    return {
        'success': True,
        'match_id': match_id,
        'room_id': room_id,
        'players': list(players.keys())
    }


# ═══════════════════════════════════════════════════════════
# Per-Player Stats (NEW)
# ═══════════════════════════════════════════════════════════

def push_per_player_stats(match_id: str, player_stats: Dict[str, Dict]):
    """
    Push per-player statistics at match end.
    Each player gets their OWN stats only on their mobile device.
    
    Args:
        match_id: Unique match identifier
        player_stats: Dictionary of {player_uid: stats_dict}
            Example:
            {
                "user_abc": {
                    "avg_fps": 58.3,
                    "avg_cpu": 45.2,
                    "avg_ram": 512.8,
                    "kills": 15,
                    "deaths": 8,
                    "accuracy": 0.72,
                    "bytes_sent": 15000000,
                    "bytes_received": 12000000,
                    "compression_ratio": 12.5,
                    "total_transfer_time_ms": 5420,
                    "technique": "delta_zstandard"
                },
                "user_xyz": { ... }
            }
    """
    initialize_firebase()
    
    match_ref = db.reference(f'matches/{match_id}')
    
    # Update match status
    match_ref.update({
        'ended_at': datetime.now(timezone.utc).isoformat(),
        'status': 'completed'
    })
    
    # Store per-player stats
    for player_uid, stats in player_stats.items():
        player_ref = db.reference(f'matches/{match_id}/per_player/{player_uid}')
        player_ref.set(stats)
        
        print(f"[Firebase] Player stats saved: {player_uid} in match {match_id}")
        print(f"  FPS: {stats.get('avg_fps', 0):.1f}, CPU: {stats.get('avg_cpu', 0):.1f}%")
        print(f"  Kills: {stats.get('kills', 0)}, Deaths: {stats.get('deaths', 0)}")
    
    # Also update aggregated stats (for research/leaderboards)
    aggregate_stats = {
        'avg_fps': sum(s.get('avg_fps', 0) for s in player_stats.values()) / len(player_stats),
        'avg_cpu': sum(s.get('avg_cpu', 0) for s in player_stats.values()) / len(player_stats),
        'avg_compression_ratio': sum(s.get('compression_ratio', 1) for s in player_stats.values()) / len(player_stats),
        'total_kills': sum(s.get('kills', 0) for s in player_stats.values()),
        'player_count': len(player_stats)
    }
    
    match_ref.update({'aggregate_stats': aggregate_stats})
    
    print(f"[Firebase] Match {match_id} completed with {len(player_stats)} players")


def get_player_stats(match_id: str, player_uid: str) -> Optional[Dict]:
    """
    Get specific player's stats from a match (for mobile client).
    
    Args:
        match_id: Match identifier
        player_uid: Player's Firebase UID
    
    Returns:
        Player's stats dictionary or None
    """
    initialize_firebase()
    
    ref = db.reference(f'matches/{match_id}/per_player/{player_uid}')
    stats = ref.get()
    
    if stats:
        print(f"[Firebase] Retrieved stats for {player_uid} in match {match_id}")
    else:
        print(f"[Firebase] No stats found for {player_uid} in match {match_id}")
    
    return stats


def get_player_match_history(player_uid: str, limit: int = 20) -> List[Dict]:
    """
    Get player's match history (for mobile client).
    
    Returns:
        List of matches with player's stats
    """
    initialize_firebase()
    
    # Query all matches
    matches_ref = db.reference('matches')
    all_matches = matches_ref.order_by_child('started_at').limit_to_last(100).get()
    
    if not all_matches:
        return []
    
    # Filter matches where this player participated
    player_matches = []
    for match_id, match_data in all_matches.items():
        if isinstance(match_data, dict):
            players = match_data.get('players', [])
            if player_uid in players:
                # Get player's specific stats
                player_stats = match_data.get('per_player', {}).get(player_uid, {})
                
                player_matches.append({
                    'match_id': match_id,
                    'room_id': match_data.get('room_id'),
                    'started_at': match_data.get('started_at'),
                    'ended_at': match_data.get('ended_at'),
                    'my_stats': player_stats,
                    'player_count': len(players)
                })
    
    # Sort by started_at descending and limit
    player_matches.sort(key=lambda x: x.get('started_at', ''), reverse=True)
    
    return player_matches[:limit]
