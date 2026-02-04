#!/usr/bin/env python3
"""
Test Feature #17: Port list shows all required columns

Tests that all specified columns are present in the Port List view:
- Port number column
- Protocol column
- Process name column
- PID column
- Recommendation/Status column
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))


def test_header_columns_exist():
    """Test that header columns are defined correctly."""
    from views.port_list import PortListView
    import customtkinter as ctk

    # Create minimal test environment
    root = ctk.CTk()
    root.withdraw()  # Hide window

    # We need to check the headers array used in the view
    # Looking at the source, headers are: ["Port", "Protocol", "Process", "PID", "Status"]
    expected_headers = ["Port", "Protocol", "Process", "PID", "Status"]

    # Create mock scanner and classifier
    class MockScanner:
        def scan_with_error(self):
            return [], None  # Return empty list, no error

    class MockClassifier:
        def classify(self, port):
            return "safe"

    # Create port list view
    port_list = PortListView(root, MockScanner(), MockClassifier())

    # Check headers_frame exists
    assert hasattr(port_list, 'headers_frame'), "headers_frame should exist"

    # Get all children of headers_frame
    header_widgets = port_list.headers_frame.winfo_children()

    # Should have 5 header labels
    assert len(header_widgets) >= 5, f"Should have at least 5 header labels, got {len(header_widgets)}"

    # Get text from each header label
    header_texts = []
    for widget in header_widgets:
        if hasattr(widget, 'cget'):
            try:
                text = widget.cget('text')
                header_texts.append(text)
            except:
                pass

    print(f"Header texts found: {header_texts}")

    # Verify each expected header exists
    for expected in expected_headers:
        assert expected in header_texts, f"Header '{expected}' should exist in {header_texts}"

    root.destroy()
    print("PASS: All header columns exist")


def test_row_columns_created():
    """Test that row columns are created with correct data."""
    from views.port_list import PortListView
    import customtkinter as ctk

    root = ctk.CTk()
    root.withdraw()

    # Create mock data
    test_ports = [
        {"port": 8080, "protocol": "TCP", "process": "python.exe", "pid": 12345},
        {"port": 443, "protocol": "TCP", "process": "nginx.exe", "pid": 54321},
    ]

    class MockScanner:
        def scan_with_error(self):
            return test_ports, None

    class MockClassifier:
        def classify(self, port):
            return "safe"

    port_list = PortListView(root, MockScanner(), MockClassifier())

    # Check that rows were created
    row_frames = port_list.row_frames
    print(f"Row frames created: {len(row_frames)}")

    # Should have 2 rows
    assert len(row_frames) == 2, f"Should have 2 row frames, got {len(row_frames)}"

    # Check first row has 5 columns (labels)
    first_row = row_frames[0]
    row_children = first_row.winfo_children()

    # Should have 5 labels (Port, Protocol, Process, PID, Status)
    assert len(row_children) >= 5, f"Each row should have at least 5 columns, got {len(row_children)}"

    # Get column texts from first row
    column_texts = []
    for widget in row_children:
        if hasattr(widget, 'cget'):
            try:
                text = widget.cget('text')
                column_texts.append(text)
            except:
                pass

    print(f"Column texts in first row: {column_texts}")

    # Verify expected values exist
    assert "8080" in column_texts, f"Port 8080 should be displayed: {column_texts}"
    assert "TCP" in column_texts, f"Protocol TCP should be displayed: {column_texts}"
    assert "python.exe" in column_texts, f"Process name should be displayed: {column_texts}"
    assert "12345" in column_texts, f"PID should be displayed: {column_texts}"
    assert "Safe" in column_texts, f"Status 'Safe' should be displayed: {column_texts}"

    root.destroy()
    print("PASS: All row columns are created with correct data")


def test_full_app_columns():
    """Test columns in the full app context."""
    from src.app import PortManagerApp

    app = PortManagerApp()
    app.root.withdraw()  # Hide window for testing

    # Navigate to Port List view
    app.show_port_list()

    # Get the port list view
    port_list = app.port_list_view

    # Verify headers frame exists and has correct headers
    assert hasattr(port_list, 'headers_frame'), "Port list should have headers_frame"

    header_widgets = port_list.headers_frame.winfo_children()
    header_texts = []
    for widget in header_widgets:
        if hasattr(widget, 'cget'):
            try:
                text = widget.cget('text')
                if text:  # Only add non-empty text
                    header_texts.append(text)
            except:
                pass

    print(f"Headers in full app: {header_texts}")

    # Required columns from spec:
    # - Port number column
    # - Protocol column (TCP/UDP)
    # - Process name column
    # - PID column
    # - Recommendation/Status column (with icon)

    required_columns = {
        "Port": "Port number column",
        "Protocol": "Protocol column (TCP/UDP)",
        "Process": "Process name column",
        "PID": "PID column",
        "Status": "Recommendation/Status column"
    }

    for col_name, description in required_columns.items():
        assert col_name in header_texts, f"{description} ('{col_name}') should exist. Found: {header_texts}"
        print(f"  VERIFIED: {description} ('{col_name}')")

    # Check that port data has all required fields displayed
    if port_list.filtered_ports and len(port_list.row_frames) > 0:
        first_row = port_list.row_frames[0]
        row_widgets = first_row.winfo_children()

        # Should have 5 columns
        column_count = len([w for w in row_widgets if hasattr(w, 'cget')])
        print(f"  Row has {column_count} columns")
        assert column_count >= 5, f"Each row should have at least 5 columns"

    app.root.destroy()
    print("PASS: Full app columns verified")


def test_column_positions():
    """Test that columns are in correct order."""
    from views.port_list import PortListView
    import customtkinter as ctk

    root = ctk.CTk()
    root.withdraw()

    test_ports = [
        {"port": 3000, "protocol": "UDP", "process": "node.exe", "pid": 99999},
    ]

    class MockScanner:
        def scan_with_error(self):
            return test_ports, None

    class MockClassifier:
        def classify(self, port):
            return "caution"

    port_list = PortListView(root, MockScanner(), MockClassifier())

    # Verify header order
    header_widgets = port_list.headers_frame.winfo_children()
    header_texts = []
    for widget in header_widgets:
        if hasattr(widget, 'cget'):
            try:
                text = widget.cget('text')
                if text:
                    header_texts.append(text)
            except:
                pass

    expected_order = ["Port", "Protocol", "Process", "PID", "Status"]
    assert header_texts == expected_order, f"Headers should be in order {expected_order}, got {header_texts}"
    print(f"Header order verified: {header_texts}")

    # Verify row data order
    first_row = port_list.row_frames[0]
    row_widgets = first_row.winfo_children()
    row_texts = []
    for widget in row_widgets:
        if hasattr(widget, 'cget'):
            try:
                text = widget.cget('text')
                if text is not None:
                    row_texts.append(text)
            except:
                pass

    expected_row = ["3000", "UDP", "node.exe", "99999", "Caution"]
    assert row_texts == expected_row, f"Row data should be {expected_row}, got {row_texts}"
    print(f"Row data order verified: {row_texts}")

    root.destroy()
    print("PASS: Column positions are correct")


if __name__ == "__main__":
    print("=" * 60)
    print("Feature #17: Port list shows all required columns")
    print("=" * 60)
    print()

    print("Test 1: Header columns exist")
    print("-" * 40)
    test_header_columns_exist()
    print()

    print("Test 2: Row columns are created correctly")
    print("-" * 40)
    test_row_columns_created()
    print()

    print("Test 3: Full app columns verification")
    print("-" * 40)
    test_full_app_columns()
    print()

    print("Test 4: Column positions are correct")
    print("-" * 40)
    test_column_positions()
    print()

    print("=" * 60)
    print("ALL TESTS PASSED - Feature #17 Verified")
    print("=" * 60)
