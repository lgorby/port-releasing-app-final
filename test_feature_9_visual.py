#!/usr/bin/env python
"""
Visual Test for Feature #9: Dashboard button navigates to dashboard view

Takes screenshots at each step to verify:
1. App starts on Dashboard view
2. Navigate to Port List view
3. Click Dashboard button to return
4. Verify summary cards are visible
"""

import sys
import time
import os
import customtkinter as ctk

# Add src to path
sys.path.insert(0, '.')

from src.app import PortManagerApp


def take_screenshot(widget, filename):
    """Take a screenshot of a widget using Pillow."""
    try:
        from PIL import ImageGrab
        import tkinter as tk

        # Update the widget to ensure it's rendered
        widget.update_idletasks()
        widget.update()
        time.sleep(0.2)

        # Get widget position and size
        x = widget.winfo_rootx()
        y = widget.winfo_rooty()
        width = widget.winfo_width()
        height = widget.winfo_height()

        # Capture screenshot
        screenshot = ImageGrab.grab(bbox=(x, y, x + width, y + height))
        screenshot.save(filename)
        return True
    except Exception as e:
        sys.stderr.write(f"Screenshot error: {e}\n")
        return False


def test_dashboard_navigation_visual():
    """Visual test for Dashboard navigation."""
    result = {"success": True, "errors": [], "screenshots": []}

    # Ensure screenshots directory exists
    os.makedirs("screenshots", exist_ok=True)

    try:
        # Create app
        app = PortManagerApp()
        app.root.update()
        time.sleep(1)  # Allow app to fully render

        # Step 1: Verify app starts on Dashboard - take screenshot
        if app.current_view == "dashboard":
            screenshot_path = "screenshots/feature9_1_initial_dashboard.png"
            if take_screenshot(app.root, screenshot_path):
                result["screenshots"].append(screenshot_path)
                sys.stdout.write(f"Screenshot 1: Initial dashboard view -> {screenshot_path}\n")
        else:
            result["errors"].append(f"App should start on dashboard, got: {app.current_view}")
            result["success"] = False

        # Step 2: Navigate to Port List view
        app.navbar._on_port_list_click()  # Simulate button click
        app.root.update()
        time.sleep(0.5)

        if app.current_view == "port_list":
            screenshot_path = "screenshots/feature9_2_port_list_view.png"
            if take_screenshot(app.root, screenshot_path):
                result["screenshots"].append(screenshot_path)
                sys.stdout.write(f"Screenshot 2: Port List view -> {screenshot_path}\n")
        else:
            result["errors"].append(f"Should be on port_list, got: {app.current_view}")
            result["success"] = False

        # Step 3: Click Dashboard button to return
        app.navbar._on_dashboard_click()  # Simulate Dashboard button click
        app.root.update()
        time.sleep(0.5)

        if app.current_view == "dashboard":
            screenshot_path = "screenshots/feature9_3_back_to_dashboard.png"
            if take_screenshot(app.root, screenshot_path):
                result["screenshots"].append(screenshot_path)
                sys.stdout.write(f"Screenshot 3: Back to dashboard -> {screenshot_path}\n")
        else:
            result["errors"].append(f"Should be back on dashboard, got: {app.current_view}")
            result["success"] = False

        # Step 4: Verify summary cards are visible
        if app.dashboard_view:
            cards_visible = True
            for card_name in ['total_card', 'safe_card', 'caution_card', 'critical_card']:
                if hasattr(app.dashboard_view, card_name):
                    card = getattr(app.dashboard_view, card_name)
                    if card and 'frame' in card:
                        frame_info = card['frame'].grid_info()
                        if not frame_info:
                            cards_visible = False
                            result["errors"].append(f"{card_name} is not visible")
                else:
                    cards_visible = False
                    result["errors"].append(f"{card_name} not found")

            if not cards_visible:
                result["success"] = False
            else:
                sys.stdout.write("All summary cards verified visible: Total, Safe, Caution, Critical\n")

        # Additional verification: Check Dashboard button state
        if hasattr(app.navbar, 'active_view'):
            if app.navbar.active_view != "dashboard":
                result["errors"].append(f"Navbar active_view should be 'dashboard', got: {app.navbar.active_view}")
                result["success"] = False
            else:
                sys.stdout.write("Navbar active state correctly shows 'dashboard'\n")

        # Close the app after a brief moment
        app.root.after(1000, app.root.destroy)
        app.root.mainloop()

    except Exception as e:
        result["errors"].append(f"Exception: {str(e)}")
        result["success"] = False
        import traceback
        traceback.print_exc()

    return result


if __name__ == "__main__":
    sys.stdout.write("\n" + "="*60 + "\n")
    sys.stdout.write("Feature #9: Dashboard button navigates to dashboard view\n")
    sys.stdout.write("="*60 + "\n\n")

    result = test_dashboard_navigation_visual()

    sys.stdout.write("\n" + "-"*60 + "\n")
    if result["success"]:
        sys.stdout.write("RESULT: PASS\n")
        sys.stdout.write("\nVerified:\n")
        sys.stdout.write("  [OK] App starts on Dashboard view\n")
        sys.stdout.write("  [OK] Port List button navigates to Port List view\n")
        sys.stdout.write("  [OK] Dashboard button navigates back to Dashboard view\n")
        sys.stdout.write("  [OK] Summary cards (Total, Safe, Caution, Critical) visible\n")
        sys.stdout.write("  [OK] Navbar active state updated correctly\n")
        sys.stdout.write(f"\nScreenshots saved: {len(result['screenshots'])}\n")
        for s in result["screenshots"]:
            sys.stdout.write(f"  - {s}\n")
        sys.exit(0)
    else:
        sys.stdout.write("RESULT: FAIL\n")
        sys.stdout.write("\nErrors:\n")
        for error in result["errors"]:
            sys.stdout.write(f"  - {error}\n")
        sys.exit(1)
