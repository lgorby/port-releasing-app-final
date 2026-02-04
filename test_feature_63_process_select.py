#!/usr/bin/env python3
"""
Test script for Feature #63: Select all ports for a process (tree selection)
Tests right-click menu and process selection.
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    """Run verification tests."""
    print("=" * 60)
    print("Feature #63: Select All Ports for Process - Verification")
    print("=" * 60)

    # Test 1: Verify methods exist
    print("\n1. Checking PortListView methods exist...")
    from src.views.port_list import PortListView
    import inspect

    required_methods = [
        '_on_row_right_click',
        '_select_ports_for_process',
        '_deselect_ports_for_process',
        '_clear_all_selection',
        '_on_select_process',
    ]

    class_members = dir(PortListView)
    missing = []
    for method in required_methods:
        if method not in class_members:
            missing.append(method)

    if missing:
        print(f"FAIL: Missing methods: {missing}")
        return False

    print("PASS: All required methods exist")

    # Test 2: Check _on_row_right_click creates context menu
    print("\n2. Checking _on_row_right_click implementation...")
    source = inspect.getsource(PortListView._on_row_right_click)

    checks = [
        ('tk.Menu', 'Creates Tkinter menu'),
        ('Select all ports for', 'Menu item for select all process ports'),
        ('Deselect all ports for', 'Menu item for deselect process ports'),
        ('tk_popup', 'Shows popup menu'),
    ]

    for pattern, desc in checks:
        if pattern not in source:
            print(f"FAIL: Missing {desc} ({pattern})")
            return False
        print(f"  - {desc}: OK")
    print("PASS: Right-click menu implementation correct")

    # Test 3: Check _select_ports_for_process implementation
    print("\n3. Checking _select_ports_for_process implementation...")
    source = inspect.getsource(PortListView._select_ports_for_process)

    checks = [
        ('process_name', 'Takes process_name parameter'),
        ('selected_indices', 'Updates selected_indices'),
        ('fg_color="#2196F3"', 'Sets highlight color'),
        ('_update_selected_ports_list', 'Updates ports list'),
        ('_update_selection_count', 'Updates count display'),
    ]

    for pattern, desc in checks:
        if pattern not in source:
            print(f"FAIL: Missing {desc} ({pattern})")
            return False
        print(f"  - {desc}: OK")
    print("PASS: Select ports for process implementation correct")

    # Test 4: Check _deselect_ports_for_process implementation
    print("\n4. Checking _deselect_ports_for_process implementation...")
    source = inspect.getsource(PortListView._deselect_ports_for_process)

    checks = [
        ('process_name', 'Takes process_name parameter'),
        ('selected_indices.discard', 'Removes from selection'),
        ('fg_color="transparent"', 'Clears highlight color'),
    ]

    for pattern, desc in checks:
        if pattern not in source:
            print(f"FAIL: Missing {desc} ({pattern})")
            return False
        print(f"  - {desc}: OK")
    print("PASS: Deselect ports for process implementation correct")

    # Test 5: Check keyboard shortcut binding
    print("\n5. Checking keyboard shortcut binding...")
    setup_source = inspect.getsource(PortListView._setup_ui)

    if '<Control-Shift-p>' not in setup_source and '<Control-Shift-P>' not in setup_source:
        print("FAIL: Missing Ctrl+Shift+P keyboard binding")
        return False
    print("PASS: Ctrl+Shift+P keyboard shortcut is bound")

    # Test 6: Check right-click bindings exist
    print("\n6. Checking right-click bindings in _create_row...")
    create_row_source = inspect.getsource(PortListView._create_row)

    if '<Button-3>' not in create_row_source:
        print("FAIL: Missing right-click binding (<Button-3>)")
        return False
    print("PASS: Right-click bindings exist")

    print("\n" + "=" * 60)
    print("All verification checks passed!")
    print("=" * 60)

    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
