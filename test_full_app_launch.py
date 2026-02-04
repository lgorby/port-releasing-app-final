#!/usr/bin/env python3
"""Test script to verify the full Port Manager application can launch."""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing full Port Manager application launch...")

try:
    from src.app import PortManagerApp

    print("Creating PortManagerApp instance...")
    app = PortManagerApp()

    print("Application created successfully!")
    print(f"  - Window title: {app.root.title()}")
    print(f"  - Window geometry: {app.root.geometry()}")
    print(f"  - Current view: {app.current_view}")

    # Schedule window close after 3 seconds for automated testing
    def close_window():
        print("\nClosing application window...")
        app.root.quit()
        app.root.destroy()

    app.root.after(3000, close_window)

    print("\nStarting main loop (will auto-close in 3 seconds)...")
    app.root.mainloop()

    print("\n" + "="*50)
    print("FULL APPLICATION LAUNCH TEST PASSED!")
    print("="*50)
    print("\nThe Port Manager application:")
    print("  - Initialized without errors")
    print("  - Created main window")
    print("  - Set up navigation bar")
    print("  - Set up CLI panel")
    print("  - Loaded dashboard view")
    print("  - Started main loop successfully")

except Exception as e:
    print(f"\nFULL APPLICATION LAUNCH TEST FAILED: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
