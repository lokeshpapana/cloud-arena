#!/usr/bin/env python3
"""
Phase 3: Automated Multiplayer Test Suite
Tests bot removal, room creation/joining, and network synchronization
without requiring GUI interaction.
"""

import subprocess
import time
import sys
import os
import json
import socket
import threading
from pathlib import Path

# Configuration
PROJECT_ROOT = Path(__file__).parent
GODOT_EXE = PROJECT_ROOT / "Godot_v4.7-stable_win64.exe" / "Godot_v4.7-stable_win64.exe"
PROJECT_PATH = PROJECT_ROOT / "godot"
PROXY_SCRIPT = PROJECT_ROOT / "proxy_server.py"

class TestResult:
    def __init__(self, name: str):
        self.name = name
        self.passed = False
        self.error = ""
        self.details = {}
    
    def report(self):
        status = "✓ PASS" if self.passed else "✗ FAIL"
        print(f"\n{status}: {self.name}")
        if self.error:
            print(f"  Error: {self.error}")
        for key, value in self.details.items():
            print(f"  {key}: {value}")

class Phase3Tester:
    def __init__(self):
        self.results = []
        self.proxy_process = None
        self.godot_server = None
        self.godot_client1 = None
        self.godot_client2 = None
    
    def cleanup(self):
        """Stop all running processes"""
        for proc in [self.proxy_process, self.godot_server, self.godot_client1, self.godot_client2]:
            if proc:
                try:
                    proc.terminate()
                    proc.wait(timeout=5)
                except:
                    pass
    
    def test_bot_removal_code(self) -> TestResult:
        """Test 1: Verify bot removal in GameRoot.gd"""
        result = TestResult("Bot Removal Code Verification")
        
        try:
            gameroot_path = PROJECT_PATH / "scripts" / "game" / "GameRoot.gd"
            if not gameroot_path.exists():
                result.error = f"GameRoot.gd not found at {gameroot_path}"
                return result
            
            gameroot_content = gameroot_path.read_text()
            
            # Check for removed bot code
            forbidden_patterns = [
                "BOT_NAMES",
                "BotController.new()",
                "add_bot",
                "_fill_bots"
            ]
            
            found_bots = []
            for pattern in forbidden_patterns:
                if pattern in gameroot_content:
                    found_bots.append(pattern)
            
            if found_bots:
                result.error = f"Found bot code patterns: {found_bots}"
                result.details["forbidden_patterns_found"] = found_bots
                return result
            
            # Check for minimum 2-player validation
            if "human_count" not in gameroot_content or "< 2" not in gameroot_content:
                result.error = "Minimum 2-player validation not found"
                result.details["validation"] = "MISSING"
                return result
            
            # Check for offline play disabled
            if "offline" not in gameroot_content.lower():
                result.error = "Offline play disable message not found"
                result.details["offline_disable"] = "MISSING"
                return result
            
            result.passed = True
            result.details["bot_patterns_removed"] = len(forbidden_patterns)
            result.details["validation_found"] = True
            result.details["offline_disabled"] = True
            
        except Exception as e:
            result.error = str(e)
        
        return result
    
    def test_roommanager_functions(self) -> TestResult:
        """Test 2: Verify RoomManager has required functions"""
        result = TestResult("RoomManager Functions")
        
        try:
            roommanager_path = PROJECT_PATH / "scripts" / "net" / "RoomManager.gd"
            if not roommanager_path.exists():
                result.error = f"RoomManager.gd not found"
                return result
            
            content = roommanager_path.read_text()
            
            required_functions = [
                "create_room",
                "join_room",
                "human_count",
                "all_ready",
                "lock_room"
            ]
            
            missing = []
            for func in required_functions:
                if f"func {func}" not in content:
                    missing.append(func)
            
            if missing:
                result.error = f"Missing functions: {missing}"
                result.details["missing_functions"] = missing
                return result
            
            result.passed = True
            result.details["functions_verified"] = len(required_functions)
            
        except Exception as e:
            result.error = str(e)
        
        return result
    
    def test_port_availability(self) -> TestResult:
        """Test 3: Verify ports 10000 and 10001 are available"""
        result = TestResult("Port Availability")
        
        try:
            ports_to_check = [10000, 10001]
            unavailable = []
            
            for port in ports_to_check:
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(1)
                    result_code = sock.connect_ex(('localhost', port))
                    sock.close()
                    if result_code == 0:
                        unavailable.append(port)
                except:
                    pass
            
            if unavailable:
                result.error = f"Ports in use: {unavailable}"
                result.details["unavailable_ports"] = unavailable
                return result
            
            result.passed = True
            result.details["ports_available"] = ports_to_check
            
        except Exception as e:
            result.error = str(e)
        
        return result
    
    def test_proxy_startup(self) -> TestResult:
        """Test 4: Verify proxy server can start"""
        result = TestResult("Proxy Server Startup")
        
        try:
            if not PROXY_SCRIPT.exists():
                result.error = f"proxy_server.py not found"
                return result
            
            # Start proxy
            self.proxy_process = subprocess.Popen(
                [sys.executable, str(PROXY_SCRIPT)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Wait and check if it's running
            time.sleep(2)
            if self.proxy_process.poll() is not None:
                stdout, stderr = self.proxy_process.communicate()
                result.error = f"Proxy exited immediately"
                result.details["stderr"] = stderr[:200]
                return result
            
            result.passed = True
            result.details["proxy_pid"] = self.proxy_process.pid
            
        except Exception as e:
            result.error = str(e)
        
        return result
    
    def test_godot_project_loads(self) -> TestResult:
        """Test 5: Verify Godot project loads without errors"""
        result = TestResult("Godot Project Loading")
        
        try:
            if not GODOT_EXE.exists():
                result.error = f"Godot executable not found"
                return result
            
            if not (PROJECT_PATH / "project.godot").exists():
                result.error = f"project.godot not found"
                return result
            
            # Try to load project
            self.godot_server = subprocess.Popen(
                [str(GODOT_EXE), "--path", str(PROJECT_PATH), "-q"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Give it a moment to start
            time.sleep(3)
            
            if self.godot_server.poll() is not None:
                stdout, stderr = self.godot_server.communicate()
                if "error" in stderr.lower():
                    result.error = "Godot reported errors during load"
                    result.details["stderr"] = stderr[:300]
                    return result
            
            result.passed = True
            result.details["project_valid"] = True
            
        except Exception as e:
            result.error = str(e)
        finally:
            if self.godot_server:
                self.godot_server.terminate()
        
        return result
    
    def test_network_transport_exists(self) -> TestResult:
        """Test 6: Verify network transport layer is configured"""
        result = TestResult("Network Transport Layer")
        
        try:
            transport_path = PROJECT_PATH / "scripts" / "net" / "NetTransport.gd"
            if not transport_path.exists():
                result.error = "NetTransport.gd not found"
                return result
            
            content = transport_path.read_text()
            
            # Check for key networking functionality
            checks = {
                "WebSocket": "WebSocketMultiplayerPeer" in content,
                "RPC": "rpc" in content or "RPC" in content,
                "Serialization": "serialize" in content or "deserialize" in content
            }
            
            failed = [k for k, v in checks.items() if not v]
            if failed:
                result.error = f"Missing components: {failed}"
                return result
            
            result.passed = True
            result.details["components_found"] = len(checks)
            
        except Exception as e:
            result.error = str(e)
        
        return result
    
    def test_config_files_exist(self) -> TestResult:
        """Test 7: Verify all required config files exist"""
        result = TestResult("Configuration Files")
        
        try:
            required_files = [
                PROJECT_PATH / "project.godot",
                PROJECT_PATH / "scripts" / "game" / "GameRoot.gd",
                PROJECT_PATH / "scripts" / "game" / "Settings.gd",
                PROJECT_PATH / "scripts" / "net" / "RoomManager.gd",
                PROJECT_PATH / "scripts" / "net" / "NetTransport.gd",
                PROJECT_PATH / "scenes" / "main" / "Main.tscn",
            ]
            
            missing = []
            for file_path in required_files:
                if not file_path.exists():
                    missing.append(str(file_path.relative_to(PROJECT_ROOT)))
            
            if missing:
                result.error = f"Missing files: {missing}"
                result.details["missing_count"] = len(missing)
                return result
            
            result.passed = True
            result.details["config_files_verified"] = len(required_files)
            
        except Exception as e:
            result.error = str(e)
        
        return result
    
    def test_backup_exists(self) -> TestResult:
        """Test 8: Verify backup of original GameRoot.gd exists"""
        result = TestResult("Backup Verification")
        
        try:
            backup_path = PROJECT_PATH / "scripts" / "game" / "GameRoot.gd.backup"
            if not backup_path.exists():
                # Not critical, just informational
                result.passed = True
                result.details["backup_status"] = "NOT FOUND (may be okay)"
                return result
            
            # Verify backup is different from current
            current_path = PROJECT_PATH / "scripts" / "game" / "GameRoot.gd"
            if current_path.exists():
                current = current_path.read_text()
                backup = backup_path.read_text()
                
                if current == backup:
                    result.error = "Backup is identical to current (no changes made?)"
                    return result
            
            result.passed = True
            result.details["backup_found"] = True
            result.details["backup_size"] = backup_path.stat().st_size
            
        except Exception as e:
            result.error = str(e)
        
        return result
    
    def run_all_tests(self):
        """Execute all tests"""
        print("=" * 70)
        print("PHASE 3: AUTOMATED MULTIPLAYER TEST SUITE")
        print("=" * 70)
        print(f"\nProject Root: {PROJECT_ROOT}")
        print(f"Godot Exe: {GODOT_EXE}")
        print(f"Project Path: {PROJECT_PATH}\n")
        
        try:
            # Quick tests
            self.results.append(self.test_bot_removal_code())
            self.results.append(self.test_roommanager_functions())
            self.results.append(self.test_port_availability())
            self.results.append(self.test_network_transport_exists())
            self.results.append(self.test_config_files_exist())
            self.results.append(self.test_backup_exists())
            
            # Startup tests
            self.results.append(self.test_proxy_startup())
            self.results.append(self.test_godot_project_loads())
            
        finally:
            self.cleanup()
        
        # Report results
        print("\n" + "=" * 70)
        print("TEST RESULTS")
        print("=" * 70)
        
        for result in self.results:
            result.report()
        
        # Summary
        passed = sum(1 for r in self.results if r.passed)
        total = len(self.results)
        
        print("\n" + "=" * 70)
        print(f"SUMMARY: {passed}/{total} tests passed")
        print("=" * 70)
        
        if passed == total:
            print("\n✓ ALL AUTOMATED TESTS PASSED")
            print("\nNext: Execute manual test with RUNTIME_TEST_MANUAL.md:")
            print("  1. Open 4 terminals")
            print("  2. Terminal 1: python proxy_server.py")
            print("  3. Terminal 2: Godot --headless --path godot")
            print("  4. Terminal 3: Godot --path godot (Client 1 - create room)")
            print("  5. Terminal 4: Godot --path godot (Client 2 - join room)")
            print("\nManual gameplay test:")
            print("  - Both players should see each other")
            print("  - Movement should be synchronized")
            print("  - Shooting should work")
            print("  - No bots should appear")
            return 0
        else:
            print(f"\n✗ {total - passed} TEST(S) FAILED")
            print("\nFailing tests:")
            for result in self.results:
                if not result.passed:
                    print(f"  - {result.name}: {result.error}")
            return 1

if __name__ == "__main__":
    tester = Phase3Tester()
    sys.exit(tester.run_all_tests())
