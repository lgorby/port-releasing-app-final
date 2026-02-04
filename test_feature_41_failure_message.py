#!/usr/bin/env python3
"""
Test Feature #41: Failure message shown with explanation

Verifies that when a port release fails:
1. A failure message appears
2. The message explains why it failed
3. Suggestions for resolution are provided
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from unittest.mock import patch, MagicMock


def test_1_error_dialog_exists():
    """Test that ErrorDialog class exists and has required parameters."""
    from src.components.dialogs import ErrorDialog

    # Verify it's a class
    assert isinstance(ErrorDialog, type), "ErrorDialog should be a class"
    assert issubclass(ErrorDialog, ctk.CTkToplevel), "ErrorDialog should inherit from CTkToplevel"

    # Check parameters
    import inspect
    params = inspect.signature(ErrorDialog.__init__).parameters

    assert 'message' in params, "ErrorDialog should accept 'message' parameter"
    assert 'error_details' in params, "ErrorDialog should accept 'error_details' parameter"
    assert 'on_retry' in params, "ErrorDialog should accept 'on_retry' parameter"

    print("PASS: ErrorDialog class exists with required parameters")
    return True


def test_2_error_dialog_displays_correctly():
    """Test that ErrorDialog displays error message and details."""
    from src.components.dialogs import ErrorDialog

    root = ctk.CTk()
    root.withdraw()

    try:
        dialog = ErrorDialog(
            root,
            title="Release Failed",
            message="Failed to release port 8080.",
            error_details="Permission denied. Try running as administrator.",
        )

        # Find ERROR indicator
        error_found = False
        message_found = False
        details_found = False

        def find_elements(widget):
            nonlocal error_found, message_found, details_found
            if isinstance(widget, ctk.CTkLabel):
                text = str(widget.cget("text"))
                if "ERROR" in text.upper():
                    error_found = True
                if "8080" in text:
                    message_found = True
                if "Permission" in text or "administrator" in text:
                    details_found = True

            for child in widget.winfo_children():
                find_elements(child)

        find_elements(dialog)

        assert error_found, "Dialog should show ERROR indicator"
        assert message_found, "Dialog should show error message with port number"
        assert details_found, "Dialog should show error details"

        dialog.destroy()
        print("PASS: ErrorDialog displays message and details correctly")
        return True
    except Exception as e:
        print(f"FAIL: {e}")
        return False
    finally:
        root.destroy()


def test_3_error_dialog_has_retry_button():
    """Test that ErrorDialog has a retry button when on_retry is provided."""
    from src.components.dialogs import ErrorDialog

    root = ctk.CTk()
    root.withdraw()

    try:
        retry_callback = MagicMock()
        dialog = ErrorDialog(
            root,
            message="Test error",
            on_retry=retry_callback,
        )

        # Find retry button
        retry_found = False

        def find_elements(widget):
            nonlocal retry_found
            if isinstance(widget, ctk.CTkButton):
                text = str(widget.cget("text")).lower()
                if "retry" in text:
                    retry_found = True

            for child in widget.winfo_children():
                find_elements(child)

        find_elements(dialog)

        assert retry_found, "Dialog should have Retry button"

        dialog.destroy()
        print("PASS: ErrorDialog has Retry button")
        return True
    except Exception as e:
        print(f"FAIL: {e}")
        return False
    finally:
        root.destroy()


def test_4_release_failure_shows_error():
    """Test that release failure shows ErrorDialog with details."""
    from src.views.port_list import PortListView
    from src.services.port_scanner import PortScanner
    from src.services.classifier import PortClassifier

    mock_scanner = MagicMock(spec=PortScanner)
    mock_scanner.scan_with_error.return_value = ([], None)

    mock_classifier = MagicMock(spec=PortClassifier)
    mock_classifier.classify.return_value = "safe"
    mock_classifier.get_recommendation.return_value = {"text": "Safe"}
    mock_classifier.get_description.return_value = None

    root = ctk.CTk()
    root.withdraw()

    try:
        view = PortListView(root, mock_scanner, mock_classifier)
        view.selected_port = {"port": 8080, "protocol": "TCP", "process": "test.exe", "pid": 1234}

        with patch('src.services.port_releaser.PortReleaser') as MockReleaser:
            mock_releaser = MagicMock()
            mock_releaser.release.return_value = (False, "Access denied", ["taskkill /PID 1234"])
            MockReleaser.return_value = mock_releaser

            with patch('src.components.dialogs.ErrorDialog') as MockError:
                view._do_release()

                # ErrorDialog should be called
                assert MockError.called, "ErrorDialog should be shown on failure"

                # Check the parameters
                call_kwargs = MockError.call_args[1]
                message = call_kwargs.get('message', '')
                details = call_kwargs.get('error_details', '')

                assert '8080' in message, f"Message should mention port, got: {message}"
                assert 'test.exe' in message or '1234' in message, f"Message should mention process/PID, got: {message}"
                assert 'Access denied' in details or 'Error' in details, f"Details should include error reason, got: {details}"

        print("PASS: Release failure shows ErrorDialog with context")
        return True
    except Exception as e:
        print(f"FAIL: {e}")
        return False
    finally:
        root.destroy()


def test_5_failure_includes_suggestions():
    """Test that failure message includes suggestions for resolution."""
    from src.views.port_list import PortListView
    from src.services.port_scanner import PortScanner
    from src.services.classifier import PortClassifier

    mock_scanner = MagicMock(spec=PortScanner)
    mock_scanner.scan_with_error.return_value = ([], None)

    mock_classifier = MagicMock(spec=PortClassifier)
    mock_classifier.classify.return_value = "safe"
    mock_classifier.get_recommendation.return_value = {"text": "Safe"}
    mock_classifier.get_description.return_value = None

    root = ctk.CTk()
    root.withdraw()

    try:
        view = PortListView(root, mock_scanner, mock_classifier)
        view.selected_port = {"port": 8080, "protocol": "TCP", "process": "test.exe", "pid": 1234}

        with patch('src.services.port_releaser.PortReleaser') as MockReleaser:
            mock_releaser = MagicMock()
            # Permission denied error
            mock_releaser.release.return_value = (False, "Access denied", ["taskkill /PID 1234"])
            MockReleaser.return_value = mock_releaser

            with patch('src.components.dialogs.ErrorDialog') as MockError:
                view._do_release()

                call_kwargs = MockError.call_args[1]
                details = call_kwargs.get('error_details', '')

                # Should include suggestion about administrator
                assert 'Suggestion' in details or 'Administrator' in details or 'administrator' in details.lower(), \
                    f"Details should include suggestion, got: {details}"

        print("PASS: Failure message includes suggestions")
        return True
    except Exception as e:
        print(f"FAIL: {e}")
        return False
    finally:
        root.destroy()


def test_6_get_failure_suggestions_method():
    """Test the _get_failure_suggestions method with different errors."""
    from src.views.port_list import PortListView
    from src.services.port_scanner import PortScanner
    from src.services.classifier import PortClassifier

    mock_scanner = MagicMock(spec=PortScanner)
    mock_scanner.scan_with_error.return_value = ([], None)

    mock_classifier = MagicMock(spec=PortClassifier)
    mock_classifier.classify.return_value = "safe"
    mock_classifier.get_recommendation.return_value = {"text": "Safe"}
    mock_classifier.get_description.return_value = None

    root = ctk.CTk()
    root.withdraw()

    try:
        view = PortListView(root, mock_scanner, mock_classifier)

        # Test permission denied
        suggestion = view._get_failure_suggestions("Access denied", 8080, "test.exe")
        assert "Administrator" in suggestion, f"Permission error should suggest Administrator, got: {suggestion}"

        # Test not found
        suggestion = view._get_failure_suggestions("Process not found", 8080, "test.exe")
        assert "refresh" in suggestion.lower(), f"Not found error should suggest refresh, got: {suggestion}"

        # Test timeout
        suggestion = view._get_failure_suggestions("Command timeout", 8080, "test.exe")
        assert "force" in suggestion.lower(), f"Timeout error should suggest force kill, got: {suggestion}"

        # Test system port
        suggestion = view._get_failure_suggestions("Some error", 80, "httpd")
        assert "system" in suggestion.lower() or "privileges" in suggestion.lower(), \
            f"System port error should mention privileges, got: {suggestion}"

        print("PASS: _get_failure_suggestions returns appropriate suggestions")
        return True
    except Exception as e:
        print(f"FAIL: {e}")
        return False
    finally:
        root.destroy()


def test_7_error_dialog_red_indicator():
    """Test that ErrorDialog has red ERROR indicator."""
    from src.components.dialogs import ErrorDialog

    root = ctk.CTk()
    root.withdraw()

    try:
        dialog = ErrorDialog(root, message="Test error")

        # Find ERROR label with red color
        red_error_found = False

        def find_elements(widget):
            nonlocal red_error_found
            if isinstance(widget, ctk.CTkLabel):
                text = str(widget.cget("text"))
                if "ERROR" in text.upper():
                    color = widget.cget("text_color")
                    if color == "#F44336":  # Red from design system
                        red_error_found = True

            for child in widget.winfo_children():
                find_elements(child)

        find_elements(dialog)

        assert red_error_found, "Dialog should have red ERROR indicator"

        dialog.destroy()
        print("PASS: ErrorDialog has red ERROR indicator")
        return True
    except Exception as e:
        print(f"FAIL: {e}")
        return False
    finally:
        root.destroy()


if __name__ == "__main__":
    print("=" * 60)
    print("Feature #41: Failure message shown with explanation")
    print("=" * 60)

    tests = [
        test_1_error_dialog_exists,
        test_2_error_dialog_displays_correctly,
        test_3_error_dialog_has_retry_button,
        test_4_release_failure_shows_error,
        test_5_failure_includes_suggestions,
        test_6_get_failure_suggestions_method,
        test_7_error_dialog_red_indicator,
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
