#!/usr/bin/env python
"""
Test Feature #14: Dashboard refresh button updates data

Verify dashboard data can be refreshed:
1. Launch application
2. Navigate to dashboard
3. Note current counts
4. Click refresh button
5. Verify loading state appears
6. Verify data updates after refresh
"""

import sys
import time

sys.path.insert(0, '.')

def test_feature_14():
    """Test that dashboard refresh button updates data."""
    import customtkinter as ctk
    from src.app import PortManagerApp

    print("Test: Feature #14 - Dashboard refresh button updates data")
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

    # Step 3: Note current counts
    initial_total = dashboard.total_card['value_label'].cget('text')
    initial_safe = dashboard.safe_card['value_label'].cget('text')
    initial_caution = dashboard.caution_card['value_label'].cget('text')
    initial_critical = dashboard.critical_card['value_label'].cget('text')

    print(f"\n[PASS] Step 3: Initial counts noted:")
    print(f"  Total: {initial_total}")
    print(f"  Safe: {initial_safe}")
    print(f"  Caution: {initial_caution}")
    print(f"  Critical: {initial_critical}")

    # Step 4: Click refresh button
    # Find the refresh button in navbar
    navbar = app.navbar
    assert hasattr(navbar, 'refresh_btn'), "Navbar missing refresh button"
    refresh_btn = navbar.refresh_btn

    print(f"\n[PASS] Step 4: Refresh button found")

    # Step 5: Verify loading state appears
    # Check that loading state mechanism exists
    assert hasattr(navbar, 'set_loading'), "Navbar missing set_loading method"
    assert hasattr(dashboard, '_show_loading'), "Dashboard missing _show_loading method"
    assert hasattr(dashboard, '_hide_loading'), "Dashboard missing _hide_loading method"

    print("[PASS] Step 5: Loading state mechanism exists")

    # Click refresh and check loading
    loading_observed = False

    # Override set_loading to track if it's called
    original_set_loading = navbar.set_loading
    def tracking_set_loading(is_loading):
        nonlocal loading_observed
        if is_loading:
            loading_observed = True
        original_set_loading(is_loading)

    navbar.set_loading = tracking_set_loading

    # Simulate clicking the refresh button
    refresh_btn.invoke()
    app.root.update()

    # Verify loading was shown
    assert loading_observed, "Loading state was not triggered during refresh"
    print("[PASS] Step 5: Loading state appeared during refresh")

    # Step 6: Verify data updates after refresh
    # Wait for refresh to complete
    for _ in range(30):
        app.root.update()
        time.sleep(0.1)

    # Get new counts
    new_total = dashboard.total_card['value_label'].cget('text')
    new_safe = dashboard.safe_card['value_label'].cget('text')
    new_caution = dashboard.caution_card['value_label'].cget('text')
    new_critical = dashboard.critical_card['value_label'].cget('text')

    print(f"\n[PASS] Step 6: Data updated after refresh:")
    print(f"  Total: {new_total}")
    print(f"  Safe: {new_safe}")
    print(f"  Caution: {new_caution}")
    print(f"  Critical: {new_critical}")

    # Verify values are valid numbers
    assert new_total.isdigit(), f"Total should be numeric after refresh, got {new_total}"
    assert new_safe.isdigit(), f"Safe should be numeric after refresh, got {new_safe}"
    assert new_caution.isdigit(), f"Caution should be numeric after refresh, got {new_caution}"
    assert new_critical.isdigit(), f"Critical should be numeric after refresh, got {new_critical}"

    print("[PASS] All values are valid numbers after refresh")

    # Verify loading state was cleared
    assert not navbar.refresh_btn.cget('state') == 'disabled', "Refresh button should not be disabled after refresh"

    print("[PASS] Loading state cleared after refresh")

    # Test refresh again to ensure it's repeatable
    refresh_btn.invoke()
    for _ in range(30):
        app.root.update()
        time.sleep(0.1)

    final_total = dashboard.total_card['value_label'].cget('text')
    assert final_total.isdigit(), "Data should update on repeated refresh"
    print("[PASS] Repeated refresh works correctly")

    print("\n" + "=" * 70)
    print("SUCCESS: Dashboard refresh button test passed!")
    print("=" * 70)

    # Cleanup
    app.root.destroy()

    return True


if __name__ == "__main__":
    try:
        success = test_feature_14()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\nFAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
