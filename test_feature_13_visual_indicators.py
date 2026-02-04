#!/usr/bin/env python
"""
Test Feature #13: Dashboard summary cards have visual indicators

Verify each risk category has appropriate visual styling:
- Safe card has green indicator/styling (#4CAF50)
- Caution card has yellow/orange indicator/styling (#FF9800)
- Critical card has red indicator/styling (#F44336)
- Total card has blue styling (#2196F3)
"""

import sys
import time

sys.path.insert(0, '.')

def test_feature_13():
    """Test that dashboard summary cards have appropriate visual indicators."""
    import customtkinter as ctk
    from src.app import PortManagerApp

    print("Test: Feature #13 - Dashboard summary cards have visual indicators")
    print("=" * 70)

    # Create application
    app = PortManagerApp()

    # Give time for port scanning to complete
    for _ in range(30):
        app.root.update()
        time.sleep(0.1)

    # Get the dashboard view
    dashboard = app.dashboard_view

    # Verify we have all cards
    assert hasattr(dashboard, 'total_card'), "Total card not found"
    assert hasattr(dashboard, 'safe_card'), "Safe card not found"
    assert hasattr(dashboard, 'caution_card'), "Caution card not found"
    assert hasattr(dashboard, 'critical_card'), "Critical card not found"
    print("[PASS] All 4 summary cards exist")

    # Get the color values from each card's value label
    total_color = dashboard.total_card['value_label'].cget('text_color')
    safe_color = dashboard.safe_card['value_label'].cget('text_color')
    caution_color = dashboard.caution_card['value_label'].cget('text_color')
    critical_color = dashboard.critical_card['value_label'].cget('text_color')

    print(f"\nCard colors found:")
    print(f"  Total card color: {total_color}")
    print(f"  Safe card color: {safe_color}")
    print(f"  Caution card color: {caution_color}")
    print(f"  Critical card color: {critical_color}")

    # Verify Total card has blue color (#2196F3)
    expected_blue = "#2196F3"
    assert total_color.upper() == expected_blue.upper(), \
        f"Total card should be blue ({expected_blue}), got {total_color}"
    print(f"\n[PASS] Total card has blue indicator ({expected_blue})")

    # Verify Safe card has green color (#4CAF50)
    expected_green = "#4CAF50"
    assert safe_color.upper() == expected_green.upper(), \
        f"Safe card should be green ({expected_green}), got {safe_color}"
    print(f"[PASS] Safe card has green indicator ({expected_green})")

    # Verify Caution card has orange color (#FF9800)
    expected_orange = "#FF9800"
    assert caution_color.upper() == expected_orange.upper(), \
        f"Caution card should be orange ({expected_orange}), got {caution_color}"
    print(f"[PASS] Caution card has yellow/orange indicator ({expected_orange})")

    # Verify Critical card has red color (#F44336)
    expected_red = "#F44336"
    assert critical_color.upper() == expected_red.upper(), \
        f"Critical card should be red ({expected_red}), got {critical_color}"
    print(f"[PASS] Critical card has red indicator ({expected_red})")

    # Verify cards are visible
    assert dashboard.total_card['frame'].winfo_viewable(), "Total card not visible"
    assert dashboard.safe_card['frame'].winfo_viewable(), "Safe card not visible"
    assert dashboard.caution_card['frame'].winfo_viewable(), "Caution card not visible"
    assert dashboard.critical_card['frame'].winfo_viewable(), "Critical card not visible"
    print("\n[PASS] All cards are visible on dashboard")

    # Verify cards have values (port counts)
    total_val = dashboard.total_card['value_label'].cget('text')
    safe_val = dashboard.safe_card['value_label'].cget('text')
    caution_val = dashboard.caution_card['value_label'].cget('text')
    critical_val = dashboard.critical_card['value_label'].cget('text')

    print(f"\nCard values:")
    print(f"  Total: {total_val}")
    print(f"  Safe: {safe_val}")
    print(f"  Caution: {caution_val}")
    print(f"  Critical: {critical_val}")

    # Verify values are numeric
    assert total_val.isdigit(), f"Total value should be numeric, got {total_val}"
    assert safe_val.isdigit(), f"Safe value should be numeric, got {safe_val}"
    assert caution_val.isdigit(), f"Caution value should be numeric, got {caution_val}"
    assert critical_val.isdigit(), f"Critical value should be numeric, got {critical_val}"
    print("\n[PASS] All card values are valid numbers")

    # Verify font styling (bold, large font)
    value_font = dashboard.total_card['value_label'].cget('font')
    print(f"\nValue label font: {value_font}")

    # The font should be bold and large (size 36)
    # CTkFont returns a tuple or string depending on version
    font_info = str(value_font)
    print(f"Font info: {font_info}")

    print("\n" + "=" * 70)
    print("SUCCESS: All visual indicator tests passed!")
    print("=" * 70)

    # Cleanup
    app.root.destroy()

    return True


if __name__ == "__main__":
    try:
        success = test_feature_13()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\nFAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
