#!/usr/bin/env python3
"""
Test Feature #5: Window resizing - Visual verification with screenshots

Takes screenshots at various window sizes to visually verify content reflows correctly.
"""

import sys
import os
import time
import threading

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Ensure screenshots directory exists
screenshots_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshots")
os.makedirs(screenshots_dir, exist_ok=True)

try:
    from PIL import ImageGrab
    HAS_PILLOW = True
except ImportError:
    HAS_PILLOW = False
    print("Warning: Pillow not installed, screenshots will be skipped")


def capture_window(root, filename):
    """Capture a screenshot of the window."""
    if not HAS_PILLOW:
        print(f"  Skipping screenshot {filename} - Pillow not installed")
        return False

    try:
        # Force update and give time for render
        root.update()
        time.sleep(0.2)

        # Get window position and size
        x = root.winfo_rootx()
        y = root.winfo_rooty()
        width = root.winfo_width()
        height = root.winfo_height()

        # Capture the screenshot
        filepath = os.path.join(screenshots_dir, filename)
        screenshot = ImageGrab.grab(bbox=(x, y, x + width, y + height))
        screenshot.save(filepath)
        print(f"  Screenshot saved: {filepath}")
        return True
    except Exception as e:
        print(f"  Failed to capture screenshot: {e}")
        return False


def test_visual_resize():
    """Visual test of window resizing with screenshots."""
    from src.app import PortManagerApp

    print("=" * 60)
    print("Feature #5: Window Resizing - Visual Verification")
    print("=" * 60)

    app = None
    try:
        app = PortManagerApp()
        root = app.root
        root.update()
        time.sleep(1)

        # Test 1: Initial size (1200x800)
        print("\n1. Initial window (1200x800)...")
        capture_window(root, "resize_1_initial_1200x800.png")

        # Test 2: Minimum size (900x600)
        print("\n2. Minimum size (900x600)...")
        root.geometry("900x600")
        root.update()
        time.sleep(0.5)
        capture_window(root, "resize_2_min_size_900x600.png")

        # Test 3: Wide window (1600x600)
        print("\n3. Wide window (1600x600)...")
        root.geometry("1600x600")
        root.update()
        time.sleep(0.5)
        capture_window(root, "resize_3_wide_1600x600.png")

        # Test 4: Tall window (900x800)
        print("\n4. Tall window (900x800)...")
        root.geometry("900x800")
        root.update()
        time.sleep(0.5)
        capture_window(root, "resize_4_tall_900x800.png")

        # Test 5: Large window (1400x900)
        print("\n5. Large window (1400x900)...")
        root.geometry("1400x900")
        root.update()
        time.sleep(0.5)
        capture_window(root, "resize_5_large_1400x900.png")

        # Test 6: Switch to Port List view
        print("\n6. Port List view at large size...")
        app.show_port_list()
        root.update()
        time.sleep(0.5)
        capture_window(root, "resize_6_portlist_large.png")

        # Test 7: Port List at minimum size
        print("\n7. Port List at minimum size (900x600)...")
        root.geometry("900x600")
        root.update()
        time.sleep(0.5)
        capture_window(root, "resize_7_portlist_min.png")

        # Test 8: Back to Dashboard at normal size
        print("\n8. Dashboard restored (1200x800)...")
        app.show_dashboard()
        root.geometry("1200x800")
        root.update()
        time.sleep(0.5)
        capture_window(root, "resize_8_dashboard_restored.png")

        print("\n>>> VISUAL TEST COMPLETE")
        print(f"Screenshots saved to: {screenshots_dir}")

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
    test_visual_resize()
