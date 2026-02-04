#!/usr/bin/env python
"""
Visual test for Feature #60: Resizable CLI command pane with drag handle.

This test creates screenshots showing:
1. Default state with divider visible
2. CLI panel expanded (wider)
3. CLI panel collapsed (narrower)
"""

import sys
import time
import os
from PIL import ImageGrab

import customtkinter as ctk
from src.app import PortManagerApp


def take_screenshot(window, filename):
    """Take a screenshot of the window."""
    window.update()
    time.sleep(0.3)  # Allow rendering

    # Get window position and size
    x = window.winfo_rootx()
    y = window.winfo_rooty()
    width = window.winfo_width()
    height = window.winfo_height()

    # Capture screenshot
    screenshot = ImageGrab.grab(bbox=(x, y, x + width, y + height))

    # Save to screenshots directory
    screenshots_dir = os.path.join(os.path.dirname(__file__), "screenshots")
    os.makedirs(screenshots_dir, exist_ok=True)
    filepath = os.path.join(screenshots_dir, filename)
    screenshot.save(filepath)
    print(f"Screenshot saved: {filepath}")
    return filepath


def main():
    """Run visual test."""
    print("=" * 60)
    print("Feature #60: Visual Verification Test")
    print("=" * 60)

    # Create app
    app = PortManagerApp()
    app.root.update()
    time.sleep(0.5)

    # Screenshot 1: Default state
    print("\n1. Taking screenshot of default state (300px CLI panel)...")
    take_screenshot(app.root, "feature_60_default.png")

    # Navigate to Port List to show more content
    app.show_port_list()
    app.root.update()
    time.sleep(0.5)

    # Screenshot 2: Port List with default divider
    print("\n2. Taking screenshot of Port List view with default divider...")
    take_screenshot(app.root, "feature_60_portlist_default.png")

    # Expand CLI panel to maximum
    print("\n3. Expanding CLI panel to maximum (600px)...")
    app._on_cli_panel_resize(600)
    app.root.update()
    time.sleep(0.3)

    # Screenshot 3: Expanded state
    take_screenshot(app.root, "feature_60_expanded.png")

    # Collapse CLI panel to minimum
    print("\n4. Collapsing CLI panel to minimum (200px)...")
    app._on_cli_panel_resize(200)
    app.root.update()
    time.sleep(0.3)

    # Screenshot 4: Collapsed state
    take_screenshot(app.root, "feature_60_collapsed.png")

    # Return to default and switch theme
    print("\n5. Testing in light mode...")
    app._on_cli_panel_resize(350)
    app.toggle_theme()  # Switch to light mode
    app.root.update()
    time.sleep(0.3)

    # Screenshot 5: Light mode
    take_screenshot(app.root, "feature_60_light_mode.png")

    print("\n" + "=" * 60)
    print("Visual verification complete!")
    print("Check screenshots folder for:")
    print("  - feature_60_default.png")
    print("  - feature_60_portlist_default.png")
    print("  - feature_60_expanded.png")
    print("  - feature_60_collapsed.png")
    print("  - feature_60_light_mode.png")
    print("=" * 60)

    # Keep window open briefly
    time.sleep(1)
    app.root.destroy()

    return 0


if __name__ == "__main__":
    sys.exit(main())
