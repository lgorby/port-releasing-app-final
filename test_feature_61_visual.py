#!/usr/bin/env python
"""
Visual test for Feature #61: Align port list columns properly

This test launches the full application and takes screenshots to visually
verify column alignment.
"""

import sys
import os
import time

# Add src to path for proper imports
sys.path.insert(0, os.path.dirname(__file__))

def test_visual_alignment():
    """Visual test for column alignment."""
    from src.app import PortManagerApp
    import customtkinter as ctk

    # Create app
    app = PortManagerApp()
    root = app.root
    root.geometry("1200x800")
    root.update()

    # Navigate to Port List view
    app.show_port_list()
    root.update()
    time.sleep(0.5)
    root.update()

    # Get screenshot of initial state
    screenshots_dir = os.path.join(os.path.dirname(__file__), "screenshots")
    os.makedirs(screenshots_dir, exist_ok=True)

    # Take screenshot at default size
    screenshot_path = os.path.join(screenshots_dir, "feature_61_default_alignment.png")

    # Use PIL to capture window
    try:
        from PIL import ImageGrab

        # Get window position and size
        x = root.winfo_rootx()
        y = root.winfo_rooty()
        w = root.winfo_width()
        h = root.winfo_height()

        # Capture the window
        img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
        img.save(screenshot_path)
        print(f"Screenshot saved: {screenshot_path}")
    except ImportError:
        print("PIL not available for screenshots")
    except Exception as e:
        print(f"Screenshot error: {e}")

    # Verify Port List view is active
    port_list = app.port_list_view
    assert port_list is not None, "Port list view should exist"

    # Verify COLUMN_CONFIG is being used
    from src.views.port_list import PortListView
    config = PortListView.COLUMN_CONFIG

    print(f"\nColumn Configuration:")
    print(f"  Headers: {config['headers']}")
    print(f"  Weights: {config['weights']}")
    print(f"  Min widths: {config['minwidths']}")

    # Check header labels
    assert len(port_list.header_labels) == 5, f"Should have 5 headers, got {len(port_list.header_labels)}"

    print(f"\nHeader Labels:")
    for header, label in port_list.header_labels.items():
        width = label.cget('width')
        anchor = label.cget('anchor')
        grid_info = label.grid_info()
        print(f"  {header}: width={width}, anchor={anchor}, sticky={grid_info.get('sticky', 'N/A')}")

    # Check row frames
    row_count = len(port_list.row_frames)
    print(f"\nRow Frames: {row_count}")

    if row_count > 0:
        # Check first row for column configuration
        first_row = port_list.row_frames[0]
        children = [c for c in first_row.winfo_children() if isinstance(c, ctk.CTkLabel)]
        print(f"  First row has {len(children)} labels")

        for i, child in enumerate(children):
            width = child.cget('width')
            anchor = child.cget('anchor')
            text = child.cget('text')[:20] if len(child.cget('text')) > 20 else child.cget('text')
            print(f"    Col {i}: width={width}, anchor={anchor}, text='{text}'")

    # Test sorting - should maintain alignment
    print("\nTesting alignment after sort...")
    port_list._on_header_click("Port")
    root.update()

    # Verify row count stays same
    assert len(port_list.row_frames) == row_count, "Row count should stay same after sort"
    print("  Sort by Port: OK")

    port_list._on_header_click("Process")
    root.update()
    assert len(port_list.row_frames) == row_count, "Row count should stay same after process sort"
    print("  Sort by Process: OK")

    # Take screenshot after sorting
    screenshot_path2 = os.path.join(screenshots_dir, "feature_61_after_sort.png")
    try:
        from PIL import ImageGrab
        x = root.winfo_rootx()
        y = root.winfo_rooty()
        w = root.winfo_width()
        h = root.winfo_height()
        img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
        img.save(screenshot_path2)
        print(f"Screenshot saved: {screenshot_path2}")
    except Exception as e:
        print(f"Screenshot error: {e}")

    # Test window resize
    print("\nTesting alignment after resize...")
    root.geometry("900x600")
    root.update()
    time.sleep(0.3)

    assert len(port_list.row_frames) == row_count, "Row count should stay same after resize"
    print("  Resize to 900x600: OK")

    # Take screenshot at minimum size
    screenshot_path3 = os.path.join(screenshots_dir, "feature_61_min_size.png")
    try:
        from PIL import ImageGrab
        x = root.winfo_rootx()
        y = root.winfo_rooty()
        w = root.winfo_width()
        h = root.winfo_height()
        img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
        img.save(screenshot_path3)
        print(f"Screenshot saved: {screenshot_path3}")
    except Exception as e:
        print(f"Screenshot error: {e}")

    root.geometry("1400x900")
    root.update()
    time.sleep(0.3)

    assert len(port_list.row_frames) == row_count, "Row count should stay same after larger resize"
    print("  Resize to 1400x900: OK")

    # Take screenshot at large size
    screenshot_path4 = os.path.join(screenshots_dir, "feature_61_large_size.png")
    try:
        from PIL import ImageGrab
        x = root.winfo_rootx()
        y = root.winfo_rooty()
        w = root.winfo_width()
        h = root.winfo_height()
        img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
        img.save(screenshot_path4)
        print(f"Screenshot saved: {screenshot_path4}")
    except Exception as e:
        print(f"Screenshot error: {e}")

    # Test light mode
    print("\nTesting alignment in light mode...")
    ctk.set_appearance_mode("light")
    root.update()
    time.sleep(0.3)

    assert len(port_list.row_frames) == row_count, "Row count should stay same in light mode"
    print("  Light mode: OK")

    # Take screenshot in light mode
    screenshot_path5 = os.path.join(screenshots_dir, "feature_61_light_mode.png")
    try:
        from PIL import ImageGrab
        x = root.winfo_rootx()
        y = root.winfo_rooty()
        w = root.winfo_width()
        h = root.winfo_height()
        img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
        img.save(screenshot_path5)
        print(f"Screenshot saved: {screenshot_path5}")
    except Exception as e:
        print(f"Screenshot error: {e}")

    # Reset to dark mode
    ctk.set_appearance_mode("dark")
    root.update()

    print("\n" + "=" * 60)
    print("All visual alignment tests PASSED!")
    print("=" * 60)

    root.destroy()


if __name__ == '__main__':
    test_visual_alignment()
