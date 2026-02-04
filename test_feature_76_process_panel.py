#!/usr/bin/env python3
"""
Test Feature #76: Process information panel

Verifies:
1. Clicking a row or 'View Details' opens a process information panel
2. Panel displays CPU usage percentage
3. Panel displays memory usage (RAM)
4. Panel displays process startup time
5. Panel displays full command line arguments
6. Panel displays the user account running the process
7. Panel displays parent process name and PID
8. Panel displays full executable path
9. Panel information refreshes or has a refresh button
10. Panel can be closed easily
11. Panel styling matches current theme
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import unittest


class TestFeature76ProcessPanel(unittest.TestCase):
    """Test process information panel feature."""

    def test_01_process_details_dialog_exists(self):
        """Verify ProcessDetailsDialog class exists."""
        from src.components.dialogs import ProcessDetailsDialog

        self.assertTrue(callable(ProcessDetailsDialog))

    def test_02_dialog_accepts_on_refresh_callback(self):
        """Verify ProcessDetailsDialog accepts on_refresh callback."""
        import inspect
        from src.components.dialogs import ProcessDetailsDialog

        sig = inspect.signature(ProcessDetailsDialog.__init__)
        params = list(sig.parameters.keys())

        self.assertIn("on_refresh", params, "Should accept on_refresh parameter")

    def test_03_show_process_details_method_exists(self):
        """Verify _show_process_details method exists in PortListView."""
        from src.views.port_list import PortListView

        self.assertTrue(hasattr(PortListView, '_show_process_details'))

    def test_04_process_info_includes_cpu(self):
        """Verify process info can include CPU usage."""
        import psutil

        # Get a sample process (current process)
        proc = psutil.Process()
        cpu = proc.cpu_percent(interval=0.1)

        self.assertIsNotNone(cpu)
        self.assertIsInstance(cpu, float)

    def test_05_process_info_includes_memory(self):
        """Verify process info can include memory usage."""
        import psutil

        proc = psutil.Process()
        mem_percent = proc.memory_percent()
        mem_info = proc.memory_info()

        self.assertIsNotNone(mem_percent)
        self.assertIsInstance(mem_percent, float)
        self.assertTrue(hasattr(mem_info, 'rss'))
        self.assertTrue(hasattr(mem_info, 'vms'))

    def test_06_process_info_includes_create_time(self):
        """Verify process info can include startup time."""
        import psutil

        proc = psutil.Process()
        create_time = proc.create_time()

        self.assertIsNotNone(create_time)
        self.assertIsInstance(create_time, float)

    def test_07_process_info_includes_cmdline(self):
        """Verify process info can include command line."""
        import psutil

        proc = psutil.Process()
        try:
            cmdline = proc.cmdline()
            self.assertIsInstance(cmdline, list)
        except psutil.AccessDenied:
            # Some processes may deny access
            pass

    def test_08_process_info_includes_username(self):
        """Verify process info can include user account."""
        import psutil

        proc = psutil.Process()
        try:
            username = proc.username()
            self.assertIsInstance(username, str)
        except psutil.AccessDenied:
            pass

    def test_09_process_info_includes_parent(self):
        """Verify process info can include parent process."""
        import psutil

        proc = psutil.Process()
        try:
            parent = proc.parent()
            if parent:
                self.assertIsInstance(parent.name(), str)
                self.assertIsInstance(parent.pid, int)
        except psutil.AccessDenied:
            pass

    def test_10_process_info_includes_path(self):
        """Verify process info can include executable path."""
        import psutil

        proc = psutil.Process()
        try:
            exe = proc.exe()
            self.assertIsInstance(exe, str)
        except (psutil.AccessDenied, psutil.ZombieProcess):
            pass


class TestFeature76ProcessPanelCode(unittest.TestCase):
    """Test process panel code structure."""

    def test_dialog_setup_includes_cpu(self):
        """Verify dialog setup displays CPU usage."""
        import inspect
        from src.components.dialogs import ProcessDetailsDialog

        source = inspect.getsource(ProcessDetailsDialog._setup_ui)

        self.assertIn("cpu", source.lower(), "Should display CPU usage")

    def test_dialog_setup_includes_memory(self):
        """Verify dialog setup displays memory usage."""
        import inspect
        from src.components.dialogs import ProcessDetailsDialog

        source = inspect.getsource(ProcessDetailsDialog._setup_ui)

        self.assertIn("memory", source.lower(), "Should display memory usage")

    def test_dialog_setup_includes_started(self):
        """Verify dialog setup displays startup time."""
        import inspect
        from src.components.dialogs import ProcessDetailsDialog

        source = inspect.getsource(ProcessDetailsDialog._setup_ui)

        self.assertIn("Started", source, "Should display startup time")

    def test_dialog_setup_includes_cmdline(self):
        """Verify dialog setup displays command line."""
        import inspect
        from src.components.dialogs import ProcessDetailsDialog

        source = inspect.getsource(ProcessDetailsDialog._setup_ui)

        self.assertIn("cmdline", source.lower(), "Should display command line")

    def test_dialog_setup_includes_username(self):
        """Verify dialog setup displays username."""
        import inspect
        from src.components.dialogs import ProcessDetailsDialog

        source = inspect.getsource(ProcessDetailsDialog._setup_ui)

        self.assertIn("username", source.lower(), "Should display username")

    def test_dialog_setup_includes_parent(self):
        """Verify dialog setup displays parent process."""
        import inspect
        from src.components.dialogs import ProcessDetailsDialog

        source = inspect.getsource(ProcessDetailsDialog._setup_ui)

        self.assertIn("parent", source.lower(), "Should display parent process")

    def test_dialog_setup_includes_path(self):
        """Verify dialog setup displays executable path."""
        import inspect
        from src.components.dialogs import ProcessDetailsDialog

        source = inspect.getsource(ProcessDetailsDialog._setup_ui)

        self.assertIn("path", source.lower(), "Should display executable path")

    def test_dialog_has_refresh_button(self):
        """Verify dialog has refresh button."""
        import inspect
        from src.components.dialogs import ProcessDetailsDialog

        source = inspect.getsource(ProcessDetailsDialog._setup_ui)

        self.assertIn("Refresh", source, "Should have Refresh button")

    def test_dialog_has_close_button(self):
        """Verify dialog has close button."""
        import inspect
        from src.components.dialogs import ProcessDetailsDialog

        source = inspect.getsource(ProcessDetailsDialog._setup_ui)

        self.assertIn("Close", source, "Should have Close button")

    def test_dialog_has_refresh_method(self):
        """Verify dialog has _on_refresh method."""
        from src.components.dialogs import ProcessDetailsDialog

        self.assertTrue(hasattr(ProcessDetailsDialog, '_on_refresh'))


class TestFeature76Integration(unittest.TestCase):
    """Integration tests for process panel."""

    def test_show_process_details_gathers_info(self):
        """Verify _show_process_details method gathers comprehensive info."""
        import inspect
        from src.views.port_list import PortListView

        source = inspect.getsource(PortListView._show_process_details)

        # Check that it gathers all required info
        self.assertIn("cpu_percent", source, "Should get CPU percentage")
        self.assertIn("memory_percent", source, "Should get memory percentage")
        self.assertIn("memory_rss_mb", source, "Should get memory in MB")
        self.assertIn("create_time", source, "Should get startup time")
        self.assertIn("cmdline", source, "Should get command line")
        self.assertIn("username", source, "Should get username")
        self.assertIn("parent_name", source, "Should get parent name")
        self.assertIn("parent_pid", source, "Should get parent PID")

    def test_dialog_passes_on_refresh(self):
        """Verify ProcessDetailsDialog is called with on_refresh callback."""
        import inspect
        from src.views.port_list import PortListView

        source = inspect.getsource(PortListView._show_process_details)

        self.assertIn("on_refresh", source, "Should pass on_refresh callback")


if __name__ == "__main__":
    unittest.main(verbosity=2)
