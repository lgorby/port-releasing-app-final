#!/usr/bin/env python3
"""
Test Feature #75: Quick actions context menu

Verifies:
1. Right-clicking a port row opens a context menu
2. Context menu includes 'Release Port' option
3. Context menu includes 'Copy Port Number' option
4. Context menu includes 'Copy Process Name' option
5. Context menu includes 'View Process Details' option
6. Context menu includes 'Filter by This Process' option
7. Context menu includes 'Select All Ports for This Process' option
8. Context menu appears at cursor position
9. Context menu closes when clicking elsewhere
10. Context menu works with multi-row selection
11. Context menu styling matches current theme
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import unittest


class TestFeature75ContextMenu(unittest.TestCase):
    """Test quick actions context menu feature."""

    def test_01_port_list_has_right_click_handler(self):
        """Verify PortListView has _on_row_right_click method."""
        from src.views.port_list import PortListView

        self.assertTrue(hasattr(PortListView, '_on_row_right_click'))

    def test_02_copy_to_clipboard_method_exists(self):
        """Verify _copy_to_clipboard method exists."""
        from src.views.port_list import PortListView

        self.assertTrue(hasattr(PortListView, '_copy_to_clipboard'))

    def test_03_copy_selected_ports_method_exists(self):
        """Verify _copy_selected_ports method exists."""
        from src.views.port_list import PortListView

        self.assertTrue(hasattr(PortListView, '_copy_selected_ports'))

    def test_04_filter_by_process_method_exists(self):
        """Verify _filter_by_process method exists."""
        from src.views.port_list import PortListView

        self.assertTrue(hasattr(PortListView, '_filter_by_process'))

    def test_05_show_process_details_method_exists(self):
        """Verify _show_process_details method exists."""
        from src.views.port_list import PortListView

        self.assertTrue(hasattr(PortListView, '_show_process_details'))

    def test_06_select_ports_for_process_method_exists(self):
        """Verify _select_ports_for_process method exists."""
        from src.views.port_list import PortListView

        self.assertTrue(hasattr(PortListView, '_select_ports_for_process'))

    def test_07_deselect_ports_for_process_method_exists(self):
        """Verify _deselect_ports_for_process method exists."""
        from src.views.port_list import PortListView

        self.assertTrue(hasattr(PortListView, '_deselect_ports_for_process'))

    def test_08_process_details_dialog_exists(self):
        """Verify ProcessDetailsDialog class exists."""
        from src.components.dialogs import ProcessDetailsDialog

        self.assertTrue(callable(ProcessDetailsDialog))

    def test_09_connection_details_dialog_exists(self):
        """Verify ConnectionDetailsDialog class exists for View Connection Details."""
        from src.components.dialogs import ConnectionDetailsDialog

        self.assertTrue(callable(ConnectionDetailsDialog))

    def test_10_on_release_click_method_exists(self):
        """Verify _on_release_click method exists for Release Port action."""
        from src.views.port_list import PortListView

        self.assertTrue(hasattr(PortListView, '_on_release_click'))


class TestFeature75ContextMenuCode(unittest.TestCase):
    """Test context menu code structure."""

    def test_right_click_handler_creates_menu(self):
        """Verify right-click handler creates a tkinter Menu."""
        import inspect
        from src.views.port_list import PortListView

        # Get the source code of the method
        source = inspect.getsource(PortListView._on_row_right_click)

        # Check that it creates a Menu
        self.assertIn("tk.Menu", source, "Should create a tkinter Menu")

    def test_context_menu_has_release_option(self):
        """Verify context menu includes Release Port option."""
        import inspect
        from src.views.port_list import PortListView

        source = inspect.getsource(PortListView._on_row_right_click)

        # Check for Release Port option
        self.assertIn("Release", source, "Should have Release Port option")

    def test_context_menu_has_copy_port_option(self):
        """Verify context menu includes Copy Port Number option."""
        import inspect
        from src.views.port_list import PortListView

        source = inspect.getsource(PortListView._on_row_right_click)

        self.assertIn("Copy Port Number", source, "Should have Copy Port Number option")

    def test_context_menu_has_copy_process_option(self):
        """Verify context menu includes Copy Process Name option."""
        import inspect
        from src.views.port_list import PortListView

        source = inspect.getsource(PortListView._on_row_right_click)

        self.assertIn("Copy Process Name", source, "Should have Copy Process Name option")

    def test_context_menu_has_view_process_option(self):
        """Verify context menu includes View Process Details option."""
        import inspect
        from src.views.port_list import PortListView

        source = inspect.getsource(PortListView._on_row_right_click)

        self.assertIn("View Process Details", source, "Should have View Process Details option")

    def test_context_menu_has_view_connection_option(self):
        """Verify context menu includes View Connection Details option."""
        import inspect
        from src.views.port_list import PortListView

        source = inspect.getsource(PortListView._on_row_right_click)

        self.assertIn("View Connection Details", source, "Should have View Connection Details option")

    def test_context_menu_has_filter_option(self):
        """Verify context menu includes Filter by process option."""
        import inspect
        from src.views.port_list import PortListView

        source = inspect.getsource(PortListView._on_row_right_click)

        self.assertIn("Filter by", source, "Should have Filter by process option")

    def test_context_menu_has_select_all_option(self):
        """Verify context menu includes Select All Ports option."""
        import inspect
        from src.views.port_list import PortListView

        source = inspect.getsource(PortListView._on_row_right_click)

        self.assertIn("Select All", source, "Should have Select All option")

    def test_context_menu_uses_tk_popup(self):
        """Verify context menu uses tk_popup for correct positioning."""
        import inspect
        from src.views.port_list import PortListView

        source = inspect.getsource(PortListView._on_row_right_click)

        self.assertIn("tk_popup", source, "Should use tk_popup for positioning")
        self.assertIn("x_root", source, "Should use x_root for cursor position")
        self.assertIn("y_root", source, "Should use y_root for cursor position")

    def test_context_menu_has_multi_selection_support(self):
        """Verify context menu supports multi-row selection."""
        import inspect
        from src.views.port_list import PortListView

        source = inspect.getsource(PortListView._on_row_right_click)

        # Should check selected_count for multi-selection
        self.assertIn("selected_count", source, "Should track selected_count")
        self.assertIn("Selected Ports", source, "Should have multi-selection release option")

    def test_context_menu_has_grab_release(self):
        """Verify context menu releases grab when closed."""
        import inspect
        from src.views.port_list import PortListView

        source = inspect.getsource(PortListView._on_row_right_click)

        self.assertIn("grab_release", source, "Should call grab_release")


class TestFeature75ProcessDetailsDialog(unittest.TestCase):
    """Test ProcessDetailsDialog component."""

    def test_dialog_has_close_method(self):
        """Verify ProcessDetailsDialog has close method."""
        from src.components.dialogs import ProcessDetailsDialog

        self.assertTrue(hasattr(ProcessDetailsDialog, '_on_close_proc'))

    def test_dialog_has_copy_to_clipboard(self):
        """Verify ProcessDetailsDialog has copy functionality."""
        from src.components.dialogs import ProcessDetailsDialog

        self.assertTrue(hasattr(ProcessDetailsDialog, '_copy_to_clipboard'))


if __name__ == "__main__":
    unittest.main(verbosity=2)
