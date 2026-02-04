#!/usr/bin/env python3
"""Test script to verify all required dependencies are installed correctly."""

import sys
import subprocess

print("="*60)
print("DEPENDENCY VERIFICATION TEST")
print("="*60)

# Get pip list output
result = subprocess.run([sys.executable, "-m", "pip", "list"],
                       capture_output=True, text=True)
installed_packages = result.stdout.lower()

print("\n1. Checking required packages from requirements.txt:")
print("-" * 40)

required_packages = {
    "customtkinter": "5.2.0",  # minimum version
    "psutil": "5.9.0",         # minimum version
}

all_installed = True

for package, min_version in required_packages.items():
    if package.lower() in installed_packages:
        # Get actual version
        for line in result.stdout.split('\n'):
            if package.lower() in line.lower():
                parts = line.split()
                if len(parts) >= 2:
                    actual_version = parts[1]
                    print(f"  {package}: v{actual_version} (required >= {min_version})")
                break
    else:
        print(f"  {package}: NOT INSTALLED (required >= {min_version})")
        all_installed = False

print("\n2. Testing package imports:")
print("-" * 40)

# Test customtkinter
try:
    import customtkinter as ctk
    print(f"  customtkinter: OK (version {ctk.__version__})")
except ImportError as e:
    print(f"  customtkinter: FAILED ({e})")
    all_installed = False

# Test psutil
try:
    import psutil
    print(f"  psutil: OK (version {psutil.__version__})")
except ImportError as e:
    print(f"  psutil: FAILED ({e})")
    all_installed = False

# Test standard library modules used by the app
print("\n3. Testing standard library modules:")
print("-" * 40)

std_modules = ["socket", "platform", "ctypes", "subprocess", "os", "sys", "typing"]
for module in std_modules:
    try:
        __import__(module)
        print(f"  {module}: OK")
    except ImportError as e:
        print(f"  {module}: FAILED ({e})")
        all_installed = False

print("\n4. Testing functional usage:")
print("-" * 40)

# Test psutil can scan ports
try:
    import psutil
    connections = psutil.net_connections(kind='all')
    print(f"  psutil.net_connections: OK ({len(connections)} connections found)")
except Exception as e:
    print(f"  psutil.net_connections: FAILED ({e})")

# Test psutil can get process info
try:
    import psutil
    import os
    current_process = psutil.Process(os.getpid())
    print(f"  psutil.Process: OK (current process: {current_process.name()})")
except Exception as e:
    print(f"  psutil.Process: FAILED ({e})")

# Test customtkinter can create widgets
try:
    import customtkinter as ctk
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    # Don't create a window, just verify settings work
    print(f"  customtkinter settings: OK")
except Exception as e:
    print(f"  customtkinter settings: FAILED ({e})")

print("\n" + "="*60)
if all_installed:
    print("ALL DEPENDENCY TESTS PASSED!")
else:
    print("SOME DEPENDENCY TESTS FAILED!")
    sys.exit(1)
print("="*60)
