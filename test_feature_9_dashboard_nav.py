#!/usr/bin/env python
"""
Test Feature #9: Dashboard button navigates to dashboard view

Steps:
1. Launch application
2. Navigate to Port List view first
3. Click Dashboard button
4. Verify dashboard view is displayed
5. Verify summary cards are visible
"""

import sys
import time
import customtkinter as ctk

# Add src to path
sys.path.insert(0, '.')

from src.app import PortManagerApp


def test_dashboard_navigation():
    """Test that Dashboard button navigates to dashboard view."""
    result = {"success": True, "errors": []}

    try:
        # Create app
        app = PortManagerApp()

        # Step 1: Verify app starts on Dashboard view
        if app.current_view != "dashboard":
            result["errors"].append(f"App should start on dashboard, got: {app.current_view}")
            result["success"] = False

        # Step 2: Navigate to Port List view first
        app.show_port_list()
        app.root.update()
        time.sleep(0.3)

        if app.current_view != "port_list":
            result["errors"].append(f"Should be on port_list, got: {app.current_view}")
            result["success"] = False

        # Step 3: Click Dashboard button (via show_dashboard method which the button calls)
        app.show_dashboard()
        app.root.update()
        time.sleep(0.3)

        # Step 4: Verify dashboard view is displayed
        if app.current_view != "dashboard":
            result["errors"].append(f"Should be back on dashboard, got: {app.current_view}")
            result["success"] = False

        # Verify dashboard_view is visible (gridded)
        if app.dashboard_view is None:
            result["errors"].append("dashboard_view is None")
            result["success"] = False
        else:
            info = app.dashboard_view.grid_info()
            if not info:
                result["errors"].append("dashboard_view is not gridded (not visible)")
                result["success"] = False

        # Step 5: Verify summary cards are visible
        if app.dashboard_view:
            # Check that cards_frame exists and is visible
            if not hasattr(app.dashboard_view, 'cards_frame'):
                result["errors"].append("cards_frame not found in dashboard")
                result["success"] = False
            else:
                cards_info = app.dashboard_view.cards_frame.grid_info()
                if not cards_info:
                    result["errors"].append("cards_frame is not gridded")
                    result["success"] = False

            # Check individual cards exist
            required_cards = ['total_card', 'safe_card', 'caution_card', 'critical_card']
            for card_name in required_cards:
                if not hasattr(app.dashboard_view, card_name):
                    result["errors"].append(f"{card_name} not found")
                    result["success"] = False
                else:
                    card = getattr(app.dashboard_view, card_name)
                    if not card or 'frame' not in card:
                        result["errors"].append(f"{card_name} frame not found")
                        result["success"] = False

        # Test navbar button click method
        if hasattr(app.navbar, 'dashboard_btn'):
            # Simulate button click via the internal method
            app.show_port_list()  # Go to port list first
            app.root.update()
            app.navbar._on_dashboard_click()  # Simulate click
            app.root.update()
            time.sleep(0.2)

            if app.current_view != "dashboard":
                result["errors"].append("Navbar button click didn't navigate to dashboard")
                result["success"] = False

        # Close the app
        app.root.after(500, app.root.destroy)
        app.root.mainloop()

    except Exception as e:
        result["errors"].append(f"Exception: {str(e)}")
        result["success"] = False

    return result


if __name__ == "__main__":
    result = test_dashboard_navigation()

    if result["success"]:
        sys.stdout.write("PASS: Feature #9 - Dashboard button navigates to dashboard view\n")
        sys.stdout.write("  - App starts on dashboard view\n")
        sys.stdout.write("  - Navigation to Port List works\n")
        sys.stdout.write("  - Dashboard button navigates back to dashboard\n")
        sys.stdout.write("  - Summary cards (total, safe, caution, critical) are visible\n")
        sys.stdout.write("  - Navbar button click triggers navigation\n")
        sys.exit(0)
    else:
        sys.stdout.write("FAIL: Feature #9 - Dashboard button navigates to dashboard view\n")
        for error in result["errors"]:
            sys.stdout.write(f"  ERROR: {error}\n")
        sys.exit(1)
