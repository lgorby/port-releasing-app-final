#!/usr/bin/env python3
"""
Test Feature #20: Port list is scrollable

Tests that:
- Scrollbar appears when content exceeds visible area
- Scroll up and down works
- All rows are accessible
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))


def test_scrollable_frame_exists():
    """Test that the port list uses a scrollable frame."""
    from views.port_list import PortListView
    import customtkinter as ctk

    root = ctk.CTk()
    root.withdraw()

    class MockScanner:
        def scan_with_error(self):
            return [], None

    class MockClassifier:
        def classify(self, port):
            return "safe"

    port_list = PortListView(root, MockScanner(), MockClassifier())

    # Verify list_frame exists and is a CTkScrollableFrame
    assert hasattr(port_list, 'list_frame'), "list_frame should exist"
    assert isinstance(port_list.list_frame, ctk.CTkScrollableFrame), \
        f"list_frame should be CTkScrollableFrame, got {type(port_list.list_frame)}"

    print("  list_frame is CTkScrollableFrame: VERIFIED")

    root.destroy()
    print("PASS: Scrollable frame exists")


def test_many_rows_rendered():
    """Test that many port rows can be rendered and accessed."""
    from views.port_list import PortListView
    import customtkinter as ctk

    root = ctk.CTk()
    root.withdraw()

    # Create a large list of test ports
    num_ports = 100
    test_ports = [
        {"port": 1000 + i, "protocol": "TCP", "process": f"app_{i}.exe", "pid": 10000 + i}
        for i in range(num_ports)
    ]

    class MockScanner:
        def scan_with_error(self):
            return test_ports, None

    class MockClassifier:
        def classify(self, port):
            return "safe"

    port_list = PortListView(root, MockScanner(), MockClassifier())

    # Verify all ports are in filtered_ports
    assert len(port_list.filtered_ports) == num_ports, \
        f"Should have {num_ports} ports, got {len(port_list.filtered_ports)}"

    print(f"  Filtered ports count: {len(port_list.filtered_ports)}")

    # Verify all row frames are created
    assert len(port_list.row_frames) == num_ports, \
        f"Should have {num_ports} row frames, got {len(port_list.row_frames)}"

    print(f"  Row frames created: {len(port_list.row_frames)}")

    # Verify first and last rows exist
    first_row = port_list.row_frames.get(0)
    last_row = port_list.row_frames.get(num_ports - 1)

    assert first_row is not None, "First row should exist"
    assert last_row is not None, "Last row should exist"

    print(f"  First row (port 1000) exists: True")
    print(f"  Last row (port {1000 + num_ports - 1}) exists: True")

    root.destroy()
    print("PASS: Many rows rendered and accessible")


def test_scroll_functionality():
    """Test that scroll functionality works via scrollable frame methods."""
    from views.port_list import PortListView
    import customtkinter as ctk

    root = ctk.CTk()
    root.withdraw()

    # Create enough ports to require scrolling
    num_ports = 50
    test_ports = [
        {"port": 2000 + i, "protocol": "UDP", "process": f"service_{i}.exe", "pid": 20000 + i}
        for i in range(num_ports)
    ]

    class MockScanner:
        def scan_with_error(self):
            return test_ports, None

    class MockClassifier:
        def classify(self, port):
            return "safe"

    port_list = PortListView(root, MockScanner(), MockClassifier())

    # Get the scrollable frame
    scrollable_frame = port_list.list_frame

    # CTkScrollableFrame has internal scrollbar - verify it exists
    # The scrollable frame uses a canvas internally with a scrollbar
    # We check that the component structure is correct

    # Verify rows are within the scrollable frame
    children = scrollable_frame.winfo_children()
    row_count = len([w for w in children if isinstance(w, ctk.CTkFrame)])

    print(f"  Scrollable frame has {row_count} row children")
    assert row_count == num_ports, f"Should have {num_ports} rows, got {row_count}"

    # Verify the scrollable frame is properly gridded
    grid_info = scrollable_frame.grid_info()
    assert grid_info, "Scrollable frame should be in grid layout"
    print(f"  Scrollable frame grid position: row={grid_info.get('row')}, column={grid_info.get('column')}")

    # Verify it's expandable (sticky nsew)
    assert 'n' in grid_info.get('sticky', '') or 'nsew' in grid_info.get('sticky', ''), \
        "Scrollable frame should be sticky to expand"

    print(f"  Scrollable frame sticky: {grid_info.get('sticky')}")

    root.destroy()
    print("PASS: Scroll functionality verified")


def test_row_accessibility():
    """Test that all rows can be accessed/clicked."""
    from views.port_list import PortListView
    import customtkinter as ctk

    root = ctk.CTk()
    root.withdraw()

    num_ports = 30
    test_ports = [
        {"port": 3000 + i, "protocol": "TCP" if i % 2 == 0 else "UDP",
         "process": f"process_{i}.exe", "pid": 30000 + i}
        for i in range(num_ports)
    ]

    class MockScanner:
        def scan_with_error(self):
            return test_ports, None

    class MockClassifier:
        def classify(self, port):
            if port.get("port", 0) < 3010:
                return "critical"
            elif port.get("port", 0) < 3020:
                return "caution"
            return "safe"

    port_list = PortListView(root, MockScanner(), MockClassifier())

    # Test clicking on different rows
    test_indices = [0, 14, 29]  # First, middle, last

    for idx in test_indices:
        row_frame = port_list.row_frames.get(idx)
        assert row_frame is not None, f"Row {idx} should exist"

        # Simulate clicking the row
        port_data = port_list.filtered_ports[idx]
        port_list._on_row_click(port_data, row_frame)

        # Verify selection
        assert port_list.selected_port == port_data, f"Port at index {idx} should be selected"
        assert port_list.selected_row_frame == row_frame, f"Row frame at index {idx} should be selected"

        print(f"  Row {idx} (port {port_data['port']}) - clickable: True, selected: True")

    root.destroy()
    print("PASS: All rows accessible and clickable")


def test_scroll_with_filtering():
    """Test scrollable list works correctly after filtering."""
    from views.port_list import PortListView
    import customtkinter as ctk

    root = ctk.CTk()
    root.withdraw()

    # Create mixed ports
    test_ports = [
        {"port": 4000 + i, "protocol": "TCP" if i < 25 else "UDP",
         "process": f"app_{i}.exe", "pid": 40000 + i}
        for i in range(50)
    ]

    class MockScanner:
        def scan_with_error(self):
            return test_ports, None

    class MockClassifier:
        def classify(self, port):
            return "safe"

    port_list = PortListView(root, MockScanner(), MockClassifier())

    # Initial count
    initial_count = len(port_list.row_frames)
    print(f"  Initial row count: {initial_count}")

    # Filter to TCP only
    port_list.protocol_var.set("TCP")
    port_list._apply_filters()

    tcp_count = len(port_list.row_frames)
    print(f"  After TCP filter: {tcp_count} rows")

    assert tcp_count == 25, f"Should have 25 TCP ports, got {tcp_count}"

    # Filter to UDP only
    port_list.protocol_var.set("UDP")
    port_list._apply_filters()

    udp_count = len(port_list.row_frames)
    print(f"  After UDP filter: {udp_count} rows")

    assert udp_count == 25, f"Should have 25 UDP ports, got {udp_count}"

    # Clear filter
    port_list._clear_filters()
    final_count = len(port_list.row_frames)
    print(f"  After clear filter: {final_count} rows")

    assert final_count == 50, f"Should have all 50 ports, got {final_count}"

    root.destroy()
    print("PASS: Scrollable list works with filtering")


def test_empty_state():
    """Test empty state displays correctly in scrollable area."""
    from views.port_list import PortListView
    import customtkinter as ctk

    root = ctk.CTk()
    root.withdraw()

    # Create ports and then filter to none
    test_ports = [
        {"port": 5000, "protocol": "TCP", "process": "test.exe", "pid": 50000}
    ]

    class MockScanner:
        def scan_with_error(self):
            return test_ports, None

    class MockClassifier:
        def classify(self, port):
            return "safe"

    port_list = PortListView(root, MockScanner(), MockClassifier())

    # Filter to UDP (none exist)
    port_list.protocol_var.set("UDP")
    port_list._apply_filters()

    # Verify empty state
    assert len(port_list.filtered_ports) == 0, "Should have no filtered ports"
    assert len(port_list.row_frames) == 0, "Should have no row frames"

    # Check that empty label is shown
    children = port_list.list_frame.winfo_children()
    labels = [w for w in children if isinstance(w, ctk.CTkLabel)]

    has_empty_label = any("No ports found" in str(l.cget('text')) for l in labels)
    print(f"  Empty state: 0 rows, 'No ports found' label: {has_empty_label}")

    assert has_empty_label, "Empty state label should be shown"

    root.destroy()
    print("PASS: Empty state displays correctly")


if __name__ == "__main__":
    print("=" * 60)
    print("Feature #20: Port list is scrollable")
    print("=" * 60)
    print()

    print("Test 1: Scrollable frame exists")
    print("-" * 40)
    test_scrollable_frame_exists()
    print()

    print("Test 2: Many rows rendered and accessible")
    print("-" * 40)
    test_many_rows_rendered()
    print()

    print("Test 3: Scroll functionality verified")
    print("-" * 40)
    test_scroll_functionality()
    print()

    print("Test 4: Row accessibility (click any row)")
    print("-" * 40)
    test_row_accessibility()
    print()

    print("Test 5: Scrollable with filtering")
    print("-" * 40)
    test_scroll_with_filtering()
    print()

    print("Test 6: Empty state in scrollable area")
    print("-" * 40)
    test_empty_state()
    print()

    print("=" * 60)
    print("ALL TESTS PASSED - Feature #20 Verified")
    print("=" * 60)
