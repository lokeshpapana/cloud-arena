# Bot Removal Plan - Phase 2

**Objective**: Remove all AI bot spawning from Cloud Arena while preserving all reusable player/combat systems.

**Scope**: Bots as AI-controlled combatants will be completely removed. The bot controller code remains for reference but is not instantiated.

**Risk Level**: LOW - Bots are isolated in BotController.gd and spawning functions in GameRoot.gd. Core player/combat systems unaffected.

---

## 1. BOT SPAWNING LOCATIONS TO REMOVE

### Location 1: Offline Single-Player Match (GameRoot.gd)
**File**: `godot/scripts/game/GameRoot.gd`  
**Function**: `start_match()` (line 468-480)  
**Current behavior**:
```gdscript
func start_match() -> void:
    # ... arena setup ...
    # Spawn 1 player + 7 bots
    player = PlayerController.new()
    player.setup(0, 0, ...)
    fighters.add_child(player)
    _register(player)
    _fill_bots(room_mgr.get_room(""))  # <-- REMOVE THIS
```

**Action**: Delete `_fill_bots()` function call and entire offline bot spawning logic

**After**:
- Single-player mode disabled (no offline play without bots)
- Or: Require minimum 2 human players for any match

---

### Location 2: Network Host Match Auto-Fill (GameRoot.gd)
**File**: `godot/scripts/game/GameRoot.gd`  
**Function**: `_accept_join()` (line 1261-1272)  
**Current behavior**:
```gdscript
func _accept_join(peer_id, hello, code, room) -> bool:
    # ... validate and add human player ...
    _fill_bots_net(room)  # <-- REMOVE THIS
```

**Action**: Remove `_fill_bots_net()` call; allow partial player counts

**Impact**: Matches can start with 2-8 players, not auto-filled with bots

---

### Location 3: Dedicated Server Bot Filling (GameRoot.gd)
**File**: `godot/scripts/game/GameRoot.gd`  
**Function**: `_fill_bots_net()` (line 1296-1310)  
**Current behavior**:
```gdscript
func _fill_bots_net(room: Dictionary) -> void:
    while combatants.size() < RoomManager.MAX_PLAYERS:
        var bot := BotController.new()
        # ... create and register bot ...
```

**Action**: Delete entire `_fill_bots_net()` function

**After**: No automatic bot spawning on any server instance

---

### Location 4: Offline Bot Filling (GameRoot.gd)
**File**: `godot/scripts/game/GameRoot.gd`  
**Function**: `_fill_bots()` (line 468-480)  
**Current behavior**:
```gdscript
func _fill_bots(room: Dictionary) -> void:
    # ... similar to _fill_bots_net() ...
```

**Action**: Delete entire `_fill_bots()` function

---

## 2. BOT CONTROLLER STATUS

### Keep or Delete?
**Decision**: **KEEP** `godot/scripts/bots/BotController.gd` as reference code

**Reason**:
- Demonstrates combat interface (`apply_hit()`, `snapshot()`, respawn logic)
- May be useful for future single-player campaign or training modes
- Safe to keep (no longer instantiated, no memory impact)
- Proves architecture supports both player and bot implementations

**Action**: Do not modify; mark as "Archived - No longer used in multiplayer"

---

## 3. IMPACT ANALYSIS

### What Breaks Without Bots
| System | Impact | Mitigation |
|--------|--------|-----------|
| Offline single-player | Broken (no match content) | Accept or implement bot-free practice mode |
| Match initialization | Works fine (may start with <8 players) | Modify match start validation |
| Respawning logic | Unaffected (player respawn works) | None needed |
| Combat system | Unaffected (player-vs-player works) | None needed |
| Scoring system | Works with any player count | None needed |
| Abilities | Works fine (humans use abilities) | None needed |
| Animation | Unaffected (player animation works) | None needed |
| Networking | Unaffected (snapshots work for players) | None needed |

### What Stays Intact
✓ PlayerController.gd - fully functional  
✓ Health.gd - fully functional  
✓ Weapon.gd - fully functional  
✓ Abilities.gd - fully functional  
✓ AnimController.gd - fully functional  
✓ Combat damage system - fully functional  
✓ Respawning system - fully functional  
✓ Scoring and statistics - fully functional  
✓ Networking and synchronization - fully functional  
✓ UI and menus - fully functional  

---

## 4. IMPLEMENTATION STEPS

### Step 1: Comment Out Bot Spawning (Safe First Pass)
Instead of deleting immediately, comment out all bot spawning to verify nothing else breaks.

**Files to modify**:
1. `godot/scripts/game/GameRoot.gd`

**Changes**:
```gdscript
# In start_match()
#_fill_bots(room_mgr.get_room(""))

# In _accept_join()
#_fill_bots_net(room)

# Or delete functions entirely:
# func _fill_bots_net(room: Dictionary) -> void: ...
# func _fill_bots(room: Dictionary) -> void: ...
```

**Testing**: Run game, verify startup doesn't crash

---

### Step 2: Handle Empty Match Scenario
When no bots are spawned, need to decide: **Can match start with <8 players?**

**Option A**: Allow matches to start with 2+ players (minimum 1v1)
```gdscript
func can_start_match(room: Dictionary) -> bool:
    var human_count = room_mgr.human_count(room)
    return human_count >= 2  # Minimum 2 humans to start
```

