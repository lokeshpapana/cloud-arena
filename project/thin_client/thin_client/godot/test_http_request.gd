#!/usr/bin/env -S godot --headless --script
# Standalone test for Godot HTTPRequest against proxy
extends Node

var http_request: HTTPRequest

func _ready() -> void:
	# Create HTTPRequest node
	http_request = HTTPRequest.new()
	http_request.timeout = 10.0
	add_child(http_request)
	http_request.request_completed.connect(_on_response)
	
	# Prepare request
	var url = "http://127.0.0.1:10000/registry/rooms/register"
	var headers = ["Content-Type: application/json"]
	var body = JSON.stringify({
		"code": "345678",
		"host_ip": "127.0.0.1",
		"port": 10001,
		"host_name": "GodotTest",
		"max_players": 8,
		"current_players": 1
	})
	
	print("[TEST_GODOT] Sending POST to %s" % url)
	print("[TEST_GODOT] Body: %s" % body)
	
	var err = http_request.request(url, headers, HTTPClient.METHOD_POST, body)
	if err != OK:
		print("[TEST_GODOT] ERROR: Failed to send request: %d" % err)
		get_tree().quit(1)
	else:
		print("[TEST_GODOT] Request sent successfully")

func _on_response(result: int, response_code: int, headers: PackedStringArray, body: PackedByteArray) -> void:
	print("\n[TEST_GODOT] ===== RESPONSE RECEIVED =====")
	print("[TEST_GODOT] Result: %d" % result)
	print("[TEST_GODOT] Response Code: %d" % response_code)
	print("[TEST_GODOT] Headers:")
	for h in headers:
		print("[TEST_GODOT]   %s" % h)
	print("[TEST_GODOT] Body Size: %d bytes" % body.size())
	print("[TEST_GODOT] Body Text: '%s'" % body.get_string_from_utf8())
	
	if body.size() > 0:
		var json = JSON.new()
		json.parse(body.get_string_from_utf8())
		print("[TEST_GODOT] Parsed JSON: %s" % json.data)
		print("[TEST_GODOT] SUCCESS!")
	else:
		print("[TEST_GODOT] FAILURE: Empty body!")
	
	get_tree().quit(0)
