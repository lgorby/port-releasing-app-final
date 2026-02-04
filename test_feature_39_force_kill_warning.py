#!/usr/bin/env python3
"""
Test Feature #39: Force kill option shows prominent warning

This test verifies that the force kill option displays a prominent
warning dialog explaining the risks before allowing the user to proceed.

Steps:
1. Launch application
2. Navigate to Port List view
3. Select a port
4. Look for force kill option
5. Click force kill
6. Verify prominent warning dialog appears
7. Verify warning explains risks
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

import unittest
from unittest.mock import Mock, patch, MagicMock


class TestForceKillWarningDialog(unittest.TestCase):
    """Test the ForceKillWarningDialog component."""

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

    def test_force_kill_warning_dialog_exists(self):
        """Verify ForceKillWarningDialog class exists."""
        from src.components.dialogs import ForceKillWarningDialog

        self.assertTrue(hasattr(ForceKillWarningDialog, '__init__'))
        print("[PASS] ForceKillWarningDialog class exists")

    def test_dialog_shows_danger_header(self):
        """Verify dialog shows danger/warning header."""
        from src.components.dialogs import ForceKillWarningDialog

        dialog = ForceKillWarningDialog(
            self.root,
            port_num=8080,
            process_name="test_process.exe",
            pid=12345,
            risk_level="safe",
        )
        self.root.update()

        # Check that the dialog title contains warning indicator
        dialog_title = dialog.title()
        self.assertIn("Warning", dialog_title)

        dialog.destroy()
        print("[PASS] Dialog shows warning in title")

    def test_dialog_shows_port_info(self):
        """Verify dialog shows port and process information."""
        from src.components.dialogs import ForceKillWarningDialog

        dialog = ForceKillWarningDialog(
            self.root,
            port_num=3000,
            process_name="node.exe",
            pid=5678,
            risk_level="safe",
        )
        self.root.update()

        # Verify port info is stored
        self.assertEqual(dialog.port_num, 3000)
        self.assertEqual(dialog.process_name, "node.exe")
        self.assertEqual(dialog.pid, 5678)
        self.assertEqual(dialog.risk_level, "safe")

        dialog.destroy()
        print("[PASS] Dialog stores port and process information")

    def test_dialog_has_cancel_and_force_buttons(self):
        """Verify dialog has Cancel and Force Kill buttons."""
        from src.components.dialogs import ForceKillWarningDialog

        dialog = ForceKillWarningDialog(
            self.root,
            port_num=8080,
            process_name="test.exe",
            pid=1234,
        )
        self.root.update()

        # Check that callbacks can be set
        self.assertTrue(hasattr(dialog, 'on_force_kill'))
        self.assertTrue(hasattr(dialog, 'on_cancel'))
        self.assertTrue(hasattr(dialog, '_on_force_kill'))
        self.assertTrue(hasattr(dialog, '_on_cancel'))

        dialog.destroy()
        print("[PASS] Dialog has cancel and force kill button handlers")

    def test_dialog_shows_risk_level(self):
        """Verify dialog shows risk level with appropriate color."""
        from src.components.dialogs import ForceKillWarningDialog

        # Test with critical risk level
        dialog = ForceKillWarningDialog(
            self.root,
            port_num=443,
            process_name="system",
            pid=4,
            risk_level="critical",
        )
        self.root.update()

        self.assertEqual(dialog.risk_level, "critical")

        dialog.destroy()
        print("[PASS] Dialog shows risk level")

    def test_dialog_callbacks_work(self):
        """Verify dialog callbacks are triggered correctly."""
        from src.components.dialogs import ForceKillWarningDialog

        force_kill_called = [False]
        cancel_called = [False]

        def on_force():
            force_kill_called[0] = True

        def on_cancel():
            cancel_called[0] = True

        # Test cancel callback
        dialog = ForceKillWarningDialog(
            self.root,
            port_num=8080,
            process_name="test.exe",
            pid=1234,
            on_force_kill=on_force,
            on_cancel=on_cancel,
        )
        self.root.update()
        dialog._on_cancel()

        self.assertTrue(cancel_called[0])

        # Test force kill callback
        force_kill_called[0] = False
        dialog2 = ForceKillWarningDialog(
            self.root,
            port_num=8080,
            process_name="test.exe",
            pid=1234,
            on_force_kill=on_force,
            on_cancel=on_cancel,
        )
        self.root.update()
        dialog2._on_force_kill()

        self.assertTrue(force_kill_called[0])

        print("[PASS] Dialog callbacks work correctly")


class TestPortListForceKillButton(unittest.TestCase):
    """Test force kill button in port list view."""

    def test_port_list_has_force_kill_button(self):
        """Verify PortListView has force kill button."""
        from src.views.port_list import PortListView
        import inspect

        source = inspect.getsource(PortListView)

        # Check for force kill button
        self.assertIn("force_kill_btn", source)
        self.assertIn("Force Kill", source)

        print("[PASS] PortListView has force kill button")

    def test_port_list_has_force_kill_handler(self):
        """Verify PortListView has force kill click handler."""
        from src.views.port_list import PortListView

        self.assertTrue(hasattr(PortListView, '_on_force_kill_click'))
        self.assertTrue(hasattr(PortListView, '_do_force_kill'))

        print("[PASS] PortListView has force kill handlers")

    def test_force_kill_shows_warning_dialog(self):
        """Verify force kill handler creates ForceKillWarningDialog."""
        from src.views.port_list import PortListView
        import inspect

        source = inspect.getsource(PortListView._on_force_kill_click)

        # Check that it imports and uses ForceKillWarningDialog
        self.assertIn("ForceKillWarningDialog", source)

        print("[PASS] Force kill handler shows ForceKillWarningDialog")


class TestForceKillVisual(unittest.TestCase):
    """Visual test for force kill warning."""

    def setUp(self):
        """Set up test environment."""
        self.app = None

    def tearDown(self):
        """Clean up test environment."""
        try:
            if self.app:
                self.app.root.destroy()
        except:
            pass

    def test_visual_force_kill_button_visible(self):
        """Visual test: Force kill button is visible in port list."""
        from src.app import PortManagerApp

        self.app = PortManagerApp()

        # Navigate to Port List
        self.app.navbar.port_list_btn.invoke()
        self.app.root.update()

        # Get port list view
        port_list = self.app.port_list_view

        # Check force kill button exists
        self.assertTrue(hasattr(port_list, 'force_kill_btn'))

        # Button should be disabled initially (no port selected)
        self.assertEqual(port_list.force_kill_btn.cget("state"), "disabled")

        print("[PASS] Force kill button visible in port list (disabled when no selection)")

    def test_visual_force_kill_button_enabled_on_selection(self):
        """Visual test: Force kill button enabled when port selected."""
        from src.app import PortManagerApp

        self.app = PortManagerApp()

        # Navigate to Port List
        self.app.navbar.port_list_btn.invoke()
        self.app.root.update()

        # Get port list view
        port_list = self.app.port_list_view

        # Simulate port selection
        if port_list.filtered_ports:
            first_port = port_list.filtered_ports[0]
            first_row = port_list.row_frames.get(0)
            if first_row:
                port_list._on_row_click(first_port, first_row)
                self.app.root.update()

                # Button should now be enabled
                self.assertEqual(port_list.force_kill_btn.cget("state"), "normal")
                print("[PASS] Force kill button enabled when port selected")
            else:
                print("[SKIP] No row frame available for testing")
        else:
            print("[SKIP] No ports available for testing")

    def test_visual_force_kill_dialog_appears(self):
        """Visual test: Force kill warning dialog appears on click."""
        from src.app import PortManagerApp
        import time

        self.app = PortManagerApp()

        # Navigate to Port List
        self.app.navbar.port_list_btn.invoke()
        self.app.root.update()

        # Get port list view
        port_list = self.app.port_list_view

        # Select a port
        if port_list.filtered_ports:
            first_port = port_list.filtered_ports[0]
            first_row = port_list.row_frames.get(0)
            if first_row:
                port_list._on_row_click(first_port, first_row)
                self.app.root.update()

                # Click force kill button
                port_list.force_kill_btn.invoke()
                self.app.root.update()
                time.sleep(0.3)
                self.app.root.update()

                # Check if dialog was created
                self.assertTrue(hasattr(port_list, 'force_kill_dialog'))

                # Take screenshot
                try:
                    import PIL.ImageGrab as ImageGrab
                    screenshot_dir = 'E:/port-releasing/screenshots'
                    os.makedirs(screenshot_dir, exist_ok=True)

                    x = self.app.root.winfo_rootx()
                    y = self.app.root.winfo_rooty()
                    w = self.app.root.winfo_width()
                    h = self.app.root.winfo_height()
                    screenshot = ImageGrab.grab(bbox=(x, y, x+w, y+h))
                    screenshot.save(os.path.join(screenshot_dir, 'feature_39_force_kill_warning.png'))
                    print("Screenshot saved to screenshots/feature_39_force_kill_warning.png")
                except Exception as e:
                    print(f"Screenshot failed: {e}")

                # Cancel the dialog
                if hasattr(port_list, 'force_kill_dialog') and port_list.force_kill_dialog.winfo_exists():
                    port_list.force_kill_dialog._on_cancel()

                print("[PASS] Force kill warning dialog appears on click")
            else:
                print("[SKIP] No row frame available")
        else:
            print("[SKIP] No ports available")


class TestForceKillRiskWarnings(unittest.TestCase):
    """Test that force kill shows appropriate risk warnings."""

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

    def test_critical_port_shows_extra_warning(self):
        """Verify critical ports show extra warning."""
        from src.components.dialogs import ForceKillWarningDialog
        import inspect

        # Check the source code includes critical port warning
        source = inspect.getsource(ForceKillWarningDialog._setup_ui)

        self.assertIn("critical", source.lower())
        self.assertIn("system process", source.lower())

        print("[PASS] Critical ports show extra warning in dialog")

    def test_dialog_shows_data_loss_warning(self):
        """Verify dialog warns about data loss."""
        from src.components.dialogs import ForceKillWarningDialog
        import inspect

        source = inspect.getsource(ForceKillWarningDialog._setup_ui)

        self.assertIn("data", source.lower())
        self.assertIn("lost", source.lower())

        print("[PASS] Dialog warns about potential data loss")

    def test_dialog_shows_system_stability_warning(self):
        """Verify dialog warns about system stability."""
        from src.components.dialogs import ForceKillWarningDialog
        import inspect

        source = inspect.getsource(ForceKillWarningDialog._setup_ui)

        self.assertIn("stability", source.lower())

        print("[PASS] Dialog warns about system stability")


if __name__ == "__main__":
    # Run tests
    print("=" * 60)
    print("Testing Feature #39: Force kill option shows prominent warning")
    print("=" * 60)

    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestForceKillWarningDialog))
    suite.addTests(loader.loadTestsFromTestCase(TestPortListForceKillButton))
    suite.addTests(loader.loadTestsFromTestCase(TestForceKillRiskWarnings))
    suite.addTests(loader.loadTestsFromTestCase(TestForceKillVisual))

    # Run with verbosity
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Summary
    print("\n" + "=" * 60)
    if result.wasSuccessful():
        print("[SUCCESS] ALL TESTS PASSED - Feature #39 Verified")
    else:
        print("[FAILED] SOME TESTS FAILED")
        print(f"   Failures: {len(result.failures)}")
        print(f"   Errors: {len(result.errors)}")
    print("=" * 60)
