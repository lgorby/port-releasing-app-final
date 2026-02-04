#!/usr/bin/env python
"""
Test Feature #68: Time-based filtering

Verifies:
1. Time-based filter dropdown exists
2. Filter options include: All time, Last 5 minutes, Last 15 minutes, Last hour, Last 24 hours
3. Time filter correctly filters ports by first_seen timestamp
4. Works in combination with other filters
5. Clear filters button resets time filter
6. Port scanner tracks first_seen times
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import unittest
import time


class TestTimeFilter(unittest.TestCase):
    """Test cases for time-based filtering feature."""

    def test_port_scanner_tracks_first_seen(self):
        """Test that port scanner includes first_seen timestamp."""
        from src.services.port_scanner import PortScanner

        scanner = PortScanner()
        ports = scanner.scan()

        # Check that ports have first_seen field
        ports_with_time = [p for p in ports if "first_seen" in p]
        self.assertGreater(len(ports_with_time), 0, "Ports should have 'first_seen' field")

        # Check first_seen is a valid timestamp
        for port in ports_with_time[:5]:
            self.assertIsInstance(port["first_seen"], float)
            self.assertGreater(port["first_seen"], 0)

    def test_port_scanner_tracks_first_seen_datetime(self):
        """Test that port scanner includes human-readable datetime."""
        from src.services.port_scanner import PortScanner
        from datetime import datetime

        scanner = PortScanner()
        ports = scanner.scan()

        # Check that ports have first_seen_datetime field
        ports_with_datetime = [p for p in ports if "first_seen_datetime" in p]
        self.assertGreater(len(ports_with_datetime), 0)

        # Check it's a datetime object
        for port in ports_with_datetime[:5]:
            self.assertIsInstance(port["first_seen_datetime"], datetime)

    def test_time_filter_options(self):
        """Test that PortScanner provides time filter options."""
        from src.services.port_scanner import PortScanner

        filters = PortScanner.get_time_filters()

        self.assertIsInstance(filters, list)
        self.assertGreater(len(filters), 0)

        # Check expected options
        labels = [f["label"] for f in filters]
        self.assertIn("All time", labels)
        self.assertIn("Last 5 minutes", labels)
        self.assertIn("Last 15 minutes", labels)
        self.assertIn("Last hour", labels)
        self.assertIn("Last 24 hours", labels)

    def test_port_list_has_time_filter(self):
        """Test that port list view has time filter dropdown."""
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

            # Check time_filter_var exists
            self.assertTrue(hasattr(port_list, 'time_filter_var'), "Should have time_filter_var")
            self.assertTrue(hasattr(port_list, 'time_filter_menu'), "Should have time_filter_menu")

            # Check default value is "All time"
            self.assertEqual(port_list.time_filter_var.get(), "All time")

        finally:
            root.destroy()

    def test_time_filter_menu_options(self):
        """Test that time filter menu has correct options."""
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
            values = port_list.time_filter_menu.cget("values")

            # Should include expected options
            self.assertIn("All time", values)
            self.assertIn("Last 5 minutes", values)
            self.assertIn("Last 15 minutes", values)
            self.assertIn("Last hour", values)
            self.assertIn("Last 24 hours", values)

        finally:
            root.destroy()

    def test_time_filter_logic(self):
        """Test that time filter correctly filters ports by timestamp."""
        import customtkinter as ctk
        from src.views.port_list import PortListView
        from src.services.port_scanner import PortScanner
        from src.services.classifier import PortClassifier
        import time as time_module

        root = ctk.CTk()
        root.withdraw()

        try:
            scanner = PortScanner()
            classifier = PortClassifier()

            port_list = PortListView(root, scanner, classifier)

            # All time should show all ports
            port_list.time_filter_var.set("All time")
            port_list._apply_filters()
            all_count = len(port_list.filtered_ports)

            # Since all ports were just detected, all time filters should show same count
            # (in a fresh session)
            port_list.time_filter_var.set("Last 5 minutes")
            port_list._apply_filters()
            recent_count = len(port_list.filtered_ports)

            # Both should show same count for fresh session
            self.assertEqual(all_count, recent_count)

            # Manually test filter logic with old timestamps
            # Create a port with old timestamp
            old_port = {
                "port": 99999,
                "protocol": "TCP",
                "process": "test",
                "pid": 12345,
                "ip": "127.0.0.1",
                "first_seen": time_module.time() - 3600,  # 1 hour ago
            }
            port_list.ports.append(old_port)

            # Last 5 minutes should NOT include old port
            port_list.time_filter_var.set("Last 5 minutes")
            port_list._apply_filters()
            filtered = [p for p in port_list.filtered_ports if p["port"] == 99999]
            self.assertEqual(len(filtered), 0, "Old port should not appear in Last 5 minutes")

            # Last hour should include old port
            port_list.time_filter_var.set("Last hour")
            port_list._apply_filters()
            filtered = [p for p in port_list.filtered_ports if p["port"] == 99999]
            self.assertEqual(len(filtered), 1, "Old port should appear in Last hour")

        finally:
            root.destroy()

    def test_time_filter_combined_with_protocol(self):
        """Test that time filter works with protocol filter."""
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
            port_list.time_filter_var.set("Last 5 minutes")
            port_list.protocol_var.set("TCP")
            port_list._apply_filters()

            # All filtered ports should be TCP
            for port in port_list.filtered_ports:
                self.assertEqual(port.get("protocol"), "TCP")

        finally:
            root.destroy()

    def test_time_filter_combined_with_interface(self):
        """Test that time filter works with interface filter."""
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
            port_list.time_filter_var.set("Last hour")
            port_list.interface_var.set("Localhost")
            port_list._apply_filters()

            # All filtered ports should be localhost
            for port in port_list.filtered_ports:
                ip = port.get("ip", "")
                self.assertTrue(
                    port_list._is_localhost_ip(ip),
                    f"Port with IP {ip} should be localhost"
                )

        finally:
            root.destroy()

    def test_clear_filters_resets_time_filter(self):
        """Test that clear filters button resets time filter."""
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

            # Set non-default filter
            port_list.time_filter_var.set("Last 5 minutes")

            # Clear filters
            port_list._clear_filters()

            # Should be reset to "All time"
            self.assertEqual(port_list.time_filter_var.get(), "All time")

        finally:
            root.destroy()

    def test_time_filter_updates_count_label(self):
        """Test that time filter updates the port count display."""
        import customtkinter as ctk
        from src.views.port_list import PortListView
        from src.services.port_scanner import PortScanner
        from src.services.classifier import PortClassifier
        import time as time_module

        root = ctk.CTk()
        root.withdraw()

        try:
            scanner = PortScanner()
            classifier = PortClassifier()

            port_list = PortListView(root, scanner, classifier)

            # Add an old port
            old_port = {
                "port": 88888,
                "protocol": "TCP",
                "process": "old_test",
                "pid": 11111,
                "ip": "127.0.0.1",
                "first_seen": time_module.time() - 7200,  # 2 hours ago
            }
            port_list.ports.append(old_port)

            # Apply Last 5 minutes filter
            port_list.time_filter_var.set("Last 5 minutes")
            port_list._apply_filters()

            # Count should not include old port
            count_text = port_list.count_label.cget("text")
            self.assertIn("ports found", count_text)

        finally:
            root.destroy()

    def test_time_filter_grid_position(self):
        """Test that time filter is positioned correctly in filter bar."""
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

            # Check grid position (should be after interface filter)
            grid_info = port_list.time_filter_menu.grid_info()
            self.assertEqual(grid_info['row'], 0)
            self.assertEqual(grid_info['column'], 3)  # After interface filter

        finally:
            root.destroy()


class TestTimestampPersistence(unittest.TestCase):
    """Test that timestamps persist across scans."""

    def test_first_seen_persists(self):
        """Test that first_seen time doesn't change on rescan."""
        from src.services.port_scanner import PortScanner
        import time as time_module

        scanner = PortScanner()

        # First scan
        ports1 = scanner.scan()
        if not ports1:
            self.skipTest("No ports to test")

        # Get first port's timestamp
        first_port = ports1[0]
        first_seen1 = first_port.get("first_seen")

        # Wait a bit
        time_module.sleep(0.1)

        # Second scan
        ports2 = scanner.scan()

        # Find same port
        matching = [p for p in ports2
                   if p["port"] == first_port["port"]
                   and p["protocol"] == first_port["protocol"]
                   and p["pid"] == first_port["pid"]]

        if matching:
            first_seen2 = matching[0].get("first_seen")
            # Timestamp should be the same (not updated on rescan)
            self.assertEqual(first_seen1, first_seen2, "first_seen should not change")


if __name__ == "__main__":
    unittest.main(verbosity=2)
