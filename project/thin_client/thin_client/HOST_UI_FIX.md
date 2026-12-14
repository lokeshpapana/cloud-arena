# Host UI Refresh Bug - FIXED

## Root Cause

The host was broadcasting lobby updates to guests, but NOT updating its own UI.

**Why**: When guests join/leave/ready, the code called `_broadcast_lobby()` to send updates to guests, but never called `menus.show_lobby()` for the host.

## Locations Fixed

### 1. Guest Join (_accept_join)
**Line**: ~1573
**Before**: Only called `_broadcast_lobby()`
**After**: Also calls `menus.show_lobby(room, my_pid, am_host)` for host

### 2. Guest Leave (_on_net_peer_left)
**Line**: ~1812  
**Before**: Only called `_broadcast_lobby()`
**After**: Also calls `menus.show_lobby()` for host after getting updated room

### 3. Guest Ready (_on_net_ready)
**Line**: ~1780
**Before**: Only called `_broadcast_lobby()`
**After**: Also calls `menus.show_lobby()` for host with updated room

### 4. Host Ready (_on_ready_toggled)
**Line**: ~530
**Before**: Didn't broadcast or update UI
**After**: Calls both `_broadcast_lobby()` and `menus.show_lobby()` for host

## Fix Pattern

Every place that modifies the room state now follows this pattern:

```gdscript
# 1. Modify room state (add/remove player, change ready, etc.)
# 2. Broadcast to guests
_broadcast_lobby()
# 3. Update host's own UI
if phase == Phase.MENU:
    var room := room_mgr.get_room(my_room_code)
    if not room.is_empty():
        menus.show_lobby(room, my_pid, am_host)
```

## Expected Behavior Now

### Guest Joins
- Host sees: Players count updates, new player appears in list
- Guests see: Same via broadcast

### Guest Leaves  
- Host sees: Players count updates, player removed from list
- Guests see: Same via broadcast

### Anyone Clicks Ready
- Host sees: Ready count updates, player shows [READY] tag
- Guests see: Same via broadcast

### Match Start
- When all ready: Host sees countdown, guests see countdown
- Match starts on all clients simultaneously

## Test Results Expected

**Client 1 (Host) creates room**:
- Shows: `Players: 1/8 • Ready: 0/1`

**Client 2 (Guest) joins**:
- Host shows: `Players: 2/8 • Ready: 0/2` ✓ 
- Guest shows: `Players: 2/8 • Ready: 0/2` ✓

**Client 1 clicks Ready**:
- Host shows: `Ready: 1/2`, Client 1 has [READY] ✓
- Guest shows: `Ready: 1/2`, Client 1 has [READY] ✓

**Client 2 clicks Ready**:
- Host shows: `Ready: 2/2`, Client 2 has [READY] ✓
- Guest shows: `Ready: 2/2`, Client 2 has [READY] ✓
- Match auto-starts after 1 second ✓

## Files Modified

**godot/scripts/game/GameRoot.gd**:
- `_accept_join()` - Added host UI update after broadcast
- `_on_net_peer_left()` - Added host UI update after broadcast  
- `_on_net_ready()` - Added host UI update after broadcast
- `_on_ready_toggled()` - Added broadcast AND host UI update

## Ready to Retest

The fix is complete. Please test with 2 actual Godot windows:

1. Host creates room
2. Guest joins
3. **VERIFY**: Both windows show Players: 2/8
4. Host clicks Ready
5. **VERIFY**: Both windows show Ready: 1/2
6. Guest clicks Ready
7. **VERIFY**: Both windows show Ready: 2/2 and match starts

