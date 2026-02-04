#!/usr/bin/env python3
"""
Final verification test for Feature #40: Success confirmation shown after release

This test comprehensively verifies that:
1. SuccessDialog exists and has correct structure
2. SuccessDialog shows green success indicator
3. SuccessDialog displays port number in message
4. SuccessDialog displays process details
5. SuccessDialog has OK button to close
6. SuccessDialog is called after successful port release
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from unittest.mock import patch, MagicMock


def test_1_success_dialog_structure():
    """Test SuccessDialog has correct structure."""
    from src.components.dialogs import SuccessDialog

    # Create root window
    root = ctk.CTk()
    root.withdraw()

    try:
        dialog = SuccessDialog(
            root,
            title="Port Released",
            message="Port 8080 has been released successfully.",
            details="Process 'test.exe' (PID: 1234) was terminated.",
        )

        # Verify dialog exists
        assert dialog.winfo_exists(), "Dialog should exist"
        assert dialog.title() == "Port Released", "Title should be 'Port Released'"

        dialog.destroy()
        print("PASS: SuccessDialog has correct structure")
        return True
    except Exception as e:
        print(f"FAIL: {e}")
        return False
    finally:
        root.destroy()


def test_2_success_dialog_green_indicator():
    """Test SuccessDialog has green success indicator."""
    from src.components.dialogs import SuccessDialog

    root = ctk.CTk()
    root.withdraw()

    try:
        dialog = SuccessDialog(root, message="Test")

        # Find success label
        success_found = False
        green_color_found = False

        def find_elements(widget):
            nonlocal success_found, green_color_found
            if isinstance(widget, ctk.CTkLabel):
                text = str(widget.cget("text"))
                if "SUCCESS" in text.upper():
                    success_found = True
                    color = widget.cget("text_color")
                    if color == "#4CAF50":
                        green_color_found = True

            for child in widget.winfo_children():
                find_elements(child)

        find_elements(dialog)

        assert success_found, "Should have SUCCESS text"
        assert green_color_found, "SUCCESS text should be green (#4CAF50)"

        dialog.destroy()
        print("PASS: SuccessDialog has green success indicator")
        return True
    except Exception as e:
        print(f"FAIL: {e}")
        return False
    finally:
        root.destroy()


def test_3_success_dialog_message():
    """Test SuccessDialog displays message correctly."""
    from src.components.dialogs import SuccessDialog

    root = ctk.CTk()
    root.withdraw()

    try:
        test_message = "Port 8080 has been released successfully."
        dialog = SuccessDialog(root, message=test_message)

        # Find message label
        message_found = False

        def find_elements(widget):
            nonlocal message_found
            if isinstance(widget, ctk.CTkLabel):
                text = str(widget.cget("text"))
                if "8080" in text:
                    message_found = True

            for child in widget.winfo_children():
                find_elements(child)

        find_elements(dialog)

        assert message_found, "Should display message with port number"

        dialog.destroy()
        print("PASS: SuccessDialog displays message correctly")
        return True
    except Exception as e:
        print(f"FAIL: {e}")
        return False
    finally:
        root.destroy()


def test_4_success_dialog_details():
    """Test SuccessDialog displays details correctly."""
    from src.components.dialogs import SuccessDialog

    root = ctk.CTk()
    root.withdraw()

    try:
        test_details = "Process 'node.exe' (PID: 12345) was terminated."
        dialog = SuccessDialog(root, message="Test", details=test_details)

        # Find details label
        process_found = False
        pid_found = False

        def find_elements(widget):
            nonlocal process_found, pid_found
            if isinstance(widget, ctk.CTkLabel):
                text = str(widget.cget("text"))
                if "node.exe" in text:
                    process_found = True
                if "12345" in text:
                    pid_found = True

            for child in widget.winfo_children():
                find_elements(child)

        find_elements(dialog)

        assert process_found, "Should display process name"
        assert pid_found, "Should display PID"

        dialog.destroy()
        print("PASS: SuccessDialog displays details correctly")
        return True
    except Exception as e:
        print(f"FAIL: {e}")
        return False
    finally:
        root.destroy()


def test_5_success_dialog_ok_button():
    """Test SuccessDialog has OK button."""
    from src.components.dialogs import SuccessDialog

    root = ctk.CTk()
    root.withdraw()

    try:
        dialog = SuccessDialog(root, message="Test")

        # Find OK button
        ok_button_found = False

        def find_elements(widget):
            nonlocal ok_button_found
            if isinstance(widget, ctk.CTkButton):
                text = str(widget.cget("text"))
                if text.upper() == "OK":
                    ok_button_found = True

            for child in widget.winfo_children():
                find_elements(child)

        find_elements(dialog)

        assert ok_button_found, "Should have OK button"

        dialog.destroy()
        print("PASS: SuccessDialog has OK button")
        return True
    except Exception as e:
        print(f"FAIL: {e}")
        return False
    finally:
        root.destroy()


def test_6_port_release_shows_success():
    """Test that successful port release shows SuccessDialog."""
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
    mock_classifier.get_recommendation.return_value = {"text": "Safe"}
    mock_classifier.get_description.return_value = None

    root = ctk.CTk()
    root.withdraw()

    try:
        view = PortListView(root, mock_scanner, mock_classifier)

        # Select port
        view.selected_port = {"port": 3000, "protocol": "TCP", "process": "node.exe", "pid": 5555}

        # Mock releaser to return success
        with patch('src.services.port_releaser.PortReleaser') as MockReleaser:
            mock_releaser = MagicMock()
            mock_releaser.release.return_value = (True, "Success", ["kill 5555"])
            MockReleaser.return_value = mock_releaser

            # Track SuccessDialog creation
            with patch('src.components.dialogs.SuccessDialog') as MockSuccessDialog:
                view._do_release()

                assert MockSuccessDialog.called, "SuccessDialog should be shown"

                # Verify call parameters
                kwargs = MockSuccessDialog.call_args[1]
                assert "3000" in kwargs.get('message', ''), "Message should contain port"
                assert "node.exe" in kwargs.get('details', ''), "Details should contain process"
                assert "5555" in kwargs.get('details', ''), "Details should contain PID"

        print("PASS: Successful port release shows SuccessDialog")
        return True
    except Exception as e:
        print(f"FAIL: {e}")
        return False
    finally:
        root.destroy()


if __name__ == "__main__":
    print("=" * 60)
    print("Feature #40: Success confirmation shown after release")
    print("=" * 60)

    tests = [
        test_1_success_dialog_structure,
        test_2_success_dialog_green_indicator,
        test_3_success_dialog_message,
        test_4_success_dialog_details,
        test_5_success_dialog_ok_button,
        test_6_port_release_shows_success,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"ERROR in {test.__name__}: {e}")
            failed += 1

    print("=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)

    if failed > 0:
        sys.exit(1)
