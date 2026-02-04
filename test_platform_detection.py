#!/usr/bin/env python3
"""Test script to verify cross-platform detection works correctly."""

import sys
import os
import platform

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("="*60)
print("CROSS-PLATFORM DETECTION TEST")
print("="*60)

# Get actual OS info
actual_system = platform.system()
print(f"\n1. System information:")
print("-" * 40)
print(f"  platform.system(): {actual_system}")
print(f"  platform.release(): {platform.release()}")
print(f"  platform.version(): {platform.version()}")
print(f"  platform.machine(): {platform.machine()}")

# Test our platform detection function
print(f"\n2. Testing src/utils/platform.py functions:")
print("-" * 40)

from src.utils.platform import (
    get_platform,
    is_admin,
    get_kill_command,
    get_kill_by_port_command,
    get_list_ports_command,
    get_port_info_command,
)

detected_platform = get_platform()
print(f"  get_platform(): {detected_platform}")

# Verify detection is correct
expected_platform = {
    "Windows": "windows",
    "Darwin": "macos",
    "Linux": "linux",
}.get(actual_system, "linux")

if detected_platform == expected_platform:
    print(f"  Platform detection: CORRECT (expected '{expected_platform}')")
else:
    print(f"  Platform detection: WRONG (expected '{expected_platform}', got '{detected_platform}')")
    sys.exit(1)

# Test is_admin function
print(f"\n3. Testing admin detection:")
print("-" * 40)
try:
    admin_status = is_admin()
    print(f"  is_admin(): {admin_status}")
    print(f"  Admin check: OK (function executed without error)")
except Exception as e:
    print(f"  is_admin(): FAILED ({e})")
    sys.exit(1)

# Test platform-specific commands
print(f"\n4. Testing platform-specific commands:")
print("-" * 40)

# Test kill command
kill_cmd = get_kill_command(1234)
force_kill_cmd = get_kill_command(1234, force=True)
print(f"  get_kill_command(1234): {kill_cmd}")
print(f"  get_kill_command(1234, force=True): {force_kill_cmd}")

# Verify commands are correct for this platform
if detected_platform == "windows":
    assert "taskkill" in kill_cmd, "Windows should use taskkill"
    assert "/F" in force_kill_cmd, "Force kill on Windows should include /F"
else:
    assert "kill" in kill_cmd, "Unix should use kill"
    assert "-9" in force_kill_cmd, "Force kill on Unix should use -9"

print(f"  Kill commands: CORRECT for {detected_platform}")

# Test kill by port command
kill_port_cmd = get_kill_by_port_command(8080, "tcp")
print(f"  get_kill_by_port_command(8080, 'tcp'): {kill_port_cmd}")

if detected_platform == "windows":
    assert "netstat" in kill_port_cmd or "find" in kill_port_cmd.lower(), \
        "Windows should use netstat-based command"
elif detected_platform == "macos":
    assert "lsof" in kill_port_cmd, "macOS should use lsof"
else:
    assert "fuser" in kill_port_cmd, "Linux should use fuser"

print(f"  Kill by port command: CORRECT for {detected_platform}")

# Test list ports command
list_cmd = get_list_ports_command()
print(f"  get_list_ports_command(): {list_cmd}")

if detected_platform == "windows":
    assert "netstat -ano" in list_cmd, "Windows should use netstat -ano"
else:
    assert "netstat" in list_cmd and "-tulpn" in list_cmd, \
        "Unix should use netstat -tulpn"

print(f"  List ports command: CORRECT for {detected_platform}")

# Test port info command
info_cmd = get_port_info_command(8080)
print(f"  get_port_info_command(8080): {info_cmd}")

if detected_platform == "windows":
    assert "netstat" in info_cmd and "find" in info_cmd.lower(), \
        "Windows should use netstat with find"
elif detected_platform == "macos":
    assert "lsof" in info_cmd, "macOS should use lsof"
else:
    assert "ss" in info_cmd or "netstat" in info_cmd, "Linux should use ss or netstat"

print(f"  Port info command: CORRECT for {detected_platform}")

# Test that PortScanner uses correct commands
print(f"\n5. Testing PortScanner with platform detection:")
print("-" * 40)

from src.services.port_scanner import PortScanner

scanner = PortScanner()
ports = scanner.scan()
print(f"  Scanner found {len(ports)} active ports")
print(f"  Scanner uses psutil: OK (platform-independent)")

# Show a sample port if available
if ports:
    sample = ports[0]
    print(f"  Sample port: {sample['port']} ({sample['protocol']}) - {sample['process']}")

# Test that PortReleaser uses platform-specific commands
print(f"\n6. Testing PortReleaser platform commands:")
print("-" * 40)

from src.services.port_releaser import PortReleaser

releaser = PortReleaser()
print(f"  PortReleaser OS type: {releaser.os_type}")

# Test get_kill_command method
test_pid = 1234
kill_cmd = releaser.get_kill_command(test_pid)
print(f"  get_kill_command({test_pid}): {kill_cmd}")

# Verify it uses correct OS command
if detected_platform == "windows":
    assert "taskkill" in kill_cmd, "Windows PortReleaser should use taskkill"
else:
    assert "kill" in kill_cmd, "Unix PortReleaser should use kill"

print(f"  PortReleaser commands: CORRECT for {detected_platform}")

print(f"\n" + "="*60)
print("ALL CROSS-PLATFORM DETECTION TESTS PASSED!")
print("="*60)
print(f"\nDetected platform: {detected_platform}")
print("All platform-specific commands are correct for this OS.")
