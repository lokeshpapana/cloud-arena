class_name RoomRegistry
extends Node

## Cloud-based room registry for internet multiplayer
## Registers rooms on a central server so players across different networks can find each other

signal room_registered(code: String, success: bool)
signal room_lookup_complete(code: String, found: bool, host_data: Dictionary)
signal registry_error(error: String)

var registry_url := ""
var last_heartbeat := 0.0
var heartbeat_interval := 30.0  # Send heartbeat every 30 seconds
var my_room_code := ""
var _request_counter := 0  # Track requests for debugging

func _ready() -> void:
	pass  # No global HTTPRequest anymore; create per-request

func set_registry_url(url: String) -> void:
	"""Set the room registry server URL"""
	registry_url = url
	if not registry_url.ends_with("/"):
		registry_url += "/"
	print("[RoomRegistry] Registry URL: %s" % registry_url)

func _create_http_request(callback_name: String) -> HTTPRequest:
	"""Create a new HTTPRequest node for this operation"""
	var http = HTTPRequest.new()
	http.timeout = 10.0  # Match MonitorLink's timeout pattern
	http.name = callback_name  # Name it after callback for debugging
	add_child(http)
	http.request_completed.connect(Callable(self, callback_name))
	print("[RoomRegistry] Created HTTPRequest %s (node id=%d, timeout=10s)" % [callback_name, http.get_instance_id()])
	return http

func register_room(code: String, host_ip: String, port: int, host_name: String, 
                   max_players: int = 8, current_players: int = 1) -> void:
	"""Register a new room on the registry server"""
	if registry_url == "":
		push_error("[RoomRegistry] No registry URL set!")
		registry_error.emit("No registry URL configured")
		return
	
	my_room_code = code
	
	var data := {
		"code": code,
		"host_ip": host_ip,
		"port": port,
		"host_name": host_name,
		"max_players": max_players,
		"current_players": current_players
	}
	
	var url := registry_url + "registry/rooms/register"
	var body := JSON.stringify(data)
	var headers := ["Content-Type: application/json"]
	
	_request_counter += 1
	var req_id = _request_counter
	
	print("[RoomRegistry] ===== REQUEST #%d: REGISTER =====" % req_id)
	print("[RoomRegistry] Registering room %s at %s:%d" % [code, host_ip, port])
	print("[RoomRegistry] POST URL: %s" % url)
	print("[RoomRegistry] Headers: %s" % headers)
	print("[RoomRegistry] Body: %s" % body)
	
	var http = _create_http_request("_on_register_completed")
	var err := http.request(url, headers, HTTPClient.METHOD_POST, body)
	
	print("[RoomRegistry] Request #%d sent with error code: %d" % [req_id, err])
	
	if err != OK:
		push_error("[RoomRegistry] Request #%d failed to send: %d" % [req_id, err])
		registry_error.emit("Failed to send registration request")
		room_registered.emit(code, false)
	else:
		print("[RoomRegistry] Request #%d successfully queued" % req_id)


func lookup_room(code: String) -> void:
	"""Look up a room by code"""
	if registry_url == "":
		push_error("[RoomRegistry] No registry URL set!")
		registry_error.emit("No registry URL configured")
		return
	
	var url := registry_url + "registry/rooms/" + code
	var headers := ["Content-Type: application/json"]
	
	print("[RoomRegistry] ===== LOOKUP REQUEST =====")
	print("[RoomRegistry] Code: %s" % code)
	print("[RoomRegistry] Registry URL: %s" % registry_url)
	print("[RoomRegistry] Full URL: %s" % url)
	print("[RoomRegistry] ========================" )
	
	var http = _create_http_request("_on_lookup_completed")
	var err := http.request(url, headers, HTTPClient.METHOD_GET)
	if err != OK:
		push_error("[RoomRegistry] Failed to send lookup request: %d" % err)
		registry_error.emit("Failed to send lookup request")
		room_lookup_complete.emit(code, false, {})
	
	print("[RoomRegistry] Lookup request sent (error=%d)" % err)


