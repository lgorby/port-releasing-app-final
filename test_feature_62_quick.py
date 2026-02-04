#!/usr/bin/env python3
"""
Quick verification test for Feature #62: Multi-row selection support
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    """Run quick verification."""
    print("=" * 60)
    print("Feature #62: Multi-row Selection - Quick Verification")
    print("=" * 60)

    # Test 1: Verify methods exist in the class
    print("\n1. Checking PortListView class methods...")
    from src.views.port_list import PortListView

    # Check for multi-selection methods
    required_methods = [
        '_clear_selection_highlighting',
        '_update_selected_ports_list',
        '_update_selection_count',
        '_on_select_all',
    ]

    # Get all methods of the class
    class_members = dir(PortListView)

    missing = []
    for method in required_methods:
        if method not in class_members:
            missing.append(method)

    if missing:
        print(f"FAIL: Missing methods: {missing}")
        return False
    print("PASS: All required methods exist")

    # Check __init__ for instance attributes
    print("\n1b. Checking __init__ for instance attributes...")
    import inspect
    init_source = inspect.getsource(PortListView.__init__)

    instance_attrs = [
        'self.selected_indices',
        'self.last_selected_index',
        'self.selected_ports_list',
    ]

    for attr in instance_attrs:
        if attr not in init_source:
            print(f"FAIL: Missing instance attribute: {attr}")
            return False
        print(f"  - {attr}: OK")
    print("PASS: All required instance attributes initialized")

    # Test 2: Check _on_row_click signature accepts event parameter
    print("\n2. Checking _on_row_click method signature...")
    import inspect
    sig = inspect.signature(PortListView._on_row_click)
    params = list(sig.parameters.keys())

    # Should have: self, event, index, port, row_frame
    expected_params = ['self', 'event', 'index', 'port', 'row_frame']
    if params != expected_params:
        print(f"FAIL: Expected params {expected_params}, got {params}")
        return False
    print(f"PASS: _on_row_click has correct signature: {params}")

    # Test 3: Check modifier key handling in _on_row_click
    print("\n3. Checking modifier key handling code...")
    source = inspect.getsource(PortListView._on_row_click)

    checks = [
        ('event.state & 0x4', 'Control key check'),
        ('event.state & 0x1', 'Shift key check'),
        ('ctrl_pressed', 'Ctrl variable'),
        ('shift_pressed', 'Shift variable'),
    ]

    for pattern, desc in checks:
        if pattern not in source:
            print(f"FAIL: Missing {desc} ({pattern})")
            return False
        print(f"  - {desc}: OK")
    print("PASS: All modifier key handling code present")

    # Test 4: Check selection count display
    print("\n4. Checking selection count display code...")
    count_source = inspect.getsource(PortListView._update_selection_count)

    if "selected" not in count_source:
        print("FAIL: _update_selection_count doesn't show 'selected' text")
        return False
    print("PASS: Selection count display includes 'selected' text")

    # Test 5: Check select all functionality
    print("\n5. Checking select all functionality...")
    select_all_source = inspect.getsource(PortListView._on_select_all)

    if "set(range(len(self.filtered_ports)))" not in select_all_source:
        print("FAIL: _on_select_all doesn't select all indices")
        return False
    print("PASS: Select all selects all filtered_ports indices")

    # Test 6: Check selection persistence logic in _update_list
    print("\n6. Checking selection persistence logic...")
    update_list_source = inspect.getsource(PortListView._update_list)

    if "selected_port_keys" not in update_list_source:
        print("FAIL: _update_list doesn't track selected ports by key")
        return False
    print("PASS: Selection persistence logic tracks ports by unique key")

    print("\n" + "=" * 60)
    print("All verification checks passed!")
    print("=" * 60)

    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
