#!/usr/bin/env python3
"""
Test Feature #43: Post-release verification check runs

Verifies that after releasing a port, the application:
1. Performs a verification scan to confirm process is terminated
2. Only shows success if port is truly released
3. Shows warning if verification fails
4. Port list updates to remove released port
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from unittest.mock import patch, MagicMock


def test_1_verify_release_method_exists():
    """Test that PortReleaser has verify_release method."""
    from src.services.port_releaser import PortReleaser

    releaser = PortReleaser()

    # Verify the method exists
    assert hasattr(releaser, 'verify_release'), "PortReleaser should have verify_release method"
    assert callable(releaser.verify_release), "verify_release should be callable"

    print("PASS: PortReleaser has verify_release method")
    return True


def test_2_verify_release_returns_bool():
    """Test that verify_release returns a boolean."""
    from src.services.port_releaser import PortReleaser

    releaser = PortReleaser()

    # Test with a PID that definitely doesn't exist (very large number)
    result = releaser.verify_release(999999999)

    assert isinstance(result, bool), f"verify_release should return bool, got {type(result)}"
    assert result is True, "Non-existent PID should return True (process not running)"

    print("PASS: verify_release returns boolean correctly")
    return True


def test_3_do_release_calls_verify():
    """Test that _do_release calls verify_release after successful release."""
    from src.views.port_list import PortListView
    from src.services.port_scanner import PortScanner
    from src.services.classifier import PortClassifier

    # Create mocks
    mock_scanner = MagicMock(spec=PortScanner)
    mock_scanner.scan_with_error.return_value = ([
        {"port": 8080, "protocol": "TCP", "process": "test.exe", "pid": 1234}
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
        view.selected_port = {"port": 8080, "protocol": "TCP", "process": "test.exe", "pid": 1234}

        # Mock releaser with success
        with patch('src.services.port_releaser.PortReleaser') as MockReleaser:
            mock_releaser = MagicMock()
            mock_releaser.release.return_value = (True, "Success", ["taskkill /PID 1234"])
            mock_releaser.verify_release.return_value = True
            MockReleaser.return_value = mock_releaser

            # Suppress dialogs
            with patch('src.components.dialogs.SuccessDialog'):
                view._do_release()

            # Verify verify_release was called
            mock_releaser.verify_release.assert_called_once_with(1234)

        print("PASS: _do_release calls verify_release after successful release")
        return True
    except Exception as e:
        print(f"FAIL: {e}")
        return False
    finally:
        root.destroy()


def test_4_success_shown_when_verified():
    """Test that SuccessDialog is shown when verification passes."""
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
            mock_releaser.release.return_value = (True, "Success", ["cmd"])
            mock_releaser.verify_release.return_value = True  # Verification passes
            MockReleaser.return_value = mock_releaser

            with patch('src.components.dialogs.SuccessDialog') as MockSuccess:
                with patch('src.components.dialogs.WarningDialog') as MockWarning:
                    view._do_release()

                    # SuccessDialog should be called
                    assert MockSuccess.called, "SuccessDialog should be shown when verification passes"
                    # WarningDialog should NOT be called
                    assert not MockWarning.called, "WarningDialog should not be shown when verification passes"

        print("PASS: SuccessDialog shown when verification passes")
        return True
    except Exception as e:
        print(f"FAIL: {e}")
        return False
    finally:
        root.destroy()


def test_5_warning_shown_when_verification_fails():
    """Test that WarningDialog is shown when verification fails."""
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
            mock_releaser.release.return_value = (True, "Success", ["cmd"])
            mock_releaser.verify_release.return_value = False  # Verification fails
            MockReleaser.return_value = mock_releaser

            with patch('src.components.dialogs.SuccessDialog') as MockSuccess:
                with patch('src.components.dialogs.WarningDialog') as MockWarning:
                    view._do_release()

                    # WarningDialog should be called
                    assert MockWarning.called, "WarningDialog should be shown when verification fails"
                    # SuccessDialog should NOT be called
                    assert not MockSuccess.called, "SuccessDialog should not be shown when verification fails"

        print("PASS: WarningDialog shown when verification fails")
        return True
    except Exception as e:
        print(f"FAIL: {e}")
        return False
    finally:
        root.destroy()


def test_6_refresh_called_after_release():
    """Test that refresh is called to update port list after release."""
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

        # Reset scan call count
        mock_scanner.scan_with_error.reset_mock()

        with patch('src.services.port_releaser.PortReleaser') as MockReleaser:
            mock_releaser = MagicMock()
            mock_releaser.release.return_value = (True, "Success", ["cmd"])
            mock_releaser.verify_release.return_value = True
            MockReleaser.return_value = mock_releaser

            with patch('src.components.dialogs.SuccessDialog'):
                view._do_release()

            # Refresh should call scan_with_error
            assert mock_scanner.scan_with_error.called, "Port scanner should be called to refresh list"

        print("PASS: Refresh called to update port list after release")
        return True
    except Exception as e:
        print(f"FAIL: {e}")
        return False
    finally:
        root.destroy()


def test_7_success_message_includes_verified():
    """Test that success message indicates verification was performed."""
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
            mock_releaser.release.return_value = (True, "Success", ["cmd"])
            mock_releaser.verify_release.return_value = True
            MockReleaser.return_value = mock_releaser

            with patch('src.components.dialogs.SuccessDialog') as MockSuccess:
                view._do_release()

                # Check that "verified" is mentioned in the details
                call_kwargs = MockSuccess.call_args[1]
                details = call_kwargs.get('details', '')
                assert 'verified' in details.lower(), f"Success details should mention verification, got: {details}"

        print("PASS: Success message indicates verification was performed")
        return True
    except Exception as e:
        print(f"FAIL: {e}")
        return False
    finally:
        root.destroy()


if __name__ == "__main__":
    print("=" * 60)
    print("Feature #43: Post-release verification check runs")
    print("=" * 60)

    tests = [
        test_1_verify_release_method_exists,
        test_2_verify_release_returns_bool,
        test_3_do_release_calls_verify,
        test_4_success_shown_when_verified,
        test_5_warning_shown_when_verification_fails,
        test_6_refresh_called_after_release,
        test_7_success_message_includes_verified,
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
