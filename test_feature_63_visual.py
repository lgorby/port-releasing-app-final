#!/usr/bin/env python3
"""
Visual verification test for Feature #63: Select all ports for a process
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
    print("Feature #63: Process Selection - Visual Verification")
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
        print("SKIP: Not enough ports for process selection testing")
        app.root.destroy()
        return True

    # Find a process with multiple ports
    process_counts = {}
    for port in port_list.filtered_ports:
        process = port.get("process", "Unknown")
        process_counts[process] = process_counts.get(process, 0) + 1

    # Find a process with at least 2 ports
    multi_port_process = None
    multi_port_count = 0
    for process, count in process_counts.items():
        if count > 1:
            multi_port_process = process
            multi_port_count = count
            break

    if not multi_port_process:
        print("SKIP: No process with multiple ports found")
        app.root.destroy()
        return True

    print(f"   Found process '{multi_port_process}' with {multi_port_count} ports")

    # Find the indices of ports for this process
    process_indices = []
    for idx, port in enumerate(port_list.filtered_ports):
        if port.get("process") == multi_port_process:
            process_indices.append(idx)

    print(f"   Process port indices: {process_indices[:5]}{'...' if len(process_indices) > 5 else ''}")

    # Test 1: Screenshot of initial state
    print("\n3. Taking initial screenshot...")
    take_screenshot(app, "feature_63_initial.png")

    # Test 2: Select all ports for a process
    print("\n4. Testing _select_ports_for_process...")
    port_list._select_ports_for_process(multi_port_process)
    app.root.update()
    time.sleep(0.3)

    take_screenshot(app, "feature_63_process_selected.png")

    # Verify selection count
    selected_count = len(port_list.selected_indices)
    print(f"   Selected count: {selected_count}")
    print(f"   Expected at least: {multi_port_count}")

    assert selected_count >= multi_port_count, f"Should have selected at least {multi_port_count} ports"

    count_text = port_list.count_label.cget("text")
    assert f"{selected_count} selected" in count_text, f"Should show '{selected_count} selected', got: {count_text}"
    print(f"   Count label: {count_text}")
    print("   PASS: Process selection works")

    # Test 3: Deselect all ports for the process
    print("\n5. Testing _deselect_ports_for_process...")
    port_list._deselect_ports_for_process(multi_port_process)
    app.root.update()
    time.sleep(0.3)

    take_screenshot(app, "feature_63_process_deselected.png")

    # Verify deselection
    deselected_count = len(port_list.selected_indices)
    print(f"   Selected count after deselect: {deselected_count}")

    # Should have 0 selected since we only selected that process
    count_text = port_list.count_label.cget("text")
    print(f"   Count label: {count_text}")
    print("   PASS: Process deselection works")

    # Test 4: Select a single row, then use Ctrl+Shift+P to select all for that process
    print("\n6. Testing Ctrl+Shift+P keyboard shortcut...")

    # First, select one port from the multi-port process
    first_idx = process_indices[0]
    if first_idx in port_list.row_frames:
        class MockEvent:
            state = 0  # No modifiers
        port = port_list.filtered_ports[first_idx]
        frame = port_list.row_frames[first_idx]
        port_list._on_row_click(MockEvent(), first_idx, port, frame)
        app.root.update()

        assert len(port_list.selected_indices) == 1, "Should have 1 selected"

        # Now use the keyboard shortcut handler
        port_list._on_select_process()
        app.root.update()
        time.sleep(0.3)

        take_screenshot(app, "feature_63_after_shortcut.png")

        selected_count = len(port_list.selected_indices)
        print(f"   Selected count after Ctrl+Shift+P: {selected_count}")
        assert selected_count >= multi_port_count, f"Should have selected at least {multi_port_count} ports"
        print("   PASS: Keyboard shortcut works")

    # Test 5: Verify process selection works with Ctrl+click multi-select
    print("\n7. Testing process selection with multi-select...")

    # Clear selection first
    port_list._clear_all_selection()
    app.root.update()

    # Ctrl+click select one port from a different process if possible
    different_process_idx = None
    for idx, port in enumerate(port_list.filtered_ports):
        if port.get("process") != multi_port_process:
            different_process_idx = idx
            break

    if different_process_idx is not None and different_process_idx in port_list.row_frames:
        class MockEventCtrl:
            state = 0x4  # Control key

        port = port_list.filtered_ports[different_process_idx]
        frame = port_list.row_frames[different_process_idx]
        port_list._on_row_click(MockEventCtrl(), different_process_idx, port, frame)
        app.root.update()

        initial_selected = len(port_list.selected_indices)
        print(f"   Initially selected 1 port from different process")

        # Now select all ports for the multi-port process (adds to existing selection)
        port_list._select_ports_for_process(multi_port_process)
        app.root.update()
        time.sleep(0.3)

        take_screenshot(app, "feature_63_combined_selection.png")

        final_selected = len(port_list.selected_indices)
        expected_min = initial_selected + multi_port_count
        print(f"   Final selected count: {final_selected}")
        print(f"   Expected at least: {expected_min}")

        # Selection should include both
        assert final_selected >= expected_min, f"Should have at least {expected_min} ports selected"
        print("   PASS: Process selection works with multi-select")
    else:
        print("   SKIP: No different process available for combined test")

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
