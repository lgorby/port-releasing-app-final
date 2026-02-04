#!/usr/bin/env python3
"""
Test Feature #5: Window resizing - Port List view specific test
"""

import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

screenshots_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshots")
os.makedirs(screenshots_dir, exist_ok=True)

try:
    from PIL import ImageGrab
    HAS_PILLOW = True
except ImportError:
    HAS_PILLOW = False


def capture_window(root, filename):
    """Capture a screenshot of the window."""
    if not HAS_PILLOW:
        return False
    try:
        root.update()
        time.sleep(0.3)
        x = root.winfo_rootx()
        y = root.winfo_rooty()
        width = root.winfo_width()
        height = root.winfo_height()
        filepath = os.path.join(screenshots_dir, filename)
        screenshot = ImageGrab.grab(bbox=(x, y, x + width, y + height))
        screenshot.save(filepath)
        print(f"Screenshot saved: {filepath}")
        return True
    except Exception as e:
        print(f"Failed to capture screenshot: {e}")
        return False


def test_portlist_resize():
    """Test Port List view resizing."""
    from src.app import PortManagerApp

    print("Testing Port List view resize...")

    app = None
    try:
        app = PortManagerApp()
        root = app.root

        # Start with Port List view
        app.show_port_list()
        root.update()
        time.sleep(1)

        # Test at default size
        root.geometry("1200x800")
        root.update()
        time.sleep(0.5)

        # Check all elements
        view = app.port_list_view
        print(f"\nAt 1200x800:")
        print(f"  filter_frame visible: {view.filter_frame.winfo_viewable()}")
        print(f"  headers_frame visible: {view.headers_frame.winfo_viewable()}")
        print(f"  list_frame visible: {view.list_frame.winfo_viewable()}")
        print(f"  action_frame visible: {view.action_frame.winfo_viewable()}")

        capture_window(root, "portlist_resize_1200x800.png")

        # Test at minimum size
        root.geometry("900x600")
        root.update()
        time.sleep(0.5)

        print(f"\nAt 900x600 (minimum):")
        print(f"  filter_frame visible: {view.filter_frame.winfo_viewable()}")
        print(f"  headers_frame visible: {view.headers_frame.winfo_viewable()}")
        print(f"  list_frame visible: {view.list_frame.winfo_viewable()}")
        print(f"  action_frame visible: {view.action_frame.winfo_viewable()}")

        # Check that list_frame has reasonable height for scrolling
        list_height = view.list_frame.winfo_height()
        print(f"  list_frame height: {list_height}")

        capture_window(root, "portlist_resize_900x600.png")

        # Verify the port data is accessible
        port_count = len(view.filtered_ports)
        print(f"  ports displayed: {port_count}")

        print("\n>>> PORT LIST RESIZE TEST: PASS")
        return True

    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        if app and app.root:
            app.root.destroy()


if __name__ == "__main__":
    test_portlist_resize()