func send_heartbeat(current_players: int = 1) -> void:
	"""Send heartbeat to keep room alive"""
	if my_room_code == "" or registry_url == "":
		return
	
	var data := {
		"code": my_room_code,
		"current_players": current_players
	}
	
	var url := registry_url + "registry/rooms/heartbeat"
	var body := JSON.stringify(data)
	var headers := ["Content-Type: application/json"]
	
	var http = _create_http_request("_on_heartbeat_completed")
	var err := http.request(url, headers, HTTPClient.METHOD_POST, body)
	if err != OK:
		print("[RoomRegistry] Heartbeat failed: %d" % err)

func unregister_room(code: String) -> void:
	"""Unregister a room from the registry"""
	if registry_url == "":
		return
	
	var data := {"code": code}
	var url := registry_url + "registry/rooms/unregister"
	var body := JSON.stringify(data)
	var headers := ["Content-Type: application/json"]
	
	print("[RoomRegistry] Unregistering room %s" % code)
	
	var http = _create_http_request("_on_unregister_completed")
	var err := http.request(url, headers, HTTPClient.METHOD_POST, body)
	if err != OK:
		print("[RoomRegistry] Failed to unregister: %d" % err)
	
	my_room_code = ""

func _process(delta: float) -> void:
	# Send periodic heartbeat for registered room
	if my_room_code != "":
		last_heartbeat += delta
		if last_heartbeat >= heartbeat_interval:
			last_heartbeat = 0.0
			send_heartbeat()

func _on_register_completed(result: int, response_code: int, headers: PackedStringArray, body: PackedByteArray) -> void:
	"""Handle registration response"""
	var response_text := body.get_string_from_utf8()
	var body_hex = ""
	
	print("[RoomRegistry] ===== REGISTER CALLBACK FIRED =====")
	print("[RoomRegistry] Result: %d" % result)
	print("[RoomRegistry] Response Code: %d" % response_code)
	print("[RoomRegistry] Headers count: %d" % headers.size())
	
	# Log each header individually
	for i in range(headers.size()):
		print("[RoomRegistry] Header[%d]: %s" % [i, headers[i]])
	
	# Log body data in detail
	print("[RoomRegistry] Body size: %d bytes" % body.size())
	if body.size() > 0:
		# Log hex dump
		body_hex = body.hex_encode()
		print("[RoomRegistry] Body (hex): %s" % body_hex)
		# Log as text
		print("[RoomRegistry] Body (text): %s" % response_text)
		# Try to parse
		var json = JSON.new()
		if json.parse(response_text) == OK:
			print("[RoomRegistry] JSON parsed: %s" % json.data)
		else:
			print("[RoomRegistry] Failed to parse JSON")
	else:
		print("[RoomRegistry] EMPTY BODY - 0 bytes received!")
	
	print("[RoomRegistry] ===== END CALLBACK DEBUG =====")
	
	if result != HTTPRequest.RESULT_SUCCESS:
		push_error("[RoomRegistry] Registration failed: result=%d" % result)
		registry_error.emit("HTTP request failed: result %d" % result)
		room_registered.emit(my_room_code, false)
		return
	
	if response_code != 200:
		push_error("[RoomRegistry] Registration returned %d" % response_code)
		registry_error.emit("Server returned %d" % response_code)
		room_registered.emit(my_room_code, false)
		return
	
	# Empty body check - do NOT proceed if body is empty
	if body.size() == 0:
		push_error("[RoomRegistry] EMPTY BODY - Cannot parse registration response!")
		registry_error.emit("Empty response body from registry server")
		room_registered.emit(my_room_code, false)
		return
	
	var json := JSON.new()
	var parse_err := json.parse(response_text)
	if parse_err != OK:
		push_error("[RoomRegistry] Failed to parse JSON: %s" % response_text)
		registry_error.emit("Invalid server response")
		room_registered.emit(my_room_code, false)
		return
	
	var data: Dictionary = json.data
	print("[RoomRegistry] Parsed JSON: %s" % json.data)
	
	if data.get("ok", false):
		print("[RoomRegistry] ✓ Room %s registered successfully" % my_room_code)
		room_registered.emit(my_room_code, true)
	else:
		var error = data.get("error", "Unknown error")
		push_error("[RoomRegistry] Server error: %s" % error)
		registry_error.emit(error)
		room_registered.emit(my_room_code, false)

