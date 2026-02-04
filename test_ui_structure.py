#!/usr/bin/env python3
"""Test script to verify the main application window UI structure."""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing main application UI structure...")
print("=" * 60)

try:
    from src.app import PortManagerApp

    print("Creating PortManagerApp instance...")
    app = PortManagerApp()

    # Test 1: Verify main window title
    print("\n1. Checking window title...")
    title = app.root.title()
    assert title == "Port Manager", f"Expected 'Port Manager', got '{title}'"
    print(f"   OK - Window title: '{title}'")

    # Test 2: Verify navigation bar exists
    print("\n2. Checking navigation bar...")
    assert hasattr(app, 'navbar'), "Navigation bar not found"
    assert app.navbar is not None, "Navigation bar is None"
    assert app.navbar.winfo_exists(), "Navigation bar does not exist in widget tree"
    print("   OK - Navigation bar is present")

    # Test 3: Verify content frame exists (main content area)
    print("\n3. Checking main content frame...")
    assert hasattr(app, 'content_frame'), "Content frame not found"
    assert app.content_frame is not None, "Content frame is None"
    assert app.content_frame.winfo_exists(), "Content frame does not exist"
    print("   OK - Main content frame is present")

    # Test 4: Verify CLI panel exists
    print("\n4. Checking CLI panel...")
    assert hasattr(app, 'cli_panel'), "CLI panel not found"
    assert app.cli_panel is not None, "CLI panel is None"
    assert app.cli_panel.winfo_exists(), "CLI panel does not exist"
    print("   OK - CLI panel is present")

    # Test 5: Verify two-column layout (content_frame and cli_panel in main_container)
    # Note: The layout uses main_container with content_frame in col 0, divider in col 1, cli_panel in col 2
    print("\n5. Checking two-column layout...")
    content_grid_info = app.content_frame.grid_info()
    cli_grid_info = app.cli_panel.grid_info()

    assert content_grid_info['column'] == 0, f"Content frame should be in column 0, got {content_grid_info['column']}"
    assert cli_grid_info['column'] == 2, f"CLI panel should be in column 2 (after divider), got {cli_grid_info['column']}"
    assert content_grid_info['row'] == cli_grid_info['row'] == 0, "Content and CLI panel should be in row 0 of main_container"
    print("   OK - Two-column layout verified (content: col 0, divider: col 1, CLI: col 2)")

    # Test 6: Verify navbar is at top (row 0) and main_container is in row 1
    print("\n6. Checking navbar position...")
    navbar_grid_info = app.navbar.grid_info()
    main_container_grid_info = app.main_container.grid_info()
    assert navbar_grid_info['row'] == 0, f"Navbar should be in row 0, got {navbar_grid_info['row']}"
    assert main_container_grid_info['row'] == 1, f"Main container should be in row 1, got {main_container_grid_info['row']}"
    print("   OK - Navigation bar is at top (row 0), main container in row 1")

    # Test 7: Verify dashboard view is loaded by default
    print("\n7. Checking default view...")
    assert app.current_view == "dashboard", f"Expected 'dashboard', got '{app.current_view}'"
    assert app.dashboard_view is not None, "Dashboard view is None"
    print("   OK - Dashboard view is loaded by default")

    # Schedule window close
    def close_window():
        app.root.quit()
        app.root.destroy()

    app.root.after(1000, close_window)
    app.root.mainloop()

    print("\n" + "=" * 60)
    print("ALL UI STRUCTURE TESTS PASSED!")
    print("=" * 60)
    print("\nThe main application window:")
    print("  OK - Displays with correct title 'Port Manager'")
    print("  OK - Has navigation bar at top")
    print("  OK - Has two-column layout (main content + CLI panel)")
    print("  OK - CLI panel is in right column")
    print("  OK - Dashboard view loads by default")

except AssertionError as e:
    print(f"\nUI STRUCTURE TEST FAILED: {e}")
    sys.exit(1)
except Exception as e:
    print(f"\nUI STRUCTURE TEST FAILED: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
