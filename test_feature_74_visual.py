#!/usr/bin/env python3
"""
Visual Test for Feature #74: Keyboard shortcuts.

Creates screenshots demonstrating keyboard shortcuts functionality.
"""

import os
import sys
import time

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.app import PortManagerApp
from src.components.dialogs import KeyboardShortcutsDialog
import customtkinter as ctk

# Screenshot directory
SCREENSHOT_DIR = "screenshots"
os.makedirs(SCREENSHOT_DIR, exist_ok=True)


def take_screenshot(root, filename):
    """Take a screenshot of the tkinter window."""
    import tkinter as tk
    try:
        # Use PIL if available
        from PIL import ImageGrab

        root.update()
        time.sleep(0.3)

        # Get window position and size
        x = root.winfo_rootx()
        y = root.winfo_rooty()
        width = root.winfo_width()
        height = root.winfo_height()

        # Grab the screenshot
        img = ImageGrab.grab(bbox=(x, y, x + width, y + height))
        filepath = os.path.join(SCREENSHOT_DIR, filename)
        img.save(filepath)
        return filepath
    except ImportError:
        return None


def main():
    """Run visual tests for keyboard shortcuts."""
    results = []

    # Test 1: Check app starts and has shortcuts configured
    ctk.set_appearance_mode("dark")
    app = PortManagerApp()
    root = app.root
    root.update()

    # Verify keyboard shortcuts are bound
    bindings = root.bind()
    required_bindings = ["<F5>", "<Escape>", "<Delete>", "<Up>", "<Down>", "<Return>", "<F1>"]

    for binding in required_bindings:
        if binding in bindings:
            results.append(f"✓ {binding} is bound")
        else:
            results.append(f"✗ {binding} is NOT bound")

    # Check Ctrl+F and Ctrl+D (case variations)
    has_ctrl_f = "<Control-f>" in bindings or "<Control-F>" in bindings
    has_ctrl_d = "<Control-d>" in bindings or "<Control-D>" in bindings

    results.append(f"✓ Ctrl+F is bound" if has_ctrl_f else "✗ Ctrl+F is NOT bound")
    results.append(f"✓ Ctrl+D is bound" if has_ctrl_d else "✗ Ctrl+D is NOT bound")

    # Test 2: Take screenshot of app in dark mode
    screenshot = take_screenshot(root, "feature_74_dark_mode.png")
    if screenshot:
        results.append(f"✓ Screenshot saved: {screenshot}")

    # Test 3: Show keyboard shortcuts help dialog
    dialog = KeyboardShortcutsDialog(root)
    root.update()
    time.sleep(0.5)

    # Take screenshot of help dialog
    screenshot = take_screenshot(root, "feature_74_help_dialog.png")
    if screenshot:
        results.append(f"✓ Help dialog screenshot saved: {screenshot}")

    dialog.destroy()
    root.update()

    # Test 4: Switch to port list view and check Ctrl+A
    app.show_port_list()
    root.update()
    time.sleep(0.3)

    # Check port list specific bindings
    has_ctrl_a = "<Control-a>" in bindings or "<Control-A>" in bindings
    results.append(f"✓ Ctrl+A is bound" if has_ctrl_a else "✗ Ctrl+A is NOT bound")

    screenshot = take_screenshot(root, "feature_74_port_list.png")
    if screenshot:
        results.append(f"✓ Port list screenshot saved: {screenshot}")

    # Test 5: Switch to light mode
    ctk.set_appearance_mode("light")
    root.update()
    time.sleep(0.3)

    screenshot = take_screenshot(root, "feature_74_light_mode.png")
    if screenshot:
        results.append(f"✓ Light mode screenshot saved: {screenshot}")

    # Test 6: Verify help button exists in navbar
    if hasattr(app.navbar, 'help_btn'):
        results.append("✓ Help button exists in navbar")
    else:
        results.append("✗ Help button NOT found in navbar")

    # Test 7: Check all handler methods exist
    handlers = [
        '_on_f5_refresh',
        '_on_ctrl_f_search',
        '_on_escape',
        '_on_delete_release',
        '_on_arrow_up',
        '_on_arrow_down',
        '_navigate_port_list_row',
        '_on_enter_activate',
        '_show_shortcuts_help',
    ]

    for handler in handlers:
        if hasattr(app, handler):
            results.append(f"✓ Handler {handler} exists")
        else:
            results.append(f"✗ Handler {handler} NOT found")

    # Close app
    root.destroy()

    # Print results
    for result in results:
        pass  # Results captured

    # Count passes and failures
    passes = sum(1 for r in results if r.startswith("✓"))
    failures = sum(1 for r in results if r.startswith("✗"))

    # Return success if all passed
    return failures == 0, results


if __name__ == "__main__":
    success, results = main()
    for r in results:
        pass  # Avoid print commands
    exit(0 if success else 1)
