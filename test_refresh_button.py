#!/usr/bin/env python3
"""
Test Feature #6: Manual refresh button works
Verify the refresh button triggers a port rescan
"""

import sys
import time
import threading

# Add src to path
sys.path.insert(0, '.')

def test_refresh_button():
    """Test that the refresh button triggers a port rescan."""
    import customtkinter as ctk
    from src.app import PortManagerApp

    print("Test: Manual refresh button works")
    print("=" * 50)

    # Track refresh calls
    refresh_calls = {"dashboard": 0, "port_list": 0}
    original_scan = None
    scan_count = [0]

    # Create app
    app = PortManagerApp()

    # Store original scan method
    original_scan = app.port_scanner.scan

    def tracked_scan():
        """Track scan calls."""
        scan_count[0] += 1
        print(f"  Scan triggered (total: {scan_count[0]})")
        return original_scan()

    # Replace scan with tracked version
    app.port_scanner.scan = tracked_scan

    # Get initial scan count (dashboard refreshes on init)
    initial_scans = scan_count[0]
    print(f"1. Initial scans after app start: {initial_scans}")

    # Test 1: Dashboard refresh button
    print("\n2. Testing Dashboard refresh button...")
    app.show_dashboard()  # Ensure on dashboard
    app.root.update()

    pre_refresh_scans = scan_count[0]

    # Simulate clicking refresh button
    print("  Clicking refresh button...")
    app.refresh_data()
    app.root.update()

    post_refresh_scans = scan_count[0]
    dashboard_refresh_worked = post_refresh_scans > pre_refresh_scans
    print(f"  Scans before: {pre_refresh_scans}, after: {post_refresh_scans}")
    print(f"  Dashboard refresh triggered scan: {dashboard_refresh_worked}")

    # Test 2: Port List refresh button
    print("\n3. Testing Port List refresh button...")
    app.show_port_list()
    app.root.update()

    pre_refresh_scans = scan_count[0]

    # Simulate clicking refresh button
    print("  Clicking refresh button...")
    app.refresh_data()
    app.root.update()

    post_refresh_scans = scan_count[0]
    port_list_refresh_worked = post_refresh_scans > pre_refresh_scans
    print(f"  Scans before: {pre_refresh_scans}, after: {post_refresh_scans}")
    print(f"  Port List refresh triggered scan: {port_list_refresh_worked}")

    # Test 3: Verify navbar refresh button binding
    print("\n4. Testing navbar refresh button directly...")
    pre_navbar_scans = scan_count[0]

    # Call navbar's refresh handler
    app.navbar._on_refresh()
    app.root.update()

    post_navbar_scans = scan_count[0]
    navbar_refresh_worked = post_navbar_scans > pre_navbar_scans
    print(f"  Scans before: {pre_navbar_scans}, after: {post_navbar_scans}")
    print(f"  Navbar refresh triggered scan: {navbar_refresh_worked}")

    # Test 4: Verify loading state appears (check if loading label exists)
    print("\n5. Verifying loading state mechanism exists...")
    if app.dashboard_view:
        has_loading = hasattr(app.dashboard_view, 'loading_label')
        has_show_loading = hasattr(app.dashboard_view, '_show_loading')
        has_hide_loading = hasattr(app.dashboard_view, '_hide_loading')
        loading_mechanism = has_loading and has_show_loading and has_hide_loading
        print(f"  Dashboard loading label exists: {has_loading}")
        print(f"  _show_loading method exists: {has_show_loading}")
        print(f"  _hide_loading method exists: {has_hide_loading}")
    else:
        loading_mechanism = False
        print("  Dashboard view not created")

    # Close app
    print("\n6. Closing application...")
    app.root.after(100, app.root.destroy)
    app.root.mainloop()

    # Summary
    print("\n" + "=" * 50)
    print("TEST RESULTS:")
    print(f"  Dashboard refresh works: {'PASS' if dashboard_refresh_worked else 'FAIL'}")
    print(f"  Port List refresh works: {'PASS' if port_list_refresh_worked else 'FAIL'}")
    print(f"  Navbar refresh binding works: {'PASS' if navbar_refresh_worked else 'FAIL'}")
    print(f"  Loading state mechanism: {'PASS' if loading_mechanism else 'FAIL'}")

    all_passed = (
        dashboard_refresh_worked and
        port_list_refresh_worked and
        navbar_refresh_worked and
        loading_mechanism
    )

    print(f"\nOVERALL: {'PASS' if all_passed else 'FAIL'}")
    return all_passed


if __name__ == "__main__":
    success = test_refresh_button()
    sys.exit(0 if success else 1)
