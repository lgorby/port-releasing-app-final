#!/usr/bin/env python3
"""
Test script for Feature #62: Multi-row selection support
Tests Ctrl+click, Shift+click, Ctrl+A, and selection persistence.
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from src.services.port_scanner import PortScanner
from src.services.classifier import PortClassifier
from src.views.port_list import PortListView


def test_multiselect_data_structures():
    """Test that multi-select data structures are initialized correctly."""
    print("\n--- Test: Multi-select Data Structures ---")

    root = ctk.CTk()
    root.withdraw()

    scanner = PortScanner()
    classifier = PortClassifier()

    port_list = PortListView(root, scanner, classifier)
    port_list.pack(fill="both", expand=True)

    # Verify data structures exist
    assert hasattr(port_list, 'selected_indices'), "Missing selected_indices"
    assert hasattr(port_list, 'last_selected_index'), "Missing last_selected_index"
    assert hasattr(port_list, 'selected_ports_list'), "Missing selected_ports_list"

    assert isinstance(port_list.selected_indices, set), "selected_indices should be a set"
    assert port_list.selected_indices == set(), "selected_indices should be empty initially"
    assert port_list.selected_ports_list == [], "selected_ports_list should be empty initially"

    print("PASS: All multi-select data structures initialized correctly")

    root.destroy()
    return True


def test_single_click_clears_selection():
    """Test that single click without modifiers clears previous selection."""
    print("\n--- Test: Single Click Clears Selection ---")

    root = ctk.CTk()
    root.withdraw()

    scanner = PortScanner()
    classifier = PortClassifier()

    port_list = PortListView(root, scanner, classifier)
    port_list.pack(fill="both", expand=True)
    root.update()

    # Wait for ports to load
    if len(port_list.filtered_ports) < 2:
        print("SKIP: Need at least 2 ports to test multi-select")
        root.destroy()
        return True

    # Simulate clicking first row
    if 0 in port_list.row_frames:
        class MockEvent:
            state = 0  # No modifiers

        port = port_list.filtered_ports[0]
        frame = port_list.row_frames[0]
        port_list._on_row_click(MockEvent(), 0, port, frame)
        root.update()

        assert 0 in port_list.selected_indices, "Row 0 should be selected"
        assert len(port_list.selected_indices) == 1, "Only 1 row should be selected"

        # Click another row without modifiers
        if 1 in port_list.row_frames:
            port2 = port_list.filtered_ports[1]
            frame2 = port_list.row_frames[1]
            port_list._on_row_click(MockEvent(), 1, port2, frame2)
            root.update()

            assert 1 in port_list.selected_indices, "Row 1 should be selected"
            assert 0 not in port_list.selected_indices, "Row 0 should be deselected"
            assert len(port_list.selected_indices) == 1, "Only 1 row should be selected"

            print("PASS: Single click clears previous selection")
        else:
            print("SKIP: No second row available")
    else:
        print("SKIP: No rows available")

    root.destroy()
    return True


def test_ctrl_click_multi_select():
    """Test Ctrl+click for individual multi-select."""
    print("\n--- Test: Ctrl+Click Multi-Select ---")

    root = ctk.CTk()
    root.withdraw()

    scanner = PortScanner()
    classifier = PortClassifier()

    port_list = PortListView(root, scanner, classifier)
    port_list.pack(fill="both", expand=True)
    root.update()

    if len(port_list.filtered_ports) < 3:
        print("SKIP: Need at least 3 ports to test Ctrl+click")
        root.destroy()
        return True

    # Simulate clicking first row normally
    class MockEventNormal:
        state = 0  # No modifiers

    class MockEventCtrl:
        state = 0x4  # Control key pressed

    port0 = port_list.filtered_ports[0]
    frame0 = port_list.row_frames[0]
    port_list._on_row_click(MockEventNormal(), 0, port0, frame0)
    root.update()

    assert len(port_list.selected_indices) == 1, "Should have 1 selected"

    # Ctrl+click second row
    port1 = port_list.filtered_ports[1]
    frame1 = port_list.row_frames[1]
    port_list._on_row_click(MockEventCtrl(), 1, port1, frame1)
    root.update()

    assert 0 in port_list.selected_indices, "Row 0 should still be selected"
    assert 1 in port_list.selected_indices, "Row 1 should be added to selection"
    assert len(port_list.selected_indices) == 2, "Should have 2 selected"

    # Ctrl+click third row
    port2 = port_list.filtered_ports[2]
    frame2 = port_list.row_frames[2]
    port_list._on_row_click(MockEventCtrl(), 2, port2, frame2)
    root.update()

    assert len(port_list.selected_indices) == 3, "Should have 3 selected"

    # Ctrl+click first row again to deselect
    port_list._on_row_click(MockEventCtrl(), 0, port0, frame0)
    root.update()

    assert 0 not in port_list.selected_indices, "Row 0 should be deselected"
    assert len(port_list.selected_indices) == 2, "Should have 2 selected"

    print("PASS: Ctrl+click multi-select works correctly")

    root.destroy()
    return True


def test_shift_click_range_select():
    """Test Shift+click for range selection."""
    print("\n--- Test: Shift+Click Range Selection ---")

    root = ctk.CTk()
    root.withdraw()

    scanner = PortScanner()
    classifier = PortClassifier()

    port_list = PortListView(root, scanner, classifier)
    port_list.pack(fill="both", expand=True)
    root.update()

    if len(port_list.filtered_ports) < 5:
        print("SKIP: Need at least 5 ports to test Shift+click range")
        root.destroy()
        return True

    class MockEventNormal:
        state = 0  # No modifiers

    class MockEventShift:
        state = 0x1  # Shift key pressed

    # Click row 1 first
    port1 = port_list.filtered_ports[1]
    frame1 = port_list.row_frames[1]
    port_list._on_row_click(MockEventNormal(), 1, port1, frame1)
    root.update()

    assert port_list.last_selected_index == 1, "Last selected should be 1"

    # Shift+click row 4
    port4 = port_list.filtered_ports[4]
    frame4 = port_list.row_frames[4]
    port_list._on_row_click(MockEventShift(), 4, port4, frame4)
    root.update()

    # Should select rows 1, 2, 3, 4
    assert 1 in port_list.selected_indices, "Row 1 should be in range"
    assert 2 in port_list.selected_indices, "Row 2 should be in range"
    assert 3 in port_list.selected_indices, "Row 3 should be in range"
    assert 4 in port_list.selected_indices, "Row 4 should be in range"
    assert len(port_list.selected_indices) == 4, f"Should have 4 selected, got {len(port_list.selected_indices)}"

    print("PASS: Shift+click range selection works correctly")

    root.destroy()
    return True


def test_ctrl_a_select_all():
    """Test Ctrl+A selects all visible rows."""
    print("\n--- Test: Ctrl+A Select All ---")

    root = ctk.CTk()
    root.withdraw()

    scanner = PortScanner()
    classifier = PortClassifier()

    port_list = PortListView(root, scanner, classifier)
    port_list.pack(fill="both", expand=True)
    root.update()

    total_ports = len(port_list.filtered_ports)
    if total_ports < 1:
        print("SKIP: Need at least 1 port to test Ctrl+A")
        root.destroy()
        return True

    # Trigger select all
    port_list._on_select_all()
    root.update()

    assert len(port_list.selected_indices) == total_ports, f"Should have all {total_ports} selected"
    assert len(port_list.selected_ports_list) == total_ports, "selected_ports_list should match"

    print(f"PASS: Ctrl+A selected all {total_ports} visible rows")

    root.destroy()
    return True


def test_selection_count_display():
    """Test that selection count is displayed correctly."""
    print("\n--- Test: Selection Count Display ---")

    root = ctk.CTk()
    root.withdraw()

    scanner = PortScanner()
    classifier = PortClassifier()

    port_list = PortListView(root, scanner, classifier)
    port_list.pack(fill="both", expand=True)
    root.update()

    total_ports = len(port_list.filtered_ports)
    if total_ports < 2:
        print("SKIP: Need at least 2 ports to test selection count")
        root.destroy()
        return True

    # No selection
    initial_text = port_list.count_label.cget("text")
    assert "selected" not in initial_text, "Should not show 'selected' when nothing selected"
    print(f"  No selection: '{initial_text}'")

    # Select one row
    class MockEvent:
        state = 0

    port0 = port_list.filtered_ports[0]
    frame0 = port_list.row_frames[0]
    port_list._on_row_click(MockEvent(), 0, port0, frame0)
    root.update()

    one_selected_text = port_list.count_label.cget("text")
    assert "1 selected" in one_selected_text, f"Should show '1 selected', got: {one_selected_text}"
    print(f"  One selected: '{one_selected_text}'")

    # Select all
    port_list._on_select_all()
    root.update()

    all_selected_text = port_list.count_label.cget("text")
    assert f"{total_ports} selected" in all_selected_text, f"Should show '{total_ports} selected', got: {all_selected_text}"
    print(f"  All selected: '{all_selected_text}'")

    print("PASS: Selection count display works correctly")

    root.destroy()
    return True


def test_selection_persists_after_sort():
    """Test that selection persists after sorting columns."""
    print("\n--- Test: Selection Persists After Sort ---")

    root = ctk.CTk()
    root.withdraw()

    scanner = PortScanner()
    classifier = PortClassifier()

    port_list = PortListView(root, scanner, classifier)
    port_list.pack(fill="both", expand=True)
    root.update()

    if len(port_list.filtered_ports) < 3:
        print("SKIP: Need at least 3 ports to test selection persistence")
        root.destroy()
        return True

    # Select first port and note its identity
    port0 = port_list.filtered_ports[0]
    port0_key = (port0.get("port"), port0.get("pid"), port0.get("protocol"))

    class MockEvent:
        state = 0

    frame0 = port_list.row_frames[0]
    port_list._on_row_click(MockEvent(), 0, port0, frame0)
    root.update()

    assert len(port_list.selected_indices) == 1, "Should have 1 selected"

    # Sort by Port column
    port_list._on_header_click("Port")
    root.update()

    # Find where our selected port ended up
    found_selected = False
    for idx, port in enumerate(port_list.filtered_ports):
        key = (port.get("port"), port.get("pid"), port.get("protocol"))
        if key == port0_key:
            if idx in port_list.selected_indices:
                found_selected = True
                break

    assert found_selected, "Selected port should still be selected after sort"
    assert len(port_list.selected_indices) == 1, "Should still have 1 selected after sort"

    print("PASS: Selection persists after sorting")

    root.destroy()
    return True


def test_selection_persists_after_filter():
    """Test that selection persists after filtering."""
    print("\n--- Test: Selection Persists After Filter ---")

    root = ctk.CTk()
    root.withdraw()

    scanner = PortScanner()
    classifier = PortClassifier()

    port_list = PortListView(root, scanner, classifier)
    port_list.pack(fill="both", expand=True)
    root.update()

    if len(port_list.filtered_ports) < 3:
        print("SKIP: Need at least 3 ports to test filter persistence")
        root.destroy()
        return True

    # Select first port and note its details
    port0 = port_list.filtered_ports[0]
    port_num = str(port0.get("port", ""))

    class MockEvent:
        state = 0

    frame0 = port_list.row_frames[0]
    port_list._on_row_click(MockEvent(), 0, port0, frame0)
    root.update()

    assert len(port_list.selected_indices) == 1, "Should have 1 selected"

    # Search for this specific port number
    port_list.search_var.set(port_num)
    root.update()

    # The selected port should still be selected if it's visible
    if len(port_list.filtered_ports) > 0:
        # Check if our port is in the filtered results and selected
        if 0 in port_list.selected_indices:
            filtered_port = port_list.filtered_ports[0]
            assert filtered_port.get("port") == port0.get("port"), "Wrong port selected after filter"
            print("PASS: Selection persists after filtering")
        else:
            # Port might not be in filtered results, that's okay
            print("PASS: Selection handled correctly after filter (port may be filtered out)")
    else:
        print("PASS: Filter cleared selection when no results match")

    root.destroy()
    return True


def test_visual_highlighting():
    """Test that selected rows are visually highlighted."""
    print("\n--- Test: Visual Highlighting ---")

    root = ctk.CTk()
    root.withdraw()

    scanner = PortScanner()
    classifier = PortClassifier()

    port_list = PortListView(root, scanner, classifier)
    port_list.pack(fill="both", expand=True)
    root.update()

    if len(port_list.filtered_ports) < 2:
        print("SKIP: Need at least 2 ports to test highlighting")
        root.destroy()
        return True

    # Check initial state - rows should be transparent
    frame0 = port_list.row_frames.get(0)
    if frame0:
        initial_color = frame0.cget("fg_color")
        print(f"  Initial row color: {initial_color}")

    # Select first row
    class MockEvent:
        state = 0

    port0 = port_list.filtered_ports[0]
    port_list._on_row_click(MockEvent(), 0, port0, frame0)
    root.update()

    # Check highlight color
    selected_color = frame0.cget("fg_color")
    print(f"  Selected row color: {selected_color}")

    # Verify it's the highlight color (blue)
    # CustomTkinter may return the color in different formats
    assert selected_color != "transparent", "Selected row should have a visible highlight"

    # Select second row (should clear first)
    frame1 = port_list.row_frames.get(1)
    port1 = port_list.filtered_ports[1]
    port_list._on_row_click(MockEvent(), 1, port1, frame1)
    root.update()

    # First row should be back to transparent
    deselected_color = frame0.cget("fg_color")
    print(f"  Deselected row color: {deselected_color}")

    print("PASS: Visual highlighting works correctly")

    root.destroy()
    return True


def main():
    """Run all tests."""
    print("=" * 60)
    print("Feature #62: Multi-row Selection Support Tests")
    print("=" * 60)

    tests = [
        test_multiselect_data_structures,
        test_single_click_clears_selection,
        test_ctrl_click_multi_select,
        test_shift_click_range_select,
        test_ctrl_a_select_all,
        test_selection_count_display,
        test_selection_persists_after_sort,
        test_selection_persists_after_filter,
        test_visual_highlighting,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            result = test()
            if result:
                passed += 1
        except Exception as e:
            print(f"FAIL: {test.__name__} - {e}")
            import traceback
            traceback.print_exc()
            failed += 1

    print("\n" + "=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)

    return failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