**Option B**: Require specific player count per team
```gdscript
func can_start_match(room: Dictionary) -> bool:
    var room = room_mgr.get_room(my_room_code)
    var team0 = room["players"].filter(func(p): return p["team"] == 0)
    var team1 = room["players"].filter(func(p): return p["team"] == 1)
    return team0.size() >= 1 and team1.size() >= 1  # At least 1v1
```

**Recommended**: Option A (simpler, more flexible for testing)

**Changes**:
```gdscript
# In start_net_host() before changing phase to COUNTDOWN
if not can_start_match(room):
    return  # Show error: "Need at least 2 players"
```

---

### Step 3: Validate Match Statistics
When humans < 8, match metadata needs adjustment:

**Current code** (line 622-630):
```gdscript
var humans_n := 0
for c in combatants:
    if c is PlayerController and not bool((c as PlayerController).net_controlled):
        humans_n += 1
match_meta["player_count"] = combatants.size()
match_meta["humans"] = humans_n
match_meta["bots"] = combatants.size() - humans_n
```

**After bot removal** (simplify):
```gdscript
match_meta["player_count"] = combatants.size()
match_meta["humans"] = combatants.size()  # All combatants are now human
match_meta["bots"] = 0
```

---

### Step 4: Update Team Balancing Logic
When joining a room, team assignment should still balance teams.

**Current code** (`RoomManager._add_player`, line 85-91):
```gdscript
var t0 := 0
for pl in players:
    if int(pl["team"]) == 0:
        t0 += 1
var entry := {
    # ...
    "team": 0 if t0 * 2 <= players.size() else 1,
}
```

**Status**: Already works correctly (assigns to smaller team). No changes needed.

---

### Step 5: Update Menus to Reflect Player Count
UI should show actual player count, not assume 8.

**Current code** (Menus.gd or HUD.gd may show hardcoded "8"):
```gdscript
# Before: "Match: 8 players"
# After: "Match: X players"

hud.set_match(time_left, team_scores[0], team_scores[1], player_count)
```

**Action**: Check all UI code for hardcoded "8" and make dynamic

**Files to check**:
- `godot/scripts/ui/Menus.gd`
- `godot/scripts/ui/HUD.gd`
- `godot/scripts/net/RoomManager.gd` (MAX_PLAYERS constant can stay as max, not expected)

---

### Step 6: Update Documentation
Update project description and comments.

**Files**:
- `godot/project.godot` - change description from "Offline 4v4 (1 human + 7 bots)" to "Online multiplayer 4v4 FPS"
- `README.md` - remove bot-related documentation
- `START_HERE.md` - update quickstart for multiplayer-only

---

## 5. VALIDATION CHECKLIST

After bot removal, verify:

### Local Testing
- [ ] Game starts without crashes
- [ ] Player can spawn (no "need bots to fill" error)
- [ ] Player can move, jump, shoot
- [ ] Player can respawn after death
- [ ] HUD shows correct health/ammo

### Network Testing (2 clients)
- [ ] Client 1 creates room (no bots spawned)
- [ ] Client 2 joins room (teams balance 1v1)
- [ ] Both clients show each other on screen
- [ ] Both can shoot each other
- [ ] Damage/death synchronizes
- [ ] Match ends correctly with 2 players
- [ ] Results screen shows correct scores

### Edge Cases
- [ ] 1 player joins room, tries to start (rejected: need ≥2)
- [ ] 3 players in a room: team assignment works (2v1 or 1v2)
- [ ] Player leaves, match continues with remaining humans
- [ ] Player rejoins (new instance), gets new player_id

---

## 6. ROLLBACK PLAN

If bot removal breaks something:

**Immediate**: Revert `godot/scripts/game/GameRoot.gd` to previous version
```bash
git checkout HEAD -- godot/scripts/game/GameRoot.gd
```

**Root cause analysis**: Check if other systems depend on bot presence
- Respawn logic assuming 8 players?
- Animation system assuming players/bots mix?
- Damage/health assuming specific player IDs?

**Long-term fix**: Identify dependency and decouple from bot assumption

---

## 7. POST-REMOVAL OBSERVATIONS

### No Longer Needed
- BotController.gd - no longer instantiated
- `_fill_bots()` / `_fill_bots_net()` functions
- Bot skill scaling logic
- Bot state machine ticking

### Still Needed
- BotController.gd code reference (kept for archive/documentation)
- Combat system (unchanged, works for players)
- Animation system (unchanged, works for players)
- Networking (unchanged, works for players)

### Opportunities for Improvement
1. **Player-only optimizations**: Disable bot-specific code paths
2. **Minimum player validation**: Enforce 2v2 or 1v1 minimums
3. **Graceful degradation**: Handle mid-match disconnects better (don't end match immediately)
4. **Spectator mode**: Allow observers to join without filling slots

---

## Summary

**Lines of code to remove**: ~150 lines (bot spawning functions)  
**Files to modify**: 1 (`GameRoot.gd`)  
**Breaking changes**: Offline single-player mode (acceptable trade-off)  
**Risk level**: LOW  
**Testing scope**: 2-player online match

**After Phase 2 completes**:
- Bots completely removed from gameplay
- Pure human-only multiplayer functional
- Architecture ready for PHASE 3: Dedicated server implementation
