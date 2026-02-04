#!/usr/bin/env python3
"""
Test Feature #7: Loading states display during operations
Verify loading indicators appear during long operations
"""

import sys
import time

sys.path.insert(0, '.')


def test_loading_states():
    """Test that loading states display during operations."""
    import customtkinter as ctk
    from src.app import PortManagerApp

    print("Test: Loading states display during operations")
    print("=" * 50)

    # Create app
    app = PortManagerApp()
    app.root.update()

    # Test 1: Dashboard has loading indicator
    print("\n1. Verify Dashboard has loading indicator...")
    app.show_dashboard()
    app.root.update()

    has_loading_label = hasattr(app.dashboard_view, 'loading_label')
    has_show_loading = hasattr(app.dashboard_view, '_show_loading')
    has_hide_loading = hasattr(app.dashboard_view, '_hide_loading')
    print(f"   loading_label exists: {has_loading_label}")
    print(f"   _show_loading method exists: {has_show_loading}")
    print(f"   _hide_loading method exists: {has_hide_loading}")

    # Test 2: Port List has loading indicator
    print("\n2. Verify Port List has loading indicator...")
    app.show_port_list()
    app.root.update()

    has_loading_label_pl = hasattr(app.port_list_view, 'loading_label')
    has_show_loading_pl = hasattr(app.port_list_view, '_show_loading')
    has_hide_loading_pl = hasattr(app.port_list_view, '_hide_loading')
    print(f"   loading_label exists: {has_loading_label_pl}")
    print(f"   _show_loading method exists: {has_show_loading_pl}")
    print(f"   _hide_loading method exists: {has_hide_loading_pl}")

    # Test 3: Navbar has loading state
    print("\n3. Verify Navbar has loading state method...")
    has_set_loading = hasattr(app.navbar, 'set_loading')
    print(f"   set_loading method exists: {has_set_loading}")

    # Test 4: Test Dashboard loading indicator visibility
    print("\n4. Test Dashboard loading indicator visibility...")
    app.show_dashboard()
    app.root.update()

    # Show loading
    app.dashboard_view._show_loading()
    app.root.update()

    # Check if loading label is visible (grid_info returns empty dict if not visible)
    loading_visible = bool(app.dashboard_view.loading_label.grid_info())
    loading_text = app.dashboard_view.loading_label.cget("text")
    print(f"   Loading indicator visible: {loading_visible}")
    print(f"   Loading text: '{loading_text}'")

    # Hide loading
    app.dashboard_view._hide_loading()
    app.root.update()

    loading_hidden = not bool(app.dashboard_view.loading_label.grid_info())
    print(f"   Loading indicator hidden after operation: {loading_hidden}")

    # Test 5: Test Port List loading indicator visibility
    print("\n5. Test Port List loading indicator visibility...")
    app.show_port_list()
    app.root.update()

    # Show loading
    app.port_list_view._show_loading()
    app.root.update()

    loading_visible_pl = bool(app.port_list_view.loading_label.grid_info())
    loading_text_pl = app.port_list_view.loading_label.cget("text")
    print(f"   Loading indicator visible: {loading_visible_pl}")
    print(f"   Loading text: '{loading_text_pl}'")

    # Hide loading
    app.port_list_view._hide_loading()
    app.root.update()

    loading_hidden_pl = not bool(app.port_list_view.loading_label.grid_info())
    print(f"   Loading indicator hidden after operation: {loading_hidden_pl}")

    # Test 6: Test Navbar loading state
    print("\n6. Test Navbar refresh button loading state...")

    # Check initial state
    initial_text = app.navbar.refresh_btn.cget("text")
    initial_state = app.navbar.refresh_btn.cget("state")
    print(f"   Initial button text: '{initial_text}'")
    print(f"   Initial button state: {initial_state}")

    # Set loading state
    app.navbar.set_loading(True)
    app.root.update()

    loading_text_navbar = app.navbar.refresh_btn.cget("text")
    loading_state = app.navbar.refresh_btn.cget("state")
    print(f"   Loading button text: '{loading_text_navbar}'")
    print(f"   Loading button state: {loading_state}")

    navbar_shows_loading = "Scanning" in loading_text_navbar or loading_state == "disabled"
    print(f"   Navbar shows loading state: {navbar_shows_loading}")

    # Reset loading state
    app.navbar.set_loading(False)
    app.root.update()

    reset_text = app.navbar.refresh_btn.cget("text")
    reset_state = app.navbar.refresh_btn.cget("state")
    print(f"   Reset button text: '{reset_text}'")
    print(f"   Reset button state: {reset_state}")

    navbar_resets = reset_text == "Refresh" and reset_state == "normal"
    print(f"   Navbar resets after operation: {navbar_resets}")

    # Test 7: Full refresh cycle test
    print("\n7. Test full refresh cycle (loading -> complete)...")
    app.show_dashboard()
    app.root.update()

    # Before refresh
    pre_refresh_loading = bool(app.dashboard_view.loading_label.grid_info())
    print(f"   Loading visible before refresh: {pre_refresh_loading}")

    # During refresh (we can't easily test this as it's synchronous, but the code path exists)
    app.refresh_data()
    app.root.update()

    # After refresh
    post_refresh_loading = bool(app.dashboard_view.loading_label.grid_info())
    navbar_post_refresh = app.navbar.refresh_btn.cget("state")
    print(f"   Loading visible after refresh: {post_refresh_loading}")
    print(f"   Navbar state after refresh: {navbar_post_refresh}")

    refresh_cycle_works = not post_refresh_loading and navbar_post_refresh == "normal"
    print(f"   Refresh cycle completes properly: {refresh_cycle_works}")

    # Close app
    print("\n8. Test complete, closing application...")
    app.root.after(100, app.root.destroy)
    app.root.mainloop()

    # Summary
    print("\n" + "=" * 50)
    print("TEST RESULTS:")
    print(f"  Dashboard loading indicator: {'PASS' if has_loading_label and has_show_loading and has_hide_loading else 'FAIL'}")
    print(f"  Port List loading indicator: {'PASS' if has_loading_label_pl and has_show_loading_pl and has_hide_loading_pl else 'FAIL'}")
    print(f"  Navbar loading state: {'PASS' if has_set_loading else 'FAIL'}")
    print(f"  Dashboard loading shows/hides: {'PASS' if loading_visible and loading_hidden else 'FAIL'}")
    print(f"  Port List loading shows/hides: {'PASS' if loading_visible_pl and loading_hidden_pl else 'FAIL'}")
    print(f"  Navbar loading shows/resets: {'PASS' if navbar_shows_loading and navbar_resets else 'FAIL'}")
    print(f"  Full refresh cycle: {'PASS' if refresh_cycle_works else 'FAIL'}")

    all_passed = (
        has_loading_label and has_show_loading and has_hide_loading and
        has_loading_label_pl and has_show_loading_pl and has_hide_loading_pl and
        has_set_loading and
        loading_visible and loading_hidden and
        loading_visible_pl and loading_hidden_pl and
        navbar_shows_loading and navbar_resets and
        refresh_cycle_works
    )

    print(f"\nOVERALL: {'PASS' if all_passed else 'FAIL'}")
    return all_passed


if __name__ == "__main__":
    success = test_loading_states()
    sys.exit(0 if success else 1)
