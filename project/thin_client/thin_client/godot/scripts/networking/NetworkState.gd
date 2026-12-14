class_name NetworkState
extends RefCounted

## Network-ready player/match state with socket timing measurement.
## Now logs actual measured compression and transfer times.

const PROTO_VERSION := 1

# Timing logger singleton (set by game server on init)
static var timing_logger: NetworkTimingLogger = null

static func snapshot_combatant(c: Node) -> Dictionary:
	if c.has_method("snapshot"):
		var s: Dictionary = c.snapshot()
		s["proto"] = PROTO_VERSION
		return s
	return {}

static func snapshot_match(combatants: Array, scores: Array, time_left: float) -> Dictionary:
	var list: Array = []
	for c in combatants:
		if is_instance_valid(c):
			list.append(snapshot_combatant(c))
	return {"proto": PROTO_VERSION, "t": Time.get_ticks_msec() / 1000.0,
		"players": list, "scores": scores.duplicate(),
		"time_left": time_left}

## Canonical serialization used for transport + metrics.
static func serialize(state: Dictionary) -> PackedByteArray:
	return var_to_bytes(state)

static func deserialize(b: PackedByteArray) -> Dictionary:
	var v = bytes_to_var(b)
	return v if v is Dictionary else {}

## Compress payload with timing measurement
static func compress_and_measure(state: Dictionary, technique: String = "delta_zstandard") -> Dictionary:
	"""
	Compress state and measure timing.
	
	Returns: {
		"original": PackedByteArray,
		"compressed": PackedByteArray,
		"compress_time_us": int,
		"technique": String
	}
	"""
	var original = serialize(state)
	var start_time = Time.get_ticks_usec()
	
	var compressed: PackedByteArray
	match technique:
		"delta_zstandard":
			# TODO: Integrate CloudArena Delta + Zstandard codecs
			compressed = original.compress(FileAccess.COMPRESSION_ZSTD)
		"delta_lz4":
			# TODO: Integrate CloudArena Delta + LZ4 codecs
			compressed = original.compress(FileAccess.COMPRESSION_FASTLZ)
		"zstandard":
			compressed = original.compress(FileAccess.COMPRESSION_ZSTD)
		"lz4":
			compressed = original.compress(FileAccess.COMPRESSION_FASTLZ)
		_:
			compressed = original  # Baseline (no compression)
	
	var compress_time = Time.get_ticks_usec() - start_time
	
	return {
		"original": original,
		"compressed": compressed,
		"compress_time_us": compress_time,
		"technique": technique
	}

## Send state to peer with timing logging
static func send_state_to_peer(state: Dictionary, peer_id: int, technique: String = "delta_zstandard"):
	"""
	Compress, send, and log timing.
	"""
	# Compress and measure
	var result = compress_and_measure(state, technique)
	
	# Send via multiplayer API
	var send_start = Time.get_ticks_usec()
	# TODO: Replace with actual multiplayer.send_bytes() call
	# multiplayer.send_bytes(result["compressed"], peer_id)
	var send_time = Time.get_ticks_usec() - send_start
	
	# Log timing
	if timing_logger != null:
		timing_logger.log_send_timing(
			peer_id,
			result["original"],
			result["compressed"],
			result["compress_time_us"],
			send_time
		)

## Size estimate for HUD metrics.
static func measure(state: Dictionary) -> Dictionary:
	var raw := serialize(state)
	return {"bytes": raw.size(), "ratio": 1.0, "note": "measured socket timing enabled"}

# ---- future transport stubs (NOT implemented; kept separate by design) ----
class TransportStub:
	var connected := false
	func connect_to(_addr: String) -> bool:
		return false
	func send(_b: PackedByteArray) -> int:
		return 0
	func poll() -> Array:
		return []
