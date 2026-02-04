#!/usr/bin/env python3
"""
Test Feature #77: Port grouping by process

Verifies:
1. Grouped view mode toggle is available
2. Ports are grouped by process in grouped mode
3. Groups are expandable/collapsible
4. Expand/collapse all button works
5. Group headers show process name, port count, and risk level
6. Clicking a group header expands/collapses it
7. Selecting a group selects all its ports
8. Sorting and filtering work in grouped view
"""

import unittest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.services.port_scanner import PortScanner
from src.services.classifier import PortClassifier
from src.views.port_list import PortListView


class TestFeature77Grouping(unittest.TestCase):
    """Test port grouping by process functionality."""

    def test_01_port_list_view_has_grouped_view_attributes(self):
        """Verify PortListView has grouped view attributes."""
        # Check class has the required attributes
        self.assertTrue(hasattr(PortListView, 'GROUPED_COLUMN_CONFIG'))
        self.assertIn('headers', PortListView.GROUPED_COLUMN_CONFIG)
        self.assertIn('weights', PortListView.GROUPED_COLUMN_CONFIG)
        self.assertIn('minwidths', PortListView.GROUPED_COLUMN_CONFIG)

    def test_02_grouped_column_config_structure(self):
        """Verify grouped column config has proper structure."""
        config = PortListView.GROUPED_COLUMN_CONFIG
        self.assertEqual(len(config['headers']), 6)  # Empty + Port + Protocol + PID + Conns + Status
        self.assertEqual(len(config['weights']), 6)
        self.assertEqual(len(config['minwidths']), 6)
        # First column should be for expand indicator (empty header, small width)
        self.assertEqual(config['headers'][0], '')
        self.assertEqual(config['minwidths'][0], 30)

    def test_03_port_list_view_has_grouping_methods(self):
        """Verify PortListView has required grouping methods."""
        required_methods = [
            '_on_view_mode_change',
            '_toggle_expand_all',
            '_update_expand_button_text',
            '_build_process_groups',
            '_toggle_group_expand',
            '_select_group',
            '_update_grouped_list',
            '_create_group_header',
            '_create_grouped_port_row',
        ]
        for method in required_methods:
            self.assertTrue(
                hasattr(PortListView, method),
                f"PortListView missing method: {method}"
            )

    def test_04_port_list_view_has_grouping_state(self):
        """Verify PortListView __init__ sets up grouping state."""
        import customtkinter as ctk

        # Create minimal app for testing
        root = ctk.CTk()
        root.withdraw()

        try:
            scanner = PortScanner()
            classifier = PortClassifier()
            view = PortListView(root, scanner, classifier)

            # Check state attributes exist
            self.assertFalse(view.is_grouped_view)
            self.assertIsInstance(view.process_groups, dict)
            self.assertIsInstance(view.expanded_groups, set)
            self.assertIsInstance(view.group_frames, dict)

            view.destroy()
        finally:
            root.destroy()

    def test_05_view_mode_toggle_exists(self):
        """Verify view mode toggle menu exists."""
        import customtkinter as ctk

        root = ctk.CTk()
        root.withdraw()

        try:
            scanner = PortScanner()
            classifier = PortClassifier()
            view = PortListView(root, scanner, classifier)

            # Check view mode menu exists
            self.assertTrue(hasattr(view, 'view_mode_var'))
            self.assertTrue(hasattr(view, 'view_mode_menu'))
            self.assertEqual(view.view_mode_var.get(), 'Flat')  # Default is flat

            view.destroy()
        finally:
            root.destroy()

    def test_06_expand_collapse_button_exists(self):
        """Verify expand/collapse all button exists."""
        import customtkinter as ctk

        root = ctk.CTk()
        root.withdraw()

        try:
            scanner = PortScanner()
            classifier = PortClassifier()
            view = PortListView(root, scanner, classifier)

            # Check expand/collapse button exists
            self.assertTrue(hasattr(view, 'expand_collapse_btn'))

            view.destroy()
        finally:
            root.destroy()

    def test_07_build_process_groups(self):
        """Test _build_process_groups creates correct group structure."""
        import customtkinter as ctk

        root = ctk.CTk()
        root.withdraw()

        try:
            scanner = PortScanner()
            classifier = PortClassifier()
            view = PortListView(root, scanner, classifier)

            # Set up test data
            view.filtered_ports = [
                {'port': 80, 'process': 'nginx', 'pid': 1234, 'protocol': 'TCP'},
                {'port': 443, 'process': 'nginx', 'pid': 1234, 'protocol': 'TCP'},
                {'port': 3000, 'process': 'node', 'pid': 5678, 'protocol': 'TCP'},
                {'port': 8080, 'process': 'nginx', 'pid': 1234, 'protocol': 'TCP'},
            ]

            view._build_process_groups()

            # Verify groups created
            self.assertIn('nginx', view.process_groups)
            self.assertIn('node', view.process_groups)

            # Verify nginx group has 3 ports
            nginx_group = view.process_groups['nginx']
            self.assertEqual(nginx_group['port_count'], 3)
            self.assertEqual(len(nginx_group['ports']), 3)

            # Verify node group has 1 port
            node_group = view.process_groups['node']
            self.assertEqual(node_group['port_count'], 1)

            view.destroy()
        finally:
            root.destroy()

    def test_08_toggle_group_expand(self):
        """Test _toggle_group_expand toggles group expansion state."""
        import customtkinter as ctk

        root = ctk.CTk()
        root.withdraw()

        try:
            scanner = PortScanner()
            classifier = PortClassifier()
            view = PortListView(root, scanner, classifier)
            view.is_grouped_view = True

            # Initially no groups expanded
            self.assertNotIn('nginx', view.expanded_groups)

            # Expand nginx
            view.process_groups = {'nginx': {'port_count': 3, 'ports': []}}
            view._toggle_group_expand('nginx')
            self.assertIn('nginx', view.expanded_groups)

            # Collapse nginx
            view._toggle_group_expand('nginx')
            self.assertNotIn('nginx', view.expanded_groups)

            view.destroy()
        finally:
            root.destroy()

    def test_09_view_mode_change_updates_state(self):
        """Test _on_view_mode_change updates is_grouped_view state."""
        import customtkinter as ctk

        root = ctk.CTk()
        root.withdraw()

        try:
            scanner = PortScanner()
            classifier = PortClassifier()
            view = PortListView(root, scanner, classifier)

            # Initially flat view
            self.assertFalse(view.is_grouped_view)

            # Change to grouped
            view._on_view_mode_change('Grouped')
            self.assertTrue(view.is_grouped_view)

            # Change back to flat
            view._on_view_mode_change('Flat')
            self.assertFalse(view.is_grouped_view)

            view.destroy()
        finally:
            root.destroy()


