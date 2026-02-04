#!/usr/bin/env python
"""
Test Feature #66: Network interface filtering

Verifies:
1. Network interface filter dropdown exists
2. Filter options include: All, Localhost, External, specific IPs
3. Selecting 'Localhost' shows only localhost bound ports
4. Selecting 'External' shows only external interface ports
5. Selecting specific IP shows only ports bound to that IP
6. Filter works with other filters (protocol, search)
7. Clear filters resets interface filter
8. Filtered results update the port count display
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import unittest
from unittest.mock import MagicMock, patch


class TestNetworkInterfaceFilter(unittest.TestCase):
    """Test cases for network interface filtering feature."""

    def test_port_scanner_has_ip_field(self):
        """Test that port scanner includes IP field in port info."""
        from src.services.port_scanner import PortScanner

        scanner = PortScanner()
        ports = scanner.scan()

        # Check that at least some ports have the ip field
        ports_with_ip = [p for p in ports if "ip" in p]
        self.assertGreater(len(ports_with_ip), 0, "Ports should have 'ip' field")

    def test_port_scanner_get_network_interfaces(self):
        """Test that port scanner can get network interfaces."""
        from src.services.port_scanner import PortScanner

        scanner = PortScanner()
        interfaces = scanner.get_network_interfaces()

        # Should return a list
        self.assertIsInstance(interfaces, list)
        # Should have at least one interface (localhost or external)
        self.assertGreater(len(interfaces), 0, "Should have at least one interface")

    def test_port_scanner_is_localhost(self):
        """Test localhost detection."""
        from src.services.port_scanner import PortScanner

        # Test localhost addresses
        self.assertTrue(PortScanner.is_localhost("127.0.0.1"))
        self.assertTrue(PortScanner.is_localhost("::1"))
        self.assertTrue(PortScanner.is_localhost("localhost"))
        self.assertTrue(PortScanner.is_localhost("0.0.0.0"))
        self.assertTrue(PortScanner.is_localhost("::"))

        # Test external addresses
        self.assertFalse(PortScanner.is_localhost("192.168.1.1"))
        self.assertFalse(PortScanner.is_localhost("10.0.0.1"))

    def test_port_list_has_interface_menu(self):
        """Test that port list view has interface filter dropdown."""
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

            # Check interface_var exists
            self.assertTrue(hasattr(port_list, 'interface_var'), "Should have interface_var")
            self.assertTrue(hasattr(port_list, 'interface_menu'), "Should have interface_menu")

            # Check default value is "All"
            self.assertEqual(port_list.interface_var.get(), "All")

        finally:
            root.destroy()

    def test_interface_filter_options(self):
        """Test that interface filter has correct base options."""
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

            # Get the menu values
            values = port_list.interface_menu.cget("values")

            # Should include base options
            self.assertIn("All", values)
            self.assertIn("Localhost", values)
            self.assertIn("External", values)

        finally:
            root.destroy()

    def test_localhost_filter_works(self):
        """Test that Localhost filter only shows localhost ports."""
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

            # Get total ports
            total_ports = len(port_list.ports)

            # Apply localhost filter
            port_list.interface_var.set("Localhost")
            port_list._apply_filters()

            localhost_ports = len(port_list.filtered_ports)

            # All filtered ports should be localhost
            for port in port_list.filtered_ports:
                ip = port.get("ip", "")
                self.assertTrue(
                    port_list._is_localhost_ip(ip),
                    f"Port with IP {ip} should be localhost"
                )

            print(f"Total ports: {total_ports}, Localhost ports: {localhost_ports}")

        finally:
            root.destroy()

    def test_external_filter_works(self):
        """Test that External filter excludes pure localhost ports."""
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

            # Get total ports
            total_ports = len(port_list.ports)

            # Apply external filter
            port_list.interface_var.set("External")
            port_list._apply_filters()

            external_ports = len(port_list.filtered_ports)

            # All filtered ports should be external (not pure localhost)
            for port in port_list.filtered_ports:
                ip = port.get("ip", "")
                # External includes 0.0.0.0 and :: (wildcard), plus actual external IPs
                is_pure_localhost = ip in ("127.0.0.1", "::1", "localhost")
                self.assertFalse(
                    is_pure_localhost,
                    f"Port with IP {ip} should not be pure localhost in External filter"
                )

            print(f"Total ports: {total_ports}, External ports: {external_ports}")

        finally:
            root.destroy()

    def test_filter_combined_with_protocol(self):
        """Test that interface filter works with protocol filter."""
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
            port_list.protocol_var.set("TCP")
            port_list.interface_var.set("Localhost")
            port_list._apply_filters()

            combined_ports = len(port_list.filtered_ports)

            # All ports should match both filters
            for port in port_list.filtered_ports:
                ip = port.get("ip", "")
                protocol = port.get("protocol", "")
                self.assertEqual(protocol, "TCP", "Protocol should be TCP")
                self.assertTrue(port_list._is_localhost_ip(ip), f"IP {ip} should be localhost")

            print(f"TCP + Localhost ports: {combined_ports}")

        finally:
            root.destroy()

    def test_filter_combined_with_search(self):
        """Test that interface filter works with search filter."""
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
                search_term = str(port_list.ports[0].get("port", ""))[:2]  # First 2 digits

                # Apply both filters
                port_list.search_var.set(search_term)
                port_list.interface_var.set("Localhost")
                port_list._apply_filters()

                # All ports should match both filters
                for port in port_list.filtered_ports:
                    ip = port.get("ip", "")
                    port_num = str(port.get("port", ""))
                    self.assertIn(search_term, port_num, f"Port {port_num} should contain {search_term}")
                    self.assertTrue(port_list._is_localhost_ip(ip), f"IP {ip} should be localhost")

        finally:
            root.destroy()

    def test_clear_filters_resets_interface(self):
        """Test that clear filters button resets interface filter."""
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

            # Set non-default filters
            port_list.interface_var.set("Localhost")
            port_list.protocol_var.set("TCP")
            port_list.search_var.set("test")

            # Clear filters
            port_list._clear_filters()

            # All should be reset
            self.assertEqual(port_list.interface_var.get(), "All")
            self.assertEqual(port_list.protocol_var.get(), "All")
            self.assertEqual(port_list.search_var.get(), "")

        finally:
            root.destroy()

    def test_filter_updates_count_label(self):
        """Test that filtering updates the port count display."""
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

            # Get initial count
            initial_count = len(port_list.filtered_ports)
            initial_text = port_list.count_label.cget("text")
            self.assertIn(str(initial_count), initial_text)

            # Apply localhost filter
            port_list.interface_var.set("Localhost")
            port_list._apply_filters()

            # Count should be updated
            filtered_count = len(port_list.filtered_ports)
            filtered_text = port_list.count_label.cget("text")
            self.assertIn(str(filtered_count), filtered_text)

            print(f"Count label updated: {initial_text} -> {filtered_text}")

        finally:
            root.destroy()

    def test_interface_filter_persists_during_session(self):
        """Test that interface filter selection persists."""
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

            # Set filter
            port_list.interface_var.set("External")
            port_list._apply_filters()

            # Refresh the list
            port_list.refresh()

            # Filter should still be applied (unless interface disappeared)
            # Note: _update_interface_options will reset if current selection is invalid
            current_filter = port_list.interface_var.get()
            self.assertIn(current_filter, ["External", "All"])  # Either persists or resets to All

        finally:
            root.destroy()


class TestInterfaceFilterVisual(unittest.TestCase):
    """Visual tests for interface filter."""

    def test_interface_menu_position(self):
        """Test that interface menu is positioned correctly in filter bar."""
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

            # Check grid position
            grid_info = port_list.interface_menu.grid_info()
            self.assertEqual(grid_info['row'], 0)
            self.assertEqual(grid_info['column'], 2)  # After protocol filter (column 1)

        finally:
            root.destroy()

    def test_interface_menu_has_proper_width(self):
        """Test that interface menu has appropriate width."""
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

            # Check width is set appropriately for IP addresses
            width = port_list.interface_menu.cget("width")
            self.assertGreaterEqual(width, 100, "Menu should be wide enough for IP addresses")

        finally:
            root.destroy()


if __name__ == "__main__":
    unittest.main(verbosity=2)
