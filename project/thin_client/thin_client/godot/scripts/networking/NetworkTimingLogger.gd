extends Node
class_name NetworkTimingLogger

## Socket timing measurement for CloudArena compression research
## Logs actual measured socket send/receive times (not simulated)

const MONITOR_API_URL = "http://monitor-api:8901/api/socket_timing"

var socket_timer := {}
var current_match_id := ""
var compression_technique := "delta_zstandard"
var frame_count := 0

# HTTP client for async requests
var http_request: HTTPRequest

func _ready():
	http_request = HTTPRequest.new()
	add_child(http_request)
	
	# Get configuration from environment
	compression_technique = OS.get_environment("COMPRESSION_MODE")
	if compression_technique == "":
		compression_technique = "delta_zstandard"
	
	print("[NetworkTimingLogger] Initialized with technique: ", compression_technique)


func set_match_id(match_id: String):
	"""Set the current match ID for timing logs"""
	current_match_id = match_id
	frame_count = 0
	print("[NetworkTimingLogger] Match ID set: ", match_id)


func log_send_timing(peer_id: int, payload_original: PackedByteArray, 
                     payload_compressed: PackedByteArray, 
                     compress_time_us: int, send_time_us: int):
	"""
	Log compression + send timing for a single frame.
	
	Args:
		peer_id: Recipient peer ID
		payload_original: Uncompressed payload
		payload_compressed: Compressed payload
		compress_time_us: Compression time in microseconds
		send_time_us: Socket send time in microseconds
	"""
	frame_count += 1
	
	var timing_data = {
		"match_id": current_match_id,
		"frame_number": frame_count,
		"peer_id": peer_id,
		"compress_us": compress_time_us,
		"send_us": send_time_us,
		"recv_us": 0,  # Receiver will log this
		"bytes_sent": payload_compressed.size(),
		"bytes_received": 0,
		"technique": compression_technique,
		"compression_ratio": float(payload_original.size()) / float(payload_compressed.size()),
		"timestamp": Time.get_unix_time_from_system()
	}
	
	socket_timer[peer_id] = timing_data
	
	# Send to monitor API (async)
	_send_to_monitor(timing_data)


func log_receive_timing(peer_id: int, recv_time_us: int, 
                        bytes_received: int, decompress_time_us: int):
	"""
	Log receive + decompression timing.
	
	Args:
		peer_id: Sender peer ID
		recv_time_us: Socket receive time in microseconds
		bytes_received: Compressed bytes received
		decompress_time_us: Decompression time in microseconds
	"""
	var timing_data = {
		"match_id": current_match_id,
		"frame_number": frame_count,
		"peer_id": peer_id,
		"compress_us": 0,
		"send_us": 0,
		"recv_us": recv_time_us,
		"bytes_sent": 0,
		"bytes_received": bytes_received,
		"technique": compression_technique,
		"decompress_us": decompress_time_us,
		"timestamp": Time.get_unix_time_from_system()
	}
	
	# Send to monitor API (async)
	_send_to_monitor(timing_data)


func _send_to_monitor(timing_data: Dictionary):
	"""Send timing data to monitor API"""
	if current_match_id == "":
		return  # No active match
	
	# Throttle: only send every 100th frame to stay in Firebase free tier
	if frame_count % 100 != 0:
		return
	
	var json = JSON.stringify(timing_data)
	var headers = ["Content-Type: application/json"]
	
	http_request.request(MONITOR_API_URL, headers, HTTPClient.METHOD_POST, json)


func get_aggregate_stats() -> Dictionary:
	"""
	Get aggregated timing statistics for current match.
	
	Returns:
		Dictionary with avg_compress_ms, avg_send_ms, avg_recv_ms, etc.
	"""
	if socket_timer.is_empty():
		return {}
	
	var total_compress := 0.0
	var total_send := 0.0
	var total_recv := 0.0
	var count := 0
	
	for peer_id in socket_timer.keys():
		var t = socket_timer[peer_id]
		total_compress += t.get("compress_us", 0)
		total_send += t.get("send_us", 0)
		total_recv += t.get("recv_us", 0)
		count += 1
	
	return {
		"avg_compress_ms": (total_compress / count) / 1000.0,
		"avg_send_ms": (total_send / count) / 1000.0,
		"avg_recv_ms": (total_recv / count) / 1000.0,
		"total_transfer_time_ms": (total_compress + total_send + total_recv) / 1000.0,
		"frame_count": frame_count,
		"technique": compression_technique
	}


func print_summary():
	"""Print timing summary to console"""
	var stats = get_aggregate_stats()
	if stats.is_empty():
		print("[NetworkTimingLogger] No timing data recorded")
		return
	
	print("=== Network Timing Summary ===")
	print("  Match ID: ", current_match_id)
	print("  Frames: ", stats.get("frame_count", 0))
	print("  Technique: ", stats.get("technique", "unknown"))
	print("  Avg Compress: %.2f ms" % stats.get("avg_compress_ms", 0.0))
	print("  Avg Send: %.2f ms" % stats.get("avg_send_ms", 0.0))
	print("  Avg Recv: %.2f ms" % stats.get("avg_recv_ms", 0.0))
	print("  Total Transfer Time: %.2f ms" % stats.get("total_transfer_time_ms", 0.0))
	print("==============================")
