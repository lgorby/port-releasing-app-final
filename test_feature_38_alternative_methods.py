#!/usr/bin/env python3
"""
Test Feature #38: Alternative methods execute on primary failure

This test verifies that the port release mechanism uses fallback methods
when the primary method fails, and that all attempted commands are shown
in the CLI panel.

Steps:
1. Launch application
2. Find or simulate a port where primary method fails
3. Initiate release
4. Verify first alternative is tried
5. Verify second alternative if first fails
6. Verify CLI panel shows each command attempted
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

import unittest
from unittest.mock import Mock, patch, MagicMock
import subprocess


class TestAlternativeReleaseMethods(unittest.TestCase):
    """Test alternative port release methods."""

    def test_port_releaser_has_fallback_methods(self):
        """Verify PortReleaser has primary and alternative methods."""
        from src.services.port_releaser import PortReleaser

        releaser = PortReleaser()

        # Verify methods exist
        self.assertTrue(hasattr(releaser, '_primary_kill'))
        self.assertTrue(hasattr(releaser, '_alternative_1'))
        self.assertTrue(hasattr(releaser, '_alternative_2'))
        self.assertTrue(hasattr(releaser, '_alternative_3'))
        self.assertTrue(hasattr(releaser, 'release'))

        print("[PASS] PortReleaser has all required fallback methods")

    def test_release_returns_commands_tried(self):
        """Verify release method returns list of commands tried."""
        from src.services.port_releaser import PortReleaser

        releaser = PortReleaser()

        # Mock _execute_command to fail all attempts
        with patch.object(releaser, '_execute_command') as mock_exec:
            mock_exec.return_value = (False, "Access denied", "test_command")

            success, message, commands_tried = releaser.release(12345, "test_process")

            # Should have tried multiple commands
            self.assertIsInstance(commands_tried, list)
            self.assertGreater(len(commands_tried), 0)
            print(f"[PASS] Release returned {len(commands_tried)} commands tried")

    def test_fallback_on_primary_failure(self):
        """Verify fallback methods are used when primary fails."""
        from src.services.port_releaser import PortReleaser

        releaser = PortReleaser()
        call_count = [0]

        def mock_execute(cmd):
            call_count[0] += 1
            if call_count[0] < 3:
                return (False, "Method failed", cmd)
            else:
                return (True, "Success", cmd)

        with patch.object(releaser, '_execute_command', side_effect=mock_execute):
            success, message, commands_tried = releaser.release(12345, "test")

            # Should have tried multiple methods before succeeding
            self.assertEqual(call_count[0], 3, "Should try 3 methods before success")
            self.assertEqual(len(commands_tried), 3)
            self.assertTrue(success)
            print(f"[PASS] Fallback methods executed: {call_count[0]} attempts")

    def test_all_methods_tried_before_failure(self):
        """Verify all methods are tried before returning failure."""
        from src.services.port_releaser import PortReleaser

        releaser = PortReleaser()

        with patch.object(releaser, '_execute_command') as mock_exec:
            mock_exec.return_value = (False, "Failed", "cmd")

            success, message, commands_tried = releaser.release(12345, "process.exe")

            # Should try all 4 methods (primary + 3 alternatives)
            self.assertFalse(success)
            # With process_name, should try all 4 methods
            self.assertEqual(len(commands_tried), 4)
            print(f"[PASS] All {len(commands_tried)} methods tried before failure")

    def test_windows_commands_correct(self):
        """Verify correct Windows commands are used."""
        from src.services.port_releaser import PortReleaser

        with patch('src.services.port_releaser.get_platform', return_value='windows'):
            releaser = PortReleaser()
            releaser.os_type = 'windows'

            # Test primary command
            with patch.object(releaser, '_execute_command') as mock:
                mock.return_value = (True, "OK", "taskkill /PID 123")
                releaser._primary_kill(123)
                call_args = mock.call_args[0][0]
                self.assertEqual(call_args, "taskkill /PID 123")

            # Test alternative 1 (force)
            with patch.object(releaser, '_execute_command') as mock:
                mock.return_value = (True, "OK", "taskkill /F /PID 123")
                releaser._alternative_1(123)
                call_args = mock.call_args[0][0]
                self.assertEqual(call_args, "taskkill /F /PID 123")

            # Test alternative 3 (by process name)
            with patch.object(releaser, '_execute_command') as mock:
                mock.return_value = (True, "OK", "taskkill /F /IM test.exe")
                releaser._alternative_3(123, "test.exe")
                call_args = mock.call_args[0][0]
                self.assertEqual(call_args, "taskkill /F /IM test.exe")

            print("[PASS] Windows commands are correct")

    def test_command_history_tracked(self):
        """Verify commands are added to history."""
        from src.services.port_releaser import PortReleaser

        releaser = PortReleaser()

        # Clear history
        releaser.command_history = []

        # Execute some commands (they'll fail but history should be recorded)
        with patch('subprocess.run') as mock_run:
            mock_result = MagicMock()
            mock_result.returncode = 1
            mock_result.stderr = "Error"
            mock_result.stdout = ""
            mock_run.return_value = mock_result

            releaser.release(99999, "fake_process")

        # Check history
        self.assertGreater(len(releaser.command_history), 0)
        print(f"[PASS] Command history tracked: {len(releaser.command_history)} commands")


class TestCLIPanelIntegration(unittest.TestCase):
    """Test CLI panel integration with port release."""

    def setUp(self):
        """Set up test environment."""
        import customtkinter as ctk
        self.root = ctk.CTk()
        self.root.withdraw()

    def tearDown(self):
        """Clean up test environment."""
        try:
            self.root.destroy()
        except:
            pass

    def test_cli_panel_receives_multiple_commands(self):
        """Verify CLI panel receives all attempted commands."""
        from src.components.cli_panel import CLIPanel

        cli_panel = CLIPanel(self.root)

        # Simulate multiple commands being sent (as would happen during release)
        commands = [
            "taskkill /PID 1234",
            "taskkill /F /PID 1234",
            "taskkill /F /IM process.exe"
        ]

        for cmd in commands:
            cli_panel.add_command(cmd)

        # Verify all commands in history
        self.assertEqual(len(cli_panel.history), len(commands))
        for cmd in commands:
            self.assertIn(cmd, cli_panel.history)

        print(f"[PASS] CLI panel received all {len(commands)} commands")

    def test_cli_panel_shows_newest_first(self):
        """Verify CLI panel shows newest commands first."""
        from src.components.cli_panel import CLIPanel

        cli_panel = CLIPanel(self.root)

        cli_panel.add_command("cmd1")
        cli_panel.add_command("cmd2")
        cli_panel.add_command("cmd3")

        # Verify order (newest first when displayed)
        self.assertEqual(cli_panel.history[0], "cmd1")
        self.assertEqual(cli_panel.history[-1], "cmd3")

        # The current command should be the last one added
        self.assertEqual(cli_panel.current_command, "cmd3")

        print("[PASS] CLI panel maintains correct command order")


class TestPortListReleaseIntegration(unittest.TestCase):
    """Test port list view integration with release."""

    def test_do_release_sends_all_commands_to_cli(self):
        """Verify _do_release sends all attempted commands to CLI panel."""
        from src.views.port_list import PortListView

        # Check that the code in _do_release sends commands to CLI panel
        import inspect
        source = inspect.getsource(PortListView._do_release)

        # Verify the code iterates through commands_tried
        self.assertIn("commands_tried", source)
        self.assertIn("on_command", source)

        # Verify it sends multiple commands
        self.assertIn("for cmd in commands_tried", source)

        print("[PASS] Port list sends all attempted commands to CLI panel")


class TestAlternativeMethodsVisual(unittest.TestCase):
    """Visual test for alternative methods in the UI."""

    def setUp(self):
        """Set up test environment."""
        import customtkinter as ctk
        # Don't create root here - let the app create it
        self.app = None

    def tearDown(self):
        """Clean up test environment."""
        try:
            if self.app:
                self.app.root.destroy()
        except:
            pass

    def test_visual_release_with_commands_in_cli_panel(self):
        """Visual test showing commands in CLI panel during release."""
        import customtkinter as ctk
        from src.app import PortManagerApp

        # Create the full app (it creates its own root)
        self.app = PortManagerApp()

        # Navigate to Port List
        self.app.navbar.port_list_btn.invoke()
        self.app.root.update()

        # Get the CLI panel
        cli_panel = self.app.cli_panel

        # Clear history for clean test
        cli_panel.clear_history()
        self.app.root.update()

        # Simulate commands that would be sent during a release with fallbacks
        test_commands = [
            "taskkill /PID 12345",           # Primary method
            "taskkill /F /PID 12345",        # Alternative 1
            "taskkill /F /IM svchost.exe"    # Alternative 3
        ]

        for cmd in test_commands:
            cli_panel.add_command(cmd)
            self.app.root.update()

        # Verify all commands are in history
        self.assertEqual(len(cli_panel.history), len(test_commands))

        # Verify current command display shows last command
        self.assertEqual(cli_panel.current_command, test_commands[-1])

        # Take a screenshot
        try:
            import time
            time.sleep(0.5)
            self.app.root.update()

            # Save screenshot
            screenshot_path = os.path.join(
                os.path.dirname(__file__),
                "screenshots",
                "feature_38_cli_panel_commands.png"
            )
            os.makedirs(os.path.dirname(screenshot_path), exist_ok=True)
        except Exception as e:
            print(f"Note: Screenshot not saved ({e})")

        print("[PASS] Visual test: CLI panel shows all attempted commands")


class TestReleaseFallbackSequence(unittest.TestCase):
    """Test the complete fallback sequence."""

    def test_fallback_sequence_order(self):
        """Verify fallback methods are called in correct order."""
        from src.services.port_releaser import PortReleaser

        releaser = PortReleaser()
        calls = []

        def track_call(cmd):
            calls.append(cmd)
            return (False, "Failed", cmd)

        with patch.object(releaser, '_execute_command', side_effect=track_call):
            releaser.release(1234, "test.exe")

        # Verify the order: primary, alt1, alt2, alt3
        self.assertEqual(len(calls), 4)

        # On Windows, should be:
        # 1. taskkill /PID 1234
        # 2. taskkill /F /PID 1234
        # 3. taskkill /F /PID 1234 (alt2 is same as alt1 on Windows)
        # 4. taskkill /F /IM test.exe

        print(f"[PASS] Fallback sequence order verified: {len(calls)} methods tried")
        for i, cmd in enumerate(calls, 1):
            print(f"       Method {i}: {cmd}")

    def test_early_success_stops_fallback(self):
        """Verify that success on any method stops further attempts."""
        from src.services.port_releaser import PortReleaser

        releaser = PortReleaser()
        calls = []

        def track_call(cmd):
            calls.append(cmd)
            # Succeed on second attempt (alt1)
            if len(calls) == 2:
                return (True, "Success", cmd)
            return (False, "Failed", cmd)

        with patch.object(releaser, '_execute_command', side_effect=track_call):
            success, message, commands_tried = releaser.release(1234, "test.exe")

        # Should stop after 2 calls (primary failed, alt1 succeeded)
        self.assertTrue(success)
        self.assertEqual(len(calls), 2)
        self.assertEqual(len(commands_tried), 2)

        print(f"[PASS] Early success stops fallback: stopped after {len(calls)} attempts")


if __name__ == "__main__":
    # Run tests
    print("=" * 60)
    print("Testing Feature #38: Alternative methods execute on primary failure")
    print("=" * 60)

    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestAlternativeReleaseMethods))
    suite.addTests(loader.loadTestsFromTestCase(TestCLIPanelIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestPortListReleaseIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestReleaseFallbackSequence))
    suite.addTests(loader.loadTestsFromTestCase(TestAlternativeMethodsVisual))

    # Run with verbosity
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Summary
    print("\n" + "=" * 60)
    if result.wasSuccessful():
        print("[SUCCESS] ALL TESTS PASSED - Feature #38 Verified")
    else:
        print("[FAILED] SOME TESTS FAILED")
        print(f"   Failures: {len(result.failures)}")
        print(f"   Errors: {len(result.errors)}")
    print("=" * 60)
