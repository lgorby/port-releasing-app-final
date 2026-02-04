#!/usr/bin/env python3
"""Test script to verify all imports work correctly."""

import sys
print(f"Python version: {sys.version}")

# Test core imports
try:
    import customtkinter as ctk
    print("customtkinter imported successfully")
except ImportError as e:
    print(f"ERROR: Failed to import customtkinter: {e}")
    sys.exit(1)

try:
    import psutil
    print("psutil imported successfully")
except ImportError as e:
    print(f"ERROR: Failed to import psutil: {e}")
    sys.exit(1)

# Test application imports
try:
    from src.services.port_scanner import PortScanner
    print("PortScanner imported successfully")
except ImportError as e:
    print(f"ERROR: Failed to import PortScanner: {e}")
    sys.exit(1)

try:
    from src.services.classifier import PortClassifier
    print("PortClassifier imported successfully")
except ImportError as e:
    print(f"ERROR: Failed to import PortClassifier: {e}")
    sys.exit(1)

try:
    from src.utils.platform import get_platform, get_kill_command
    print("Platform utils imported successfully")
    print(f"Detected platform: {get_platform()}")
except ImportError as e:
    print(f"ERROR: Failed to import platform utils: {e}")
    sys.exit(1)

# Test port scanner functionality
try:
    scanner = PortScanner()
    ports = scanner.scan()
    print(f"Port scanner working - found {len(ports)} ports")
except Exception as e:
    print(f"ERROR: Port scanner failed: {e}")
    sys.exit(1)

# Test classifier functionality
try:
    classifier = PortClassifier()
    if ports:
        risk = classifier.classify(ports[0])
        print(f"Classifier working - sample port risk: {risk}")
    else:
        print("Classifier initialized (no ports to test)")
except Exception as e:
    print(f"ERROR: Classifier failed: {e}")
    sys.exit(1)

print("\nAll imports and basic functionality tests PASSED!")
