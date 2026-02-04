#!/usr/bin/env python
"""
Test Feature #15: Dashboard shows loading state while scanning

Verify loading indicator during port scan:
1. Launch application
2. Navigate to dashboard
3. Trigger refresh
4. Verify loading indicator is visible
5. Verify loading indicator disappears when complete
"""

import sys
import time

sys.path.insert(0, '.')

def test_feature_15():
    """Test that dashboard shows loading state during scanning."""
    import customtkinter as ctk
    from src.app import PortManagerApp

    print("Test: Feature #15 - Dashboard shows loading state while scanning")
    print("=" * 70)

    # Create application
    app = PortManagerApp()

    # Give time for initial port scanning to complete
    for _ in range(30):
        app.root.update()
        time.sleep(0.1)

    # Step 1 & 2: Verify we're on the dashboard
    assert app.current_view == "dashboard", f"Expected dashboard view, got {app.current_view}"
    print("[PASS] Step 1-2: Application launched and on Dashboard view")

    # Get the dashboard view
    dashboard = app.dashboard_view
    assert dashboard is not None, "Dashboard view not created"

    # Verify loading indicator exists
    assert hasattr(dashboard, 'loading_label'), "Dashboard missing loading_label"
    print("[PASS] Dashboard has loading indicator element")

    # Verify loading label text
    loading_text = dashboard.loading_label.cget('text')
    assert loading_text == "Scanning ports...", f"Expected 'Scanning ports...', got '{loading_text}'"
    print(f"[PASS] Loading indicator text is correct: '{loading_text}'")

    # Step 3 & 4: Trigger refresh and verify loading indicator appears
    loading_shown = False
    loading_hidden = False

    # Override the _show_loading and _hide_loading methods to track calls
    original_show_loading = dashboard._show_loading
    original_hide_loading = dashboard._hide_loading

    def tracking_show_loading():
        nonlocal loading_shown
        loading_shown = True
        print("[INFO] Loading indicator shown")
        original_show_loading()

    def tracking_hide_loading():
        nonlocal loading_hidden
        loading_hidden = True
        print("[INFO] Loading indicator hidden")
        original_hide_loading()

    dashboard._show_loading = tracking_show_loading
    dashboard._hide_loading = tracking_hide_loading

    # Check loading indicator is currently hidden (after initial load)
    is_hidden = not dashboard.loading_label.winfo_ismapped()
    print(f"[INFO] Loading indicator currently hidden: {is_hidden}")

    # Step 3: Trigger refresh
    print("\n[INFO] Triggering refresh...")
    app.navbar.refresh_btn.invoke()

    # Step 4: Verify loading indicator appears
    # Give time for loading state changes
    for _ in range(30):
        app.root.update()
        time.sleep(0.1)

    assert loading_shown, "Loading indicator was not shown during refresh"
    print("[PASS] Step 3-4: Loading indicator was shown during refresh")

    # Step 5: Verify loading indicator disappears
    assert loading_hidden, "Loading indicator was not hidden after refresh"
    print("[PASS] Step 5: Loading indicator disappeared when scan complete")

    # Verify loading indicator is not visible now
    is_still_hidden = not dashboard.loading_label.winfo_ismapped()
    assert is_still_hidden, "Loading indicator should be hidden after refresh"
    print("[PASS] Loading indicator is hidden after scan complete")

    # Also verify the navbar loading state
    print("\n[INFO] Testing navbar loading indicator...")

    # Check navbar has loading functionality
    navbar = app.navbar
    assert hasattr(navbar, 'set_loading'), "Navbar missing set_loading method"
    assert hasattr(navbar, 'refresh_btn'), "Navbar missing refresh_btn"

    # Test navbar loading state tracking
    navbar_loading_shown = False
    original_navbar_set_loading = navbar.set_loading

    def tracking_navbar_set_loading(is_loading):
        nonlocal navbar_loading_shown
        if is_loading:
            navbar_loading_shown = True
            print(f"[INFO] Navbar loading state: {is_loading}")
        original_navbar_set_loading(is_loading)

    navbar.set_loading = tracking_navbar_set_loading

    # Trigger another refresh
    app.navbar.refresh_btn.invoke()
    for _ in range(30):
        app.root.update()
        time.sleep(0.1)

    assert navbar_loading_shown, "Navbar loading state was not triggered"
    print("[PASS] Navbar loading state was triggered during refresh")

    print("\n" + "=" * 70)
    print("SUCCESS: Dashboard loading state test passed!")
    print("=" * 70)

    # Cleanup
    app.root.destroy()

    return True


if __name__ == "__main__":
    try:
        success = test_feature_15()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\nFAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
