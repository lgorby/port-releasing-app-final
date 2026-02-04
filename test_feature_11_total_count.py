#!/usr/bin/env python
"""
Test Feature #11: Dashboard displays total port count

Steps:
1. Launch application
2. Navigate to dashboard
3. Verify total ports card displays a number
4. Refresh and verify count updates if ports changed
"""

import sys
import time
import customtkinter as ctk

# Add src to path
sys.path.insert(0, '.')

from src.app import PortManagerApp


def test_dashboard_total_count():
    """Test that dashboard displays total port count."""
    result = {"success": True, "errors": [], "total_count": None}

    try:
        # Create app
        app = PortManagerApp()
        app.root.update()
        time.sleep(0.5)  # Allow initial scan

        # Step 1 & 2: Verify we're on dashboard
        if app.current_view != "dashboard":
            result["errors"].append(f"Should be on dashboard, got: {app.current_view}")
            result["success"] = False

        # Step 3: Verify total ports card displays a number
        if app.dashboard_view is None:
            result["errors"].append("dashboard_view is None")
            result["success"] = False
        else:
            # Check total_card exists
            if not hasattr(app.dashboard_view, 'total_card'):
                result["errors"].append("total_card not found in dashboard")
                result["success"] = False
            else:
                total_card = app.dashboard_view.total_card
                if 'value_label' not in total_card:
                    result["errors"].append("value_label not found in total_card")
                    result["success"] = False
                else:
                    # Get the displayed value
                    value_text = total_card['value_label'].cget('text')
                    try:
                        total_count = int(value_text)
                        result["total_count"] = total_count
                        if total_count < 0:
                            result["errors"].append(f"Total count is negative: {total_count}")
                            result["success"] = False
                        else:
                            sys.stdout.write(f"Total port count displayed: {total_count}\n")
                    except ValueError:
                        result["errors"].append(f"Total count is not a valid number: {value_text}")
                        result["success"] = False

        # Step 4: Refresh and verify count can be updated
        if app.dashboard_view and result["success"]:
            # Store initial count
            initial_count = result["total_count"]

            # Trigger refresh
            app.refresh_data()
            app.root.update()
            time.sleep(0.5)

            # Get new count
            new_value_text = app.dashboard_view.total_card['value_label'].cget('text')
            try:
                new_count = int(new_value_text)
                sys.stdout.write(f"After refresh, port count: {new_count}\n")

                # The count might be the same or different - both are valid
                # We just need to verify it's still a valid number
                if new_count < 0:
                    result["errors"].append(f"After refresh, count is negative: {new_count}")
                    result["success"] = False
            except ValueError:
                result["errors"].append(f"After refresh, count is not valid: {new_value_text}")
                result["success"] = False

        # Verify the card has proper styling
        if app.dashboard_view and hasattr(app.dashboard_view, 'total_card'):
            card = app.dashboard_view.total_card
            if 'frame' in card:
                # Check frame is visible
                frame_info = card['frame'].grid_info()
                if not frame_info:
                    result["errors"].append("total_card frame is not gridded/visible")
                    result["success"] = False
                else:
                    sys.stdout.write("Total port card is properly gridded and visible\n")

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
    sys.stdout.write("Feature #11: Dashboard displays total port count\n")
    sys.stdout.write("="*60 + "\n\n")

    result = test_dashboard_total_count()

    sys.stdout.write("\n" + "-"*60 + "\n")
    if result["success"]:
        sys.stdout.write("RESULT: PASS\n")
        sys.stdout.write("\nVerified:\n")
        sys.stdout.write("  [OK] Application launches on dashboard\n")
        sys.stdout.write(f"  [OK] Total ports card displays a valid number ({result['total_count']})\n")
        sys.stdout.write("  [OK] Refresh updates the count (remains valid number)\n")
        sys.stdout.write("  [OK] Total port card is properly visible\n")
        sys.exit(0)
    else:
        sys.stdout.write("RESULT: FAIL\n")
        sys.stdout.write("\nErrors:\n")
        for error in result["errors"]:
            sys.stdout.write(f"  - {error}\n")
        sys.exit(1)
