#!/usr/bin/env python3
"""
Visual test for Feature #77: Port grouping by process

Takes screenshots to verify the grouped view functionality.
"""

import unittest
import time
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class TestFeature77Visual(unittest.TestCase):
    """Visual tests for port grouping feature."""

    @classmethod
    def setUpClass(cls):
        """Set up test fixtures."""
        import customtkinter as ctk
        from src.app import PortManagerApp

        cls.app = PortManagerApp()
        cls.app.root.geometry("1200x800")
        cls.app.root.update()
        time.sleep(0.5)

    @classmethod
    def tearDownClass(cls):
        """Clean up after tests."""
        try:
            cls.app.root.destroy()
        except Exception:
            pass

    def _take_screenshot(self, name: str):
        """Take a screenshot of the app."""
        import pyautogui

        # Get window position
        x = self.app.root.winfo_rootx()
        y = self.app.root.winfo_rooty()
        width = self.app.root.winfo_width()
        height = self.app.root.winfo_height()

        # Capture screenshot
        screenshot = pyautogui.screenshot(region=(x, y, width, height))

        # Save to screenshots directory
        screenshots_dir = os.path.join(os.path.dirname(__file__), 'screenshots')
        os.makedirs(screenshots_dir, exist_ok=True)
        filepath = os.path.join(screenshots_dir, f'{name}.png')
        screenshot.save(filepath)
        return filepath

    def test_01_navigate_to_port_list(self):
        """Navigate to the port list view."""
        # Navigate to Port List view
        self.app.show_port_list()
        self.app.root.update()
        time.sleep(0.5)

        # Verify we're on port list view
        self.assertIsNotNone(self.app.current_view)

    def test_02_flat_view_initial(self):
        """Take screenshot of flat view (initial state)."""
        self.app.root.update()
        time.sleep(0.3)
        path = self._take_screenshot('feature_77_flat_view')
        self.assertTrue(os.path.exists(path))

    def test_03_switch_to_grouped_view(self):
        """Switch to grouped view and take screenshot."""
        # Find and switch the view mode
        view = self.app.port_list_view
        if hasattr(view, 'view_mode_var'):
            view.view_mode_var.set('Grouped')
            view._on_view_mode_change('Grouped')
            self.app.root.update()
            time.sleep(0.5)

            # Verify we're in grouped view
            self.assertTrue(view.is_grouped_view)

            path = self._take_screenshot('feature_77_grouped_view')
            self.assertTrue(os.path.exists(path))

    def test_04_expand_groups(self):
        """Expand some groups and take screenshot."""
        view = self.app.port_list_view
        if hasattr(view, 'process_groups') and view.process_groups:
            # Expand first few groups
            groups = list(view.process_groups.keys())[:3]
            for group_name in groups:
                if group_name not in view.expanded_groups:
                    view._toggle_group_expand(group_name)

            self.app.root.update()
            time.sleep(0.3)

            path = self._take_screenshot('feature_77_groups_expanded')
            self.assertTrue(os.path.exists(path))

    def test_05_expand_all(self):
        """Click expand all and take screenshot."""
        view = self.app.port_list_view
        if hasattr(view, 'expand_collapse_btn'):
            # Expand all
            view._toggle_expand_all()
            self.app.root.update()
            time.sleep(0.3)

            path = self._take_screenshot('feature_77_all_expanded')
            self.assertTrue(os.path.exists(path))

    def test_06_collapse_all(self):
        """Click collapse all and take screenshot."""
        view = self.app.port_list_view
        if hasattr(view, 'expand_collapse_btn'):
            # Collapse all (toggle again)
            view._toggle_expand_all()
            self.app.root.update()
            time.sleep(0.3)

            path = self._take_screenshot('feature_77_all_collapsed')
            self.assertTrue(os.path.exists(path))

    def test_07_select_group(self):
        """Select a process group and take screenshot."""
        view = self.app.port_list_view
        if hasattr(view, 'process_groups') and view.process_groups:
            # Find a group with multiple ports
            for group_name, group_data in view.process_groups.items():
                if group_data['port_count'] > 1:
                    # Expand the group first
                    if group_name not in view.expanded_groups:
                        view._toggle_group_expand(group_name)
                        self.app.root.update()
                        time.sleep(0.2)

                    # Select the group
                    view._select_group(group_name)
                    self.app.root.update()
                    time.sleep(0.3)

                    # Verify selection
                    self.assertTrue(len(view.selected_indices) > 0)

                    path = self._take_screenshot('feature_77_group_selected')
                    self.assertTrue(os.path.exists(path))
                    break

    def test_08_switch_back_to_flat_view(self):
        """Switch back to flat view and take screenshot."""
        view = self.app.port_list_view
        if hasattr(view, 'view_mode_var'):
            view.view_mode_var.set('Flat')
            view._on_view_mode_change('Flat')
            self.app.root.update()
            time.sleep(0.5)

            # Verify we're back in flat view
            self.assertFalse(view.is_grouped_view)

            path = self._take_screenshot('feature_77_back_to_flat')
            self.assertTrue(os.path.exists(path))


if __name__ == '__main__':
    unittest.main(verbosity=2)
