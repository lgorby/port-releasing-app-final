#!/usr/bin/env python3
"""
Quick test for Feature #74: Keyboard shortcuts - code verification only.

This test verifies the code implementation without running the GUI.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_imports():
    """Test that all keyboard shortcut code imports correctly."""
    # Import app module
    from src.app import PortManagerApp
    from src.components.dialogs import KeyboardShortcutsDialog
    from src.components.navbar import NavigationBar
    return True


def test_app_has_setup_keyboard_shortcuts():
    """Test that PortManagerApp has _setup_keyboard_shortcuts method."""
    from src.app import PortManagerApp
    assert hasattr(PortManagerApp, '_setup_keyboard_shortcuts')
    return True


def test_app_has_shortcut_handlers():
    """Test that PortManagerApp has all keyboard shortcut handlers."""
    from src.app import PortManagerApp

    handlers = [
        '_on_f5_refresh',
        '_on_ctrl_f_search',
        '_on_escape',
        '_on_delete_release',
        '_on_arrow_up',
        '_on_arrow_down',
        '_navigate_port_list_row',
        '_on_enter_activate',
        '_show_shortcuts_help',
    ]

    for handler in handlers:
        assert hasattr(PortManagerApp, handler), f"Missing handler: {handler}"

    return True


def test_navbar_has_help():
    """Test that NavigationBar supports help callback."""
    from src.components.navbar import NavigationBar
    import inspect

    sig = inspect.signature(NavigationBar.__init__)
    params = list(sig.parameters.keys())

    assert 'on_help' in params, "NavigationBar should have on_help parameter"
    return True


def test_keyboard_shortcuts_dialog_exists():
    """Test that KeyboardShortcutsDialog exists with proper structure."""
    from src.components.dialogs import KeyboardShortcutsDialog
    import inspect

    # Check it's a class
    assert inspect.isclass(KeyboardShortcutsDialog)

    # Check it has _setup_ui method
    assert hasattr(KeyboardShortcutsDialog, '_setup_ui')

    return True


def test_setup_keyboard_shortcuts_code():
    """Test the actual keyboard shortcut setup code content."""
    from src.app import PortManagerApp
    import inspect

    source = inspect.getsource(PortManagerApp._setup_keyboard_shortcuts)

    # Check for all required bindings in the source
    required_bindings = [
        '<F5>',
        '<Control-f>',
        '<Escape>',
        '<Delete>',
        '<Control-d>',
        '<Up>',
        '<Down>',
        '<Return>',
        '<F1>',
    ]

    for binding in required_bindings:
        assert binding in source, f"Missing binding in source: {binding}"

    return True


def test_shortcuts_dialog_contains_shortcuts():
    """Test that the shortcuts dialog code references expected shortcuts."""
    from src.components.dialogs import KeyboardShortcutsDialog
    import inspect

    source = inspect.getsource(KeyboardShortcutsDialog)

    # Check for key shortcut labels in the dialog
    expected_shortcuts = [
        'F5',
        'Ctrl+F',
        'Escape',
        'Delete',
        'Ctrl+A',
        'Enter',
        'F1',
    ]

    for shortcut in expected_shortcuts:
        assert shortcut in source, f"Missing shortcut label: {shortcut}"

    return True


def main():
    """Run all tests."""
    tests = [
        test_imports,
        test_app_has_setup_keyboard_shortcuts,
        test_app_has_shortcut_handlers,
        test_navbar_has_help,
        test_keyboard_shortcuts_dialog_exists,
        test_setup_keyboard_shortcuts_code,
        test_shortcuts_dialog_contains_shortcuts,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            result = test()
            if result:
                passed += 1
        except AssertionError as e:
            failed += 1
        except Exception as e:
            failed += 1

    # Return exit code 0 if all passed
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    exit_code = main()
    exit(exit_code)
