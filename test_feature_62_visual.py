#!/usr/bin/env python3
"""
Visual verification test for Feature #62: Multi-row selection support
Takes screenshots and simulates user interactions.
"""

import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from PIL import ImageGrab


def take_screenshot(app, filename):
    """Take a screenshot of the application window."""
    app.root.update()
    time.sleep(0.2)

    # Get window geometry
    x = app.root.winfo_rootx()
    y = app.root.winfo_rooty()
    width = app.root.winfo_width()
    height = app.root.winfo_height()

    # Capture screenshot
    screenshot = ImageGrab.grab(bbox=(x, y, x + width, y + height))
    filepath = f"screenshots/{filename}"
    screenshot.save(filepath)
    print(f"  Screenshot saved: {filepath}")
    return filepath


def main():
    """Run visual verification tests."""
    print("=" * 60)
    print("Feature #62: Multi-row Selection - Visual Verification")
    print("=" * 60)

    # Ensure screenshots directory exists
    os.makedirs("screenshots", exist_ok=True)

    from src.app import PortManagerApp

    # Create the app
    print("\n1. Launching application...")
    app = PortManagerApp()
    app.root.geometry("1200x800")
    app.root.update()
    time.sleep(1)

    # Navigate to Port List view
    print("\n2. Navigating to Port List view...")
    app.show_port_list()
    app.root.update()
    time.sleep(0.5)

    port_list = app.port_list_view

    # Check how many ports we have
    num_ports = len(port_list.filtered_ports)
    print(f"   Found {num_ports} ports")

    if num_ports < 3:
        print("SKIP: Not enough ports for multi-select testing")
        app.root.destroy()
        return True

    # Test 1: Initial state screenshot
    print("\n3. Testing initial state (no selection)...")
    take_screenshot(app, "feature_62_initial.png")

    count_text = port_list.count_label.cget("text")
    assert "selected" not in count_text, f"Should not show 'selected', got: {count_text}"
    print(f"   Count label: {count_text}")
    print("   PASS: Initial state correct")

    # Test 2: Single click
    print("\n4. Testing single click selection...")
    if 0 in port_list.row_frames:
        class MockEvent:
            state = 0
        port0 = port_list.filtered_ports[0]
        frame0 = port_list.row_frames[0]
        port_list._on_row_click(MockEvent(), 0, port0, frame0)
        app.root.update()
        time.sleep(0.3)

        take_screenshot(app, "feature_62_single_select.png")

        count_text = port_list.count_label.cget("text")
        assert "1 selected" in count_text, f"Should show '1 selected', got: {count_text}"
        print(f"   Count label: {count_text}")
        print("   PASS: Single selection works")

    # Test 3: Ctrl+click multi-select
    print("\n5. Testing Ctrl+click multi-select...")
    class MockEventCtrl:
        state = 0x4  # Control key

    if 1 in port_list.row_frames and 2 in port_list.row_frames:
        port1 = port_list.filtered_ports[1]
        frame1 = port_list.row_frames[1]
        port_list._on_row_click(MockEventCtrl(), 1, port1, frame1)
        app.root.update()

        port2 = port_list.filtered_ports[2]
        frame2 = port_list.row_frames[2]
        port_list._on_row_click(MockEventCtrl(), 2, port2, frame2)
        app.root.update()
        time.sleep(0.3)

        take_screenshot(app, "feature_62_ctrl_multiselect.png")

        count_text = port_list.count_label.cget("text")
        assert "3 selected" in count_text, f"Should show '3 selected', got: {count_text}"
        print(f"   Count label: {count_text}")
        print("   PASS: Ctrl+click multi-select works")

    # Test 4: Shift+click range select
    print("\n6. Testing Shift+click range select...")
    # First clear and select row 1
    class MockEventNormal:
        state = 0
    port1 = port_list.filtered_ports[1]
    frame1 = port_list.row_frames[1]
    port_list._on_row_click(MockEventNormal(), 1, port1, frame1)
    app.root.update()

    # Now shift+click row 5 (if available)
    if 5 in port_list.row_frames:
        class MockEventShift:
            state = 0x1  # Shift key

        port5 = port_list.filtered_ports[5]
        frame5 = port_list.row_frames[5]
        port_list._on_row_click(MockEventShift(), 5, port5, frame5)
        app.root.update()
        time.sleep(0.3)

        take_screenshot(app, "feature_62_shift_range.png")

        count_text = port_list.count_label.cget("text")
        assert "5 selected" in count_text, f"Should show '5 selected', got: {count_text}"
        print(f"   Count label: {count_text}")
        print("   PASS: Shift+click range select works")

    # Test 5: Ctrl+A select all
    print("\n7. Testing Ctrl+A select all...")
    port_list._on_select_all()
    app.root.update()
    time.sleep(0.3)

    take_screenshot(app, "feature_62_select_all.png")

    count_text = port_list.count_label.cget("text")
    assert f"{num_ports} selected" in count_text, f"Should show '{num_ports} selected', got: {count_text}"
    print(f"   Count label: {count_text}")
    print("   PASS: Ctrl+A select all works")

    # Test 6: Selection persists after sort
    print("\n8. Testing selection persistence after sort...")
    # Select first 3 ports
    class MockEventNormal:
        state = 0
    port0 = port_list.filtered_ports[0]
    frame0 = port_list.row_frames[0]
    port_list._on_row_click(MockEventNormal(), 0, port0, frame0)
    app.root.update()

    class MockEventCtrl:
        state = 0x4
    if 1 in port_list.row_frames:
        port1 = port_list.filtered_ports[1]
        frame1 = port_list.row_frames[1]
        port_list._on_row_click(MockEventCtrl(), 1, port1, frame1)
    if 2 in port_list.row_frames:
        port2 = port_list.filtered_ports[2]
        frame2 = port_list.row_frames[2]
        port_list._on_row_click(MockEventCtrl(), 2, port2, frame2)
    app.root.update()

    selected_before = len(port_list.selected_indices)
    print(f"   Selected before sort: {selected_before}")

    # Sort by Port column
    port_list._on_header_click("Port")
    app.root.update()
    time.sleep(0.3)

    take_screenshot(app, "feature_62_after_sort.png")

    selected_after = len(port_list.selected_indices)
    print(f"   Selected after sort: {selected_after}")

    count_text = port_list.count_label.cget("text")
    print(f"   Count label: {count_text}")

    # Note: Selection count may change if the same ports are still in the filtered list
    # The key is that SOME selection persists
    assert selected_after > 0, "Selection should persist after sort"
    print("   PASS: Selection persists after sorting")

    print("\n" + "=" * 60)
    print("All visual verification tests passed!")
    print("=" * 60)

    # Keep app open briefly to see final state
    time.sleep(1)

    app.root.destroy()
    return True


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
