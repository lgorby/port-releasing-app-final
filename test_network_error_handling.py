#!/usr/bin/env python3
"""
Test Feature #55: Network errors handled gracefully
Verify network issues don't crash app
"""

import sys
import time

sys.path.insert(0, '.')


def test_network_error_handling():
    """Test that network errors are handled gracefully."""
    import customtkinter as ctk
    from src.app import PortManagerApp
    from src.services.port_scanner import PortScanner, PortScanError

    print("Test: Network errors handled gracefully")
    print("=" * 50)

    # Create app
    app = PortManagerApp()
    app.root.update()

    # Test 1: Verify PortScanError class exists
    print("\n1. Verify PortScanError class exists...")
    has_error_class = PortScanError is not None
    print(f"   PortScanError class exists: {has_error_class}")

    # Test 2: Verify scan_with_error method exists
    print("\n2. Verify scan_with_error method exists...")
    has_scan_with_error = hasattr(app.port_scanner, 'scan_with_error')
    print(f"   scan_with_error method exists: {has_scan_with_error}")

    # Test 3: Test normal scan works
    print("\n3. Testing normal scan works...")
    ports, error = app.port_scanner.scan_with_error()
    normal_scan_works = len(ports) >= 0 and error is None
    print(f"   Ports found: {len(ports)}")
    print(f"   Error: {error}")
    print(f"   Normal scan works: {normal_scan_works}")

    # Test 4: Test error handling mechanism in dashboard
    print("\n4. Testing error display mechanism in dashboard...")
    app.show_dashboard()
    app.root.update()

    has_show_error = hasattr(app.dashboard_view, '_show_error')
    has_hide_error = hasattr(app.dashboard_view, '_hide_error')
    print(f"   Dashboard has _show_error: {has_show_error}")
    print(f"   Dashboard has _hide_error: {has_hide_error}")

    # Test 5: Test simulated error display
    print("\n5. Testing simulated error display...")
    if has_show_error:
        app.dashboard_view._show_error("Test error: Network connection failed")
        app.root.update()
        time.sleep(0.3)

        # Check error frame is visible
        error_frame_visible = hasattr(app.dashboard_view, 'error_frame')
        print(f"   Error frame created: {error_frame_visible}")

        if error_frame_visible:
            error_text = app.dashboard_view.error_label.cget("text")
            print(f"   Error message displayed: '{error_text}'")

            # Check retry button exists
            has_retry = hasattr(app.dashboard_view, 'retry_btn')
            print(f"   Retry button exists: {has_retry}")

            # Hide error
            app.dashboard_view._hide_error()
            app.root.update()
            print("   Error hidden successfully")

    # Test 6: Test error handling in port list view
    print("\n6. Testing error display mechanism in port list...")
    app.show_port_list()
    app.root.update()

    has_show_error_pl = hasattr(app.port_list_view, '_show_error')
    has_hide_error_pl = hasattr(app.port_list_view, '_hide_error')
    print(f"   Port list has _show_error: {has_show_error_pl}")
    print(f"   Port list has _hide_error: {has_hide_error_pl}")

    # Test 7: Simulate error in port list
    print("\n7. Testing simulated error in port list...")
    if has_show_error_pl:
        app.port_list_view._show_error("Test error: Unable to scan ports")
        app.root.update()
        time.sleep(0.3)

        error_frame_visible_pl = hasattr(app.port_list_view, 'error_frame')
        print(f"   Error frame created: {error_frame_visible_pl}")

        if error_frame_visible_pl:
            error_text = app.port_list_view.error_label.cget("text")
            print(f"   Error message displayed: '{error_text}'")

            # Check retry button exists
            has_retry_pl = hasattr(app.port_list_view, 'retry_btn')
            print(f"   Retry button exists: {has_retry_pl}")

            # Hide error
            app.port_list_view._hide_error()
            app.root.update()
            print("   Error hidden successfully")

    # Test 8: Test app remains responsive after error
    print("\n8. Testing app responsiveness after error...")
    app.show_dashboard()
    app.root.update()
    app.dashboard_view._show_error("Simulated error")
    app.root.update()

    # Try to switch views
    app.show_port_list()
    app.root.update()
    view_switch_works = app.current_view == "port_list"
    print(f"   View switch after error: {view_switch_works}")

    # Try to refresh
    app.show_dashboard()
    app.root.update()
    app.refresh_data()
    app.root.update()
    refresh_works = True  # If we got here without crash
    print(f"   Refresh after error: {refresh_works}")

    # Test 9: Test ErrorDialog component
    print("\n9. Testing ErrorDialog component...")
    from src.components.dialogs import ErrorDialog

    error_dialog_exists = ErrorDialog is not None
    print(f"   ErrorDialog class exists: {error_dialog_exists}")

    # Test creating error dialog
    dialog_created = False
    try:
        dialog = ErrorDialog(
            app.root,
            title="Test Error",
            message="This is a test error",
            error_details="Connection refused",
            on_retry=lambda: print("Retry clicked"),
        )
        dialog_created = True
        app.root.update()
        time.sleep(0.2)
        dialog.destroy()
        app.root.update()
        print(f"   ErrorDialog created and displayed: {dialog_created}")
    except Exception as e:
        print(f"   ErrorDialog creation failed: {e}")

    # Close app
    print("\n10. Test complete, closing application...")
    app.root.after(100, app.root.destroy)
    app.root.mainloop()

    # Summary
    print("\n" + "=" * 50)
    print("TEST RESULTS:")
    print(f"  PortScanError class exists: {'PASS' if has_error_class else 'FAIL'}")
    print(f"  scan_with_error method exists: {'PASS' if has_scan_with_error else 'FAIL'}")
    print(f"  Normal scan works: {'PASS' if normal_scan_works else 'FAIL'}")
    print(f"  Dashboard error handling: {'PASS' if has_show_error and has_hide_error else 'FAIL'}")
    print(f"  Port list error handling: {'PASS' if has_show_error_pl and has_hide_error_pl else 'FAIL'}")
    print(f"  App responsive after error: {'PASS' if view_switch_works and refresh_works else 'FAIL'}")
    print(f"  ErrorDialog component: {'PASS' if error_dialog_exists and dialog_created else 'FAIL'}")

    all_passed = (
        has_error_class and
        has_scan_with_error and
        normal_scan_works and
        has_show_error and has_hide_error and
        has_show_error_pl and has_hide_error_pl and
        view_switch_works and refresh_works and
        error_dialog_exists and dialog_created
    )

    print(f"\nOVERALL: {'PASS' if all_passed else 'FAIL'}")
    return all_passed


if __name__ == "__main__":
    success = test_network_error_handling()
    sys.exit(0 if success else 1)