func _on_lookup_completed(result: int, response_code: int, headers: PackedStringArray, body: PackedByteArray) -> void:
	"""Handle lookup response"""
	var response_text := body.get_string_from_utf8()
	
	print("[RoomRegistry] ===== LOOKUP CALLBACK FIRED =====")
	print("[RoomRegistry] HTTP result: %d" % result)
	print("[RoomRegistry] Response Code: %d" % response_code)
	print("[RoomRegistry] Headers (%d): %s" % [headers.size(), headers])
	print("[RoomRegistry] Body size: %d bytes" % body.size())
	if body.size() > 0:
		print("[RoomRegistry] Body hex: %s" % body.hex_encode())
		print("[RoomRegistry] Body text: %s" % response_text)
	else:
		print("[RoomRegistry] EMPTY BODY!")
	print("[RoomRegistry] ===== END CALLBACK DEBUG =====")
	
	if result != HTTPRequest.RESULT_SUCCESS:
		push_error("[RoomRegistry] Lookup failed: result=%d" % result)
		registry_error.emit("HTTP request failed")
		room_lookup_complete.emit("", false, {})
		return
	
	if response_code == 404:
		print("[RoomRegistry] ✗ Room not found (404)")
		room_lookup_complete.emit("", false, {})
		return
	
	if response_code != 200:
		push_error("[RoomRegistry] Lookup returned %d" % response_code)
		registry_error.emit("Server error")
		room_lookup_complete.emit("", false, {})
		return
	
	if body.size() == 0:
		push_error("[RoomRegistry] EMPTY BODY - Cannot parse lookup response!")
		registry_error.emit("Empty response body from registry server")
		room_lookup_complete.emit("", false, {})
		return
	
	var json := JSON.new()
	var parse_err := json.parse(response_text)
	if parse_err != OK:
		push_error("[RoomRegistry] Failed to parse lookup response: %s" % response_text)
		registry_error.emit("Invalid response")
		room_lookup_complete.emit("", false, {})
		return
	
	var data: Dictionary = json.data
	var code = str(data.get("code", ""))
	
	if code != "":
		print("[RoomRegistry] ✓ Room %s found: host=%s port=%d" % [code, data.get("host"), data.get("port")])
		room_lookup_complete.emit(code, true, data)
	else:
		print("[RoomRegistry] ✗ Invalid room data in response: %s" % data)
		room_lookup_complete.emit("", false, {})

func _on_heartbeat_completed(result: int, response_code: int, headers: PackedStringArray, body: PackedByteArray) -> void:
	"""Handle heartbeat response"""
	if result != HTTPRequest.RESULT_SUCCESS:
		print("[RoomRegistry] Heartbeat failed: result=%d" % result)
	elif response_code != 200:
		print("[RoomRegistry] Heartbeat returned %d" % response_code)
	else:
		print("[RoomRegistry] Heartbeat sent successfully")

func _on_unregister_completed(result: int, response_code: int, headers: PackedStringArray, body: PackedByteArray) -> void:
	"""Handle unregister response"""
	if result != HTTPRequest.RESULT_SUCCESS:
		print("[RoomRegistry] Unregister failed: result=%d" % result)
	elif response_code != 200:
		print("[RoomRegistry] Unregister returned %d" % response_code)
	else:
		print("[RoomRegistry] Room unregistered successfully")