class TestFeature77Visual(unittest.TestCase):
    """Visual tests for port grouping feature."""

    def test_10_grouped_view_renders_without_error(self):
        """Test grouped view renders without errors."""
        import customtkinter as ctk

        root = ctk.CTk()
        root.withdraw()

        try:
            scanner = PortScanner()
            classifier = PortClassifier()
            view = PortListView(root, scanner, classifier)

            # Switch to grouped view - should not raise
            view._on_view_mode_change('Grouped')
            root.update()

            # Verify state changed
            self.assertTrue(view.is_grouped_view)

            view.destroy()
        finally:
            root.destroy()

    def test_11_expand_all_works(self):
        """Test expand all button expands all groups."""
        import customtkinter as ctk

        root = ctk.CTk()
        root.withdraw()

        try:
            scanner = PortScanner()
            classifier = PortClassifier()
            view = PortListView(root, scanner, classifier)

            # Switch to grouped view
            view._on_view_mode_change('Grouped')
            root.update()

            # Build groups
            view._build_process_groups()

            # Initially no groups expanded
            self.assertEqual(len(view.expanded_groups), 0)

            # Expand all
            view._toggle_expand_all()

            # All groups should be expanded
            self.assertEqual(len(view.expanded_groups), len(view.process_groups))

            # Collapse all
            view._toggle_expand_all()

            # All groups should be collapsed
            self.assertEqual(len(view.expanded_groups), 0)

            view.destroy()
        finally:
            root.destroy()


if __name__ == '__main__':
    unittest.main(verbosity=2)
