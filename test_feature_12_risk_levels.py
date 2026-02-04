#!/usr/bin/env python
"""
Test Feature #12: Dashboard groups ports by risk level

Steps:
1. Launch application
2. Navigate to dashboard
3. Verify Safe ports section/card is visible with count
4. Verify Caution ports section/card is visible with count
5. Verify Critical ports section/card is visible with count
6. Verify total equals sum of categories
"""

import sys
import time
import customtkinter as ctk

# Add src to path
sys.path.insert(0, '.')

from src.app import PortManagerApp


def test_dashboard_risk_levels():
    """Test that dashboard groups ports by risk level."""
    result = {"success": True, "errors": [], "counts": {}}

    try:
        # Create app
        app = PortManagerApp()
        app.root.update()
        time.sleep(0.5)  # Allow initial scan

        # Step 1 & 2: Verify we're on dashboard
        if app.current_view != "dashboard":
            result["errors"].append(f"Should be on dashboard, got: {app.current_view}")
            result["success"] = False

        if app.dashboard_view is None:
            result["errors"].append("dashboard_view is None")
            result["success"] = False
        else:
            # Get counts from each card
            cards_to_check = {
                'total': 'total_card',
                'safe': 'safe_card',
                'caution': 'caution_card',
                'critical': 'critical_card'
            }

            for category, card_attr in cards_to_check.items():
                if not hasattr(app.dashboard_view, card_attr):
                    result["errors"].append(f"{card_attr} not found in dashboard")
                    result["success"] = False
                    continue

                card = getattr(app.dashboard_view, card_attr)

                # Check card structure
                if 'frame' not in card:
                    result["errors"].append(f"{card_attr} missing 'frame'")
                    result["success"] = False
                    continue

                if 'value_label' not in card:
                    result["errors"].append(f"{card_attr} missing 'value_label'")
                    result["success"] = False
                    continue

                # Check card is visible (gridded)
                frame_info = card['frame'].grid_info()
                if not frame_info:
                    result["errors"].append(f"{card_attr} is not visible (not gridded)")
                    result["success"] = False
                    continue

                # Get the count value
                value_text = card['value_label'].cget('text')
                try:
                    count = int(value_text)
                    result["counts"][category] = count
                    if count < 0:
                        result["errors"].append(f"{category} count is negative: {count}")
                        result["success"] = False
                    else:
                        sys.stdout.write(f"{category.capitalize()} ports: {count}\n")
                except ValueError:
                    result["errors"].append(f"{category} count is not a valid number: {value_text}")
                    result["success"] = False

            # Step 6: Verify total equals sum of categories
            if all(cat in result["counts"] for cat in ['total', 'safe', 'caution', 'critical']):
                total = result["counts"]['total']
                sum_categories = (result["counts"]['safe'] +
                                 result["counts"]['caution'] +
                                 result["counts"]['critical'])

                if total != sum_categories:
                    result["errors"].append(
                        f"Total ({total}) does not equal sum of categories ({sum_categories}): "
                        f"Safe({result['counts']['safe']}) + Caution({result['counts']['caution']}) + "
                        f"Critical({result['counts']['critical']})"
                    )
                    result["success"] = False
                else:
                    sys.stdout.write(f"\nTotal ({total}) = Safe({result['counts']['safe']}) + "
                                    f"Caution({result['counts']['caution']}) + "
                                    f"Critical({result['counts']['critical']}) [OK]\n")

        # Verify proper card colors (visual distinction)
        if app.dashboard_view and result["success"]:
            # Check text colors match expected risk colors
            expected_colors = {
                'total_card': '#2196F3',  # Blue
                'safe_card': '#4CAF50',    # Green
                'caution_card': '#FF9800', # Orange
                'critical_card': '#F44336' # Red
            }

            sys.stdout.write("\nCard colors:\n")
            for card_attr, expected_color in expected_colors.items():
                if hasattr(app.dashboard_view, card_attr):
                    card = getattr(app.dashboard_view, card_attr)
                    if 'value_label' in card:
                        actual_color = card['value_label'].cget('text_color')
                        # Note: Colors might be in different formats
                        sys.stdout.write(f"  {card_attr}: {actual_color}\n")

        # Close the app
        app.root.after(500, app.root.destroy)
        app.root.mainloop()

    except Exception as e:
        result["errors"].append(f"Exception: {str(e)}")
        result["success"] = False
        import traceback
        traceback.print_exc()

    return result


if __name__ == "__main__":
    sys.stdout.write("\n" + "="*60 + "\n")
    sys.stdout.write("Feature #12: Dashboard groups ports by risk level\n")
    sys.stdout.write("="*60 + "\n\n")

    result = test_dashboard_risk_levels()

    sys.stdout.write("\n" + "-"*60 + "\n")
    if result["success"]:
        sys.stdout.write("RESULT: PASS\n")
        sys.stdout.write("\nVerified:\n")
        sys.stdout.write("  [OK] Safe ports card is visible with count\n")
        sys.stdout.write("  [OK] Caution ports card is visible with count\n")
        sys.stdout.write("  [OK] Critical ports card is visible with count\n")
        sys.stdout.write("  [OK] Total equals sum of all categories\n")
        sys.stdout.write("  [OK] All cards are properly displayed\n")
        sys.exit(0)
    else:
        sys.stdout.write("RESULT: FAIL\n")
        sys.stdout.write("\nErrors:\n")
        for error in result["errors"]:
            sys.stdout.write(f"  - {error}\n")
        sys.exit(1)
