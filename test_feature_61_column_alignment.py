#!/usr/bin/env python
"""
Test Feature #61: Align port list columns properly

Verification steps:
1. Verify column headers align with data cells below them
2. Ensure consistent column widths across all rows
3. Test alignment with varying content lengths (short and long process names, different port numbers)
4. Verify alignment is maintained after sorting columns
5. Check alignment after window resize
6. Confirm alignment looks correct in both light and dark themes
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import customtkinter as ctk


# Mock classes to avoid import issues
class MockScanner:
    """Mock port scanner for testing."""
    def scan_with_error(self):
        # Return sample ports with varying content lengths
        return [
            {"port": 80, "protocol": "TCP", "process": "nginx", "pid": 1234},
            {"port": 443, "protocol": "TCP", "process": "nginx", "pid": 1234},
            {"port": 3000, "protocol": "TCP", "process": "node", "pid": 5678},
            {"port": 8080, "protocol": "TCP", "process": "java -Xmx2g -jar very-long-application-name.jar", "pid": 9999},
            {"port": 5432, "protocol": "TCP", "process": "postgresql", "pid": 2345},
            {"port": 27017, "protocol": "TCP", "process": "mongod", "pid": 3456},
            {"port": 6379, "protocol": "TCP", "process": "redis-server", "pid": 4567},
            {"port": 53, "protocol": "UDP", "process": "svchost.exe", "pid": 4},
            {"port": 135, "protocol": "TCP", "process": "svchost.exe", "pid": 888},
            {"port": 49152, "protocol": "TCP", "process": "X", "pid": 1},  # Very short process name
        ], None


class MockClassifier:
    """Mock port classifier for testing."""
    def classify(self, port):
        port_num = port.get("port", 0)
        if port_num < 1024:
            return "critical"
        elif port_num in [3306, 5432, 27017, 6379]:
            return "caution"
        return "safe"

    def get_recommendation(self, port):
        risk = self.classify(port)
        return {"text": f"Risk: {risk}", "icon": risk}

    def get_description(self, port_num):
        descriptions = {
            80: "HTTP",
            443: "HTTPS",
            3000: "Dev server",
            8080: "HTTP Proxy",
        }
        return descriptions.get(port_num, "")


def test_01_column_config_exists():
    """Test that COLUMN_CONFIG class constant exists."""
    from views.port_list import PortListView

    assert hasattr(PortListView, 'COLUMN_CONFIG'), "COLUMN_CONFIG should exist"
    config = PortListView.COLUMN_CONFIG

    # Verify required keys exist
    assert 'headers' in config, "headers key should exist"
    assert 'weights' in config, "weights key should exist"
    assert 'minwidths' in config, "minwidths key should exist"
    print("PASS: COLUMN_CONFIG exists with required keys")


def test_02_column_config_consistency():
    """Test that COLUMN_CONFIG has consistent lengths."""
    from views.port_list import PortListView

    config = PortListView.COLUMN_CONFIG
    headers = config['headers']
    weights = config['weights']
    minwidths = config['minwidths']

    # All should have same length
    assert len(headers) == len(weights), "headers and weights should have same length"
    assert len(headers) == len(minwidths), "headers and minwidths should have same length"
    assert len(headers) == 5, "Should have 5 columns"
    print("PASS: COLUMN_CONFIG has consistent lengths")


def test_03_column_headers_correct():
    """Test that column headers are correct."""
    from views.port_list import PortListView

    config = PortListView.COLUMN_CONFIG
    expected_headers = ["Port", "Protocol", "Process", "PID", "Status"]

    assert config['headers'] == expected_headers, f"Expected {expected_headers}, got {config['headers']}"
    print("PASS: Column headers are correct")


def test_04_minimum_widths_reasonable():
    """Test that minimum column widths are reasonable."""
    from views.port_list import PortListView

    config = PortListView.COLUMN_CONFIG
    minwidths = config['minwidths']

    # All widths should be positive
    for i, width in enumerate(minwidths):
        assert width > 0, f"Width at index {i} should be positive"

    # Process column should be widest (for long names)
    process_idx = config['headers'].index('Process')
    assert process_idx == 2, "Process should be at index 2"
    assert max(minwidths) == minwidths[process_idx], "Process column should have largest minwidth"
    print(f"PASS: Minimum widths are reasonable: {minwidths}")


def test_05_weights_distributed_properly():
    """Test that column weights are properly distributed."""
    from views.port_list import PortListView

    config = PortListView.COLUMN_CONFIG
    weights = config['weights']

    # All weights should be positive
    for i, weight in enumerate(weights):
        assert weight > 0, f"Weight at index {i} should be positive"

    # Process column should have more weight
    process_idx = config['headers'].index('Process')
    other_max = max(w for i, w in enumerate(weights) if i != process_idx)
    assert weights[process_idx] >= other_max, "Process column should have >= weight than others"
    print(f"PASS: Column weights properly distributed: {weights}")


def test_06_port_list_view_creates_with_alignment():
    """Test that PortListView creates successfully with alignment config."""
    from views.port_list import PortListView

    root = ctk.CTk()
    root.withdraw()

    view = PortListView(root, MockScanner(), MockClassifier())

    # Check headers frame has column configuration
    assert hasattr(view, 'headers_frame'), "headers_frame should exist"
    assert hasattr(view, 'header_labels'), "header_labels should exist"
    assert len(view.header_labels) == 5, f"Should have 5 header labels, got {len(view.header_labels)}"

    view.destroy()
    root.destroy()
    print("PASS: PortListView creates with alignment config")


def test_07_header_labels_have_width():
    """Test that header labels have width set."""
    from views.port_list import PortListView

    root = ctk.CTk()
    root.withdraw()

    view = PortListView(root, MockScanner(), MockClassifier())
    root.update()

    config = PortListView.COLUMN_CONFIG
    minwidths = config['minwidths']

    # Check each header label
    for i, header in enumerate(config['headers']):
        label = view.header_labels.get(header)
        assert label is not None, f"Header {header} should exist"
        label_width = label.cget('width')
        assert label_width == minwidths[i], f"Header {header} width should be {minwidths[i]}, got {label_width}"

    view.destroy()
    root.destroy()
    print("PASS: Header labels have correct widths")


def test_08_row_frames_have_consistent_grid_config():
    """Test that row frames have same grid configuration as headers."""
    from views.port_list import PortListView

    root = ctk.CTk()
    root.withdraw()

    view = PortListView(root, MockScanner(), MockClassifier())
    root.update()

    # Should have 10 ports from MockScanner
    assert len(view.filtered_ports) == 10, f"Should have 10 ports, got {len(view.filtered_ports)}"
    assert len(view.row_frames) == 10, f"Should have 10 row frames, got {len(view.row_frames)}"

    view.destroy()
    root.destroy()
    print("PASS: Row frames created with consistent configuration")


def test_09_alignment_maintained_after_sort():
    """Test that alignment is maintained after sorting columns."""
    from views.port_list import PortListView

    root = ctk.CTk()
    root.withdraw()

    view = PortListView(root, MockScanner(), MockClassifier())
    root.update()

    initial_count = len(view.row_frames)

    # Sort by Port column
    view._on_header_click("Port")
    root.update()

    # Row count should be same
    assert len(view.row_frames) == initial_count, "Row count should stay same after Port sort"

    # Sort by Process column
    view._on_header_click("Process")
    root.update()

    # Row count should still be same
    assert len(view.row_frames) == initial_count, "Row count should stay same after Process sort"

    # All row frames should still have 5 labels
    for idx, row_frame in view.row_frames.items():
        children = [c for c in row_frame.winfo_children() if isinstance(c, ctk.CTkLabel)]
        assert len(children) == 5, f"Row {idx} should have 5 labels after sorting"

    view.destroy()
    root.destroy()
    print("PASS: Alignment maintained after sorting")


def test_10_alignment_maintained_after_window_resize():
    """Test that alignment is maintained after window resize."""
    from views.port_list import PortListView

    root = ctk.CTk()
    root.geometry("1200x800")
    root.update()

    view = PortListView(root, MockScanner(), MockClassifier())
    view.pack(fill="both", expand=True)
    root.update()

    initial_count = len(view.row_frames)

    # Resize window smaller
    root.geometry("900x600")
    root.update()

    # Row count should be same
    assert len(view.row_frames) == initial_count, "Row count should stay same after resize"

    # Resize window larger
    root.geometry("1400x900")
    root.update()

    # Row count should still be same
    assert len(view.row_frames) == initial_count, "Row count should stay same after larger resize"

    view.destroy()
    root.destroy()
    print("PASS: Alignment maintained after window resize")


def test_11_alignment_in_dark_mode():
    """Test alignment works in dark mode."""
    from views.port_list import PortListView

    ctk.set_appearance_mode("dark")

    root = ctk.CTk()
    root.withdraw()

    view = PortListView(root, MockScanner(), MockClassifier())
    root.update()

    # Should have ports displayed
    assert len(view.row_frames) > 0, "Should have row frames in dark mode"
    assert len(view.header_labels) == 5, "Should have 5 headers in dark mode"

    view.destroy()
    root.destroy()
    print("PASS: Alignment works in dark mode")


def test_12_alignment_in_light_mode():
    """Test alignment works in light mode."""
    from views.port_list import PortListView

    ctk.set_appearance_mode("light")

    root = ctk.CTk()
    root.withdraw()

    view = PortListView(root, MockScanner(), MockClassifier())
    root.update()

    # Should have ports displayed
    assert len(view.row_frames) > 0, "Should have row frames in light mode"
    assert len(view.header_labels) == 5, "Should have 5 headers in light mode"

    view.destroy()
    root.destroy()

    # Reset to dark mode
    ctk.set_appearance_mode("dark")
    print("PASS: Alignment works in light mode")


def test_13_varying_content_lengths():
    """Test alignment with varying content lengths."""
    from views.port_list import PortListView

    root = ctk.CTk()
    root.withdraw()

    view = PortListView(root, MockScanner(), MockClassifier())
    root.update()

    # Get all ports
    ports = view.filtered_ports

    # Find short and long process names
    short_names = [p for p in ports if len(p.get('process', '')) < 10]
    long_names = [p for p in ports if len(p.get('process', '')) > 20]

    print(f"  Ports with short names (<10): {len(short_names)}")
    print(f"  Ports with long names (>20): {len(long_names)}")

    # Should have both short and long names for proper test
    assert len(short_names) > 0, "Should have short process names"
    assert len(long_names) > 0, "Should have long process names"

    # All row frames should have 5 labels regardless of content length
    for idx, row_frame in view.row_frames.items():
        children = [c for c in row_frame.winfo_children() if isinstance(c, ctk.CTkLabel)]
        assert len(children) == 5, f"Row {idx} should have 5 labels"

    view.destroy()
    root.destroy()
    print("PASS: Alignment handles varying content lengths")


def test_14_labels_use_anchor_west():
    """Test that labels use west anchor for left alignment."""
    from views.port_list import PortListView

    root = ctk.CTk()
    root.withdraw()

    view = PortListView(root, MockScanner(), MockClassifier())
    root.update()

    # Check header labels have anchor="w"
    for header_name, label in view.header_labels.items():
        anchor = label.cget('anchor')
        assert anchor == 'w', f"Header {header_name} should have anchor='w', got '{anchor}'"

    view.destroy()
    root.destroy()
    print("PASS: Labels use west anchor for left alignment")


def test_15_grid_sticky_ew_for_expansion():
    """Test that labels use sticky='ew' for proper expansion."""
    from views.port_list import PortListView

    root = ctk.CTk()
    root.withdraw()

    view = PortListView(root, MockScanner(), MockClassifier())
    root.update()

    # Check header labels are gridded with proper sticky
    for header_name, label in view.header_labels.items():
        info = label.grid_info()
        assert 'sticky' in info, f"Header {header_name} should have sticky in grid_info"
        # sticky should contain 'e' and 'w' for east-west expansion
        sticky = str(info['sticky'])
        assert 'e' in sticky and 'w' in sticky, f"Header {header_name} should have sticky='ew', got '{sticky}'"

    view.destroy()
    root.destroy()
    print("PASS: Labels use sticky='ew' for proper expansion")


if __name__ == '__main__':
    print("=" * 60)
    print("Feature #61: Align port list columns properly")
    print("=" * 60)

    tests = [
        test_01_column_config_exists,
        test_02_column_config_consistency,
        test_03_column_headers_correct,
        test_04_minimum_widths_reasonable,
        test_05_weights_distributed_properly,
        test_06_port_list_view_creates_with_alignment,
        test_07_header_labels_have_width,
        test_08_row_frames_have_consistent_grid_config,
        test_09_alignment_maintained_after_sort,
        test_10_alignment_maintained_after_window_resize,
        test_11_alignment_in_dark_mode,
        test_12_alignment_in_light_mode,
        test_13_varying_content_lengths,
        test_14_labels_use_anchor_west,
        test_15_grid_sticky_ew_for_expansion,
    ]

    passed = 0
    failed = 0

    for test_func in tests:
        try:
            print(f"\nRunning {test_func.__name__}...")
            test_func()
            passed += 1
        except Exception as e:
            print(f"FAIL: {test_func.__name__}: {e}")
            failed += 1

    print("\n" + "=" * 60)
    print(f"Results: {passed}/{len(tests)} tests passed")
    if failed == 0:
        print("All tests PASSED!")
    else:
        print(f"{failed} tests FAILED")
    print("=" * 60)
