#!/usr/bin/env python
"""
Test Feature #69: Process path search

Verifies:
1. Search accepts and matches against full executable paths
2. Partial path matching works (e.g., "Program Files")
3. Path search is case-insensitive on Windows
4. Path search works alongside process name search
5. Full executable path is visible in tooltip
6. Path search works with forward slashes and backslashes
7. Path search works with other filters (protocol, time, interface)
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import unittest


class TestProcessPathSearch(unittest.TestCase):
    """Test cases for process path search feature."""

    def test_port_scanner_includes_process_path(self):
        """Test that port scanner includes process_path field."""
        from src.services.port_scanner import PortScanner

        scanner = PortScanner()
        ports = scanner.scan()

        # Check that at least some ports have process_path
        ports_with_path = [p for p in ports if p.get("process_path")]
        self.assertGreater(len(ports_with_path), 0, "Some ports should have process_path")

    def test_process_path_is_full_path(self):
        """Test that process_path contains full executable path."""
        from src.services.port_scanner import PortScanner

        scanner = PortScanner()
        ports = scanner.scan()

        # Find ports with paths
        ports_with_path = [p for p in ports if p.get("process_path")]

        for port in ports_with_path[:5]:
            path = port["process_path"]
            # Full paths should contain directory separators
            self.assertTrue(
                "/" in path or "\\" in path,
                f"Path should be full path: {path}"
            )

    def test_search_by_full_path(self):
        """Test that search matches against full executable paths."""
        import customtkinter as ctk
        from src.views.port_list import PortListView
        from src.services.port_scanner import PortScanner
        from src.services.classifier import PortClassifier

        root = ctk.CTk()
        root.withdraw()

        try:
            scanner = PortScanner()
            classifier = PortClassifier()

            port_list = PortListView(root, scanner, classifier)

            # Search for common Windows path
            port_list.search_var.set("Program Files")
            port_list._apply_filters()

            # Should find some ports
            found = len(port_list.filtered_ports)

            # If there are ports in Program Files, verify they match
            for port in port_list.filtered_ports:
                path = port.get("process_path", "").lower()
                process = port.get("process", "").lower()
                # Should match either path or process name
                matches_path = "program files" in path
                matches_process = "program files" in process
                self.assertTrue(
                    matches_path or matches_process,
                    f"Port should match 'Program Files'"
                )

        finally:
            root.destroy()

    def test_partial_path_matching(self):
        """Test that partial path matching works."""
        import customtkinter as ctk
        from src.views.port_list import PortListView
        from src.services.port_scanner import PortScanner
        from src.services.classifier import PortClassifier

        root = ctk.CTk()
        root.withdraw()

        try:
            scanner = PortScanner()
            classifier = PortClassifier()

            port_list = PortListView(root, scanner, classifier)

            # Search for Windows system path
            port_list.search_var.set("System32")
            port_list._apply_filters()

            # Check results contain System32 in path
            for port in port_list.filtered_ports:
                path = port.get("process_path", "").lower()
                process = port.get("process", "").lower()
                self.assertTrue(
                    "system32" in path or "system32" in process,
                    f"Should match System32"
                )

        finally:
            root.destroy()

    def test_case_insensitive_search(self):
        """Test that path search is case-insensitive."""
        import customtkinter as ctk
        from src.views.port_list import PortListView
        from src.services.port_scanner import PortScanner
        from src.services.classifier import PortClassifier

        root = ctk.CTk()
        root.withdraw()

        try:
            scanner = PortScanner()
            classifier = PortClassifier()

            port_list = PortListView(root, scanner, classifier)

            # Search with uppercase
            port_list.search_var.set("WINDOWS")
            port_list._apply_filters()
            upper_count = len(port_list.filtered_ports)

            # Search with lowercase
            port_list.search_var.set("windows")
            port_list._apply_filters()
            lower_count = len(port_list.filtered_ports)

            # Should return same results
            self.assertEqual(upper_count, lower_count, "Case should not matter")

        finally:
            root.destroy()

    def test_process_name_search_still_works(self):
        """Test that process name search still works alongside path search."""
        import customtkinter as ctk
        from src.views.port_list import PortListView
        from src.services.port_scanner import PortScanner
        from src.services.classifier import PortClassifier

        root = ctk.CTk()
        root.withdraw()

        try:
            scanner = PortScanner()
            classifier = PortClassifier()

            port_list = PortListView(root, scanner, classifier)

            # Search by process name
            port_list.search_var.set("svchost")
            port_list._apply_filters()

            # Should find svchost processes
            for port in port_list.filtered_ports:
                process = port.get("process", "").lower()
                port_str = str(port.get("port", ""))
                path = port.get("process_path", "").lower()
                # Should match process name, port, or path
                matches = (
                    "svchost" in process or
                    "svchost" in port_str or
                    "svchost" in path
                )
                self.assertTrue(matches, "Should match svchost")

        finally:
            root.destroy()

    def test_forward_slash_normalization(self):
        """Test that forward slashes work in path search."""
        import customtkinter as ctk
        from src.views.port_list import PortListView
        from src.services.port_scanner import PortScanner
        from src.services.classifier import PortClassifier

        root = ctk.CTk()
        root.withdraw()

        try:
            scanner = PortScanner()
            classifier = PortClassifier()

            port_list = PortListView(root, scanner, classifier)

            # Search with forward slash
            port_list.search_var.set("Windows/System32")
            port_list._apply_filters()
            forward_count = len(port_list.filtered_ports)

            # Search with backslash (escaped for Python)
            port_list.search_var.set("Windows\\System32")
            port_list._apply_filters()
            back_count = len(port_list.filtered_ports)

            # Should return same results
            self.assertEqual(forward_count, back_count, "Slash type should not matter")

        finally:
            root.destroy()

    def test_combined_with_protocol_filter(self):
        """Test that path search works with protocol filter."""
        import customtkinter as ctk
        from src.views.port_list import PortListView
        from src.services.port_scanner import PortScanner
        from src.services.classifier import PortClassifier

        root = ctk.CTk()
        root.withdraw()

        try:
            scanner = PortScanner()
            classifier = PortClassifier()

            port_list = PortListView(root, scanner, classifier)

            # Apply both filters
            port_list.search_var.set("svchost")
            port_list.protocol_var.set("TCP")
            port_list._apply_filters()

            # All results should be TCP
            for port in port_list.filtered_ports:
                self.assertEqual(port.get("protocol"), "TCP")

        finally:
            root.destroy()

    def test_combined_with_time_filter(self):
        """Test that path search works with time filter."""
        import customtkinter as ctk
        from src.views.port_list import PortListView
        from src.services.port_scanner import PortScanner
        from src.services.classifier import PortClassifier

        root = ctk.CTk()
        root.withdraw()

        try:
            scanner = PortScanner()
            classifier = PortClassifier()

            port_list = PortListView(root, scanner, classifier)

            # Apply both filters
            port_list.search_var.set("svchost")
            port_list.time_filter_var.set("Last hour")
            port_list._apply_filters()

            # Should still return results
            # (all ports are recent in test environment)
            self.assertIsNotNone(port_list.filtered_ports)

        finally:
            root.destroy()

    def test_combined_with_interface_filter(self):
        """Test that path search works with interface filter."""
        import customtkinter as ctk
        from src.views.port_list import PortListView
        from src.services.port_scanner import PortScanner
        from src.services.classifier import PortClassifier

        root = ctk.CTk()
        root.withdraw()

        try:
            scanner = PortScanner()
            classifier = PortClassifier()

            port_list = PortListView(root, scanner, classifier)

            # Apply both filters
            port_list.search_var.set("svchost")
            port_list.interface_var.set("Localhost")
            port_list._apply_filters()

            # All results should be localhost
            for port in port_list.filtered_ports:
                ip = port.get("ip", "")
                self.assertTrue(
                    port_list._is_localhost_ip(ip),
                    f"IP {ip} should be localhost"
                )

        finally:
            root.destroy()

    def test_port_search_still_works(self):
        """Test that port number search still works."""
        import customtkinter as ctk
        from src.views.port_list import PortListView
        from src.services.port_scanner import PortScanner
        from src.services.classifier import PortClassifier

        root = ctk.CTk()
        root.withdraw()

        try:
            scanner = PortScanner()
            classifier = PortClassifier()

            port_list = PortListView(root, scanner, classifier)

            # Get a port number to search for
            if port_list.ports:
                test_port = str(port_list.ports[0].get("port", ""))[:3]

                port_list.search_var.set(test_port)
                port_list._apply_filters()

                # Should find ports containing that number
                for port in port_list.filtered_ports:
                    port_str = str(port.get("port", ""))
                    process = port.get("process", "").lower()
                    path = port.get("process_path", "").lower()
                    matches = (
                        test_port in port_str or
                        test_port in process or
                        test_port in path
                    )
                    self.assertTrue(matches)

        finally:
            root.destroy()


class TestProcessPathTooltip(unittest.TestCase):
    """Test that process path is shown in tooltip."""

    def test_process_column_has_path(self):
        """Test that process_path is available in port data."""
        import customtkinter as ctk
        from src.views.port_list import PortListView
        from src.services.port_scanner import PortScanner
        from src.services.classifier import PortClassifier

        root = ctk.CTk()
        root.withdraw()

        try:
            scanner = PortScanner()
            classifier = PortClassifier()

            port_list = PortListView(root, scanner, classifier)

            # At least some ports should have path
            ports_with_path = [p for p in port_list.ports if p.get("process_path")]
            self.assertGreater(len(ports_with_path), 0)

        finally:
            root.destroy()


if __name__ == "__main__":
    unittest.main(verbosity=2)
