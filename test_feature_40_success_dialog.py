#!/usr/bin/env python3
"""
Test Feature #40: Success confirmation shown after release

Verifies that when a port is successfully released, a success dialog appears
showing confirmation that the port was released.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from unittest.mock import patch, MagicMock


def test_success_dialog_exists():
    """Test that SuccessDialog class exists in dialogs module."""
    from src.components.dialogs import SuccessDialog

    # Verify it's a class
    assert isinstance(SuccessDialog, type), "SuccessDialog should be a class"

    # Verify it inherits from CTkToplevel
    assert issubclass(SuccessDialog, ctk.CTkToplevel), "SuccessDialog should inherit from CTkToplevel"

    print("PASS: SuccessDialog class exists and inherits from CTkToplevel")


def test_success_dialog_parameters():
    """Test that SuccessDialog has correct parameters."""
    from src.components.dialogs import SuccessDialog
    import inspect

    params = inspect.signature(SuccessDialog.__init__).parameters

    # Required parameters
    assert 'parent' in params, "SuccessDialog should accept 'parent' parameter"
    assert 'title' in params, "SuccessDialog should accept 'title' parameter"
    assert 'message' in params, "SuccessDialog should accept 'message' parameter"
    assert 'details' in params, "SuccessDialog should accept 'details' parameter"
    assert 'on_close' in params, "SuccessDialog should accept 'on_close' parameter"

    print("PASS: SuccessDialog has all required parameters")


def test_success_dialog_creation():
    """Test that SuccessDialog can be created."""
    from src.components.dialogs import SuccessDialog

    # Create a root window
    root = ctk.CTk()
    root.withdraw()

    try:
        # Create success dialog
        dialog = SuccessDialog(
            root,
            title="Port Released",
            message="Port 8080 has been released successfully.",
            details="Process 'test.exe' (PID: 1234) was terminated.",
        )

        # Verify dialog was created
        assert dialog is not None, "Dialog should be created"
        assert dialog.winfo_exists(), "Dialog window should exist"

        # Verify title
        assert dialog.title() == "Port Released", f"Dialog title should be 'Port Released', got '{dialog.title()}'"

        print("PASS: SuccessDialog can be created with proper title")

        # Clean up
        dialog.destroy()
    finally:
        root.destroy()


def test_success_dialog_has_green_indicator():
    """Test that SuccessDialog has green success indicator."""
    from src.components.dialogs import SuccessDialog

    # Create a root window
    root = ctk.CTk()
    root.withdraw()

    try:
        # Create success dialog
        dialog = SuccessDialog(
            root,
            title="Success",
            message="Operation completed.",
        )

        # Find the success indicator label
        success_text_found = False
        green_color_found = False

        def find_success_label(widget):
            nonlocal success_text_found, green_color_found

            if isinstance(widget, ctk.CTkLabel):
                text = widget.cget("text")
                if "SUCCESS" in str(text).upper():
                    success_text_found = True
                    text_color = widget.cget("text_color")
                    # Green color from design system: #4CAF50
                    if text_color == "#4CAF50":
                        green_color_found = True

            for child in widget.winfo_children():
                find_success_label(child)

        find_success_label(dialog)

        assert success_text_found, "Dialog should contain 'SUCCESS' text"
        assert green_color_found, "Success text should be green (#4CAF50)"

        print("PASS: SuccessDialog has green success indicator")

        dialog.destroy()
    finally:
        root.destroy()


def test_success_dialog_has_ok_button():
    """Test that SuccessDialog has OK button to close."""
    from src.components.dialogs import SuccessDialog

    # Create a root window
    root = ctk.CTk()
    root.withdraw()

    try:
        # Create success dialog
        dialog = SuccessDialog(
            root,
            title="Success",
            message="Operation completed.",
        )

        # Find the OK button
        ok_button_found = False

        def find_ok_button(widget):
            nonlocal ok_button_found

            if isinstance(widget, ctk.CTkButton):
                text = widget.cget("text")
                if str(text).upper() == "OK":
                    ok_button_found = True
                    return

            for child in widget.winfo_children():
                find_ok_button(child)

        find_ok_button(dialog)

        assert ok_button_found, "Dialog should have an 'OK' button"

        print("PASS: SuccessDialog has OK button")

        dialog.destroy()
    finally:
        root.destroy()


def test_port_list_shows_success_on_release():
    """Test that port list shows success dialog after successful release."""
    from src.views.port_list import PortListView
    from src.services.port_scanner import PortScanner
    from src.services.classifier import PortClassifier

    # Create mocks
    mock_scanner = MagicMock(spec=PortScanner)
    mock_scanner.scan_with_error.return_value = ([
        {"port": 8080, "protocol": "TCP", "process": "test_process", "pid": 9999}
    ], None)

    mock_classifier = MagicMock(spec=PortClassifier)
    mock_classifier.classify.return_value = "safe"
    mock_classifier.get_recommendation.return_value = {"text": "Safe to close"}
    mock_classifier.get_description.return_value = None

    # Create root window
    root = ctk.CTk()
    root.withdraw()

    try:
        # Create port list view
        view = PortListView(root, mock_scanner, mock_classifier)

        # Select a port
        view.selected_port = {"port": 8080, "protocol": "TCP", "process": "test_process", "pid": 9999}

        # Mock the port releaser to return success
        with patch('src.services.port_releaser.PortReleaser') as MockReleaser:
            mock_releaser_instance = MagicMock()
            mock_releaser_instance.release.return_value = (True, "Successfully terminated", ["taskkill /PID 9999"])
            MockReleaser.return_value = mock_releaser_instance

            # Track if SuccessDialog was created
            with patch('src.components.dialogs.SuccessDialog') as MockSuccessDialog:
                # Execute the release
                view._do_release()

                # Verify SuccessDialog was called
                assert MockSuccessDialog.called, "SuccessDialog should be shown on successful release"

                # Check the parameters
                call_kwargs = MockSuccessDialog.call_args[1] if MockSuccessDialog.call_args[1] else {}
                call_args = MockSuccessDialog.call_args[0] if MockSuccessDialog.call_args[0] else ()

                # Could be positional or keyword args
                if call_kwargs:
                    assert "Port Released" in str(call_kwargs.get('title', '')) or "Success" in str(call_kwargs.get('title', '')), \
                        "Dialog should have appropriate title"
                    assert "8080" in str(call_kwargs.get('message', '')), \
                        "Dialog message should mention the port number"

                print("PASS: SuccessDialog is shown when port release succeeds")
    finally:
        root.destroy()


def test_success_dialog_shows_port_details():
    """Test that success dialog shows port number and process details."""
    from src.views.port_list import PortListView
    from src.services.port_scanner import PortScanner
    from src.services.classifier import PortClassifier

    # Create mocks
    mock_scanner = MagicMock(spec=PortScanner)
    mock_scanner.scan_with_error.return_value = ([
        {"port": 3000, "protocol": "TCP", "process": "node.exe", "pid": 5555}
    ], None)

    mock_classifier = MagicMock(spec=PortClassifier)
    mock_classifier.classify.return_value = "safe"
    mock_classifier.get_recommendation.return_value = {"text": "Safe to close"}
    mock_classifier.get_description.return_value = None

    # Create root window
    root = ctk.CTk()
    root.withdraw()

    try:
        # Create port list view
        view = PortListView(root, mock_scanner, mock_classifier)

        # Select a specific port
        view.selected_port = {"port": 3000, "protocol": "TCP", "process": "node.exe", "pid": 5555}

        # Mock the port releaser to return success
        with patch('src.services.port_releaser.PortReleaser') as MockReleaser:
            mock_releaser_instance = MagicMock()
            mock_releaser_instance.release.return_value = (True, "Successfully terminated", ["kill 5555"])
            MockReleaser.return_value = mock_releaser_instance

            # Track SuccessDialog creation
            with patch('src.components.dialogs.SuccessDialog') as MockSuccessDialog:
                # Execute the release
                view._do_release()

                # Verify SuccessDialog was called with correct port info
                assert MockSuccessDialog.called, "SuccessDialog should be shown"

                call_kwargs = MockSuccessDialog.call_args[1] if MockSuccessDialog.call_args[1] else {}

                # Check message contains port number
                message = call_kwargs.get('message', '')
                assert "3000" in message, f"Message should contain port number 3000, got: {message}"

                # Check details contain process name and PID
                details = call_kwargs.get('details', '')
                assert "node.exe" in details, f"Details should contain process name, got: {details}"
                assert "5555" in details, f"Details should contain PID, got: {details}"

                print("PASS: SuccessDialog shows port number, process name, and PID")
    finally:
        root.destroy()


if __name__ == "__main__":
    print("=" * 60)
    print("Testing Feature #40: Success confirmation shown after release")
    print("=" * 60)

    tests = [
        test_success_dialog_exists,
        test_success_dialog_parameters,
        test_success_dialog_creation,
        test_success_dialog_has_green_indicator,
        test_success_dialog_has_ok_button,
        test_port_list_shows_success_on_release,
        test_success_dialog_shows_port_details,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"FAIL: {test.__name__}: {e}")
            failed += 1

    print("=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)

    if failed > 0:
        sys.exit(1)
