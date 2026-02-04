#!/usr/bin/env python3
"""Test script to verify application can initialize without errors."""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing application initialization...")

# Check Python version first
if sys.version_info < (3, 10):
    print(f"ERROR: Python 3.10+ required, got {sys.version}")
    sys.exit(1)
print(f"Python version check passed: {sys.version_info.major}.{sys.version_info.minor}")

# Test main.py check_python_version function
from main import check_python_version
try:
    check_python_version()
    print("main.py check_python_version() passed")
except SystemExit:
    print("ERROR: check_python_version() failed")
    sys.exit(1)

# Test that all view components can be imported
print("\nTesting component imports...")

try:
    from src.views.dashboard import DashboardView
    print("  - DashboardView: OK")
except Exception as e:
    print(f"  - DashboardView: FAILED ({e})")
    sys.exit(1)

try:
    from src.views.port_list import PortListView
    print("  - PortListView: OK")
except Exception as e:
    print(f"  - PortListView: FAILED ({e})")
    sys.exit(1)

try:
    from src.components.cli_panel import CLIPanel
    print("  - CLIPanel: OK")
except Exception as e:
    print(f"  - CLIPanel: FAILED ({e})")
    sys.exit(1)

try:
    from src.components.navbar import NavigationBar
    print("  - NavigationBar: OK")
except Exception as e:
    print(f"  - NavigationBar: FAILED ({e})")
    sys.exit(1)

try:
    from src.components.dialogs import ConfirmationDialog, WarningDialog
    print("  - Dialogs: OK")
except Exception as e:
    print(f"  - Dialogs: FAILED ({e})")
    sys.exit(1)

try:
    from src.services.port_releaser import PortReleaser
    print("  - PortReleaser: OK")
except Exception as e:
    print(f"  - PortReleaser: FAILED ({e})")
    sys.exit(1)

# Test that PortManagerApp class can be imported
try:
    from src.app import PortManagerApp
    print("  - PortManagerApp: OK")
except Exception as e:
    print(f"  - PortManagerApp: FAILED ({e})")
    sys.exit(1)

print("\n" + "="*50)
print("ALL APPLICATION INITIALIZATION TESTS PASSED!")
print("="*50)
print("\nThe application structure is correct and all components")
print("can be imported without errors.")
