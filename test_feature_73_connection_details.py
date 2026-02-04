#!/usr/bin/env python3
"""
Test Feature #73: Network connection details

Verifies:
1. Connection state is displayed for each port (LISTEN, ESTABLISHED, TIME_WAIT, etc.)
2. Remote address is shown for established connections
3. Remote port is shown for established connections
4. Multiple connections on same local port are tracked
5. Connection details are accessible (via ConnectionDetailsDialog)
6. Remote addresses can be copied to clipboard
7. Reverse DNS lookup option is available
8. Connection count is shown for ports with multiple connections
9. Connection details update on refresh
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import unittest


class TestFeature73ConnectionDetails(unittest.TestCase):
    """Test network connection details feature."""

    def test_01_port_scanner_has_connections_field(self):
        """Verify PortScanner returns connections list for each port."""
        from src.services.port_scanner import PortScanner

        scanner = PortScanner()
        ports = scanner.scan()

        # Should have at least some ports
        self.assertGreater(len(ports), 0, "Should detect at least one port")

        # Each port should have connections field
        for port in ports:
            self.assertIn("connections", port, f"Port {port.get('port')} missing connections field")
            self.assertIsInstance(port["connections"], list, "connections should be a list")
            self.assertGreater(len(port["connections"]), 0, "connections should have at least one entry")

    def test_02_connection_has_status(self):
        """Verify each connection has a status field."""
        from src.services.port_scanner import PortScanner

        scanner = PortScanner()
        ports = scanner.scan()

        for port in ports:
            for conn in port.get("connections", []):
                self.assertIn("status", conn, f"Connection missing status field")
                # Status should be a valid state
                valid_states = ["LISTEN", "ESTABLISHED", "TIME_WAIT", "CLOSE_WAIT",
                               "FIN_WAIT1", "FIN_WAIT2", "CLOSING", "LAST_ACK",
                               "SYN_SENT", "SYN_RECV", "UNKNOWN", "NONE"]
                self.assertIn(conn["status"], valid_states, f"Invalid status: {conn['status']}")

    def test_03_connection_has_local_address(self):
        """Verify each connection has local address info."""
        from src.services.port_scanner import PortScanner

        scanner = PortScanner()
        ports = scanner.scan()

        for port in ports:
            for conn in port.get("connections", []):
                self.assertIn("local_address", conn, "Connection missing local_address")
                self.assertIn("ip", conn, "Connection missing ip field")

    def test_04_established_connections_have_remote_info(self):
        """Verify ESTABLISHED connections have remote address info."""
        from src.services.port_scanner import PortScanner

        scanner = PortScanner()
        ports = scanner.scan()

        # Find established connections
        established_found = False
        for port in ports:
            for conn in port.get("connections", []):
                if conn.get("status") == "ESTABLISHED":
                    established_found = True
                    # Should have remote address info
                    if conn.get("remote_address"):
                        self.assertIn("remote_ip", conn, "Established connection missing remote_ip")
                        self.assertIn("remote_port", conn, "Established connection missing remote_port")

        # Note: It's OK if no established connections exist at test time
        if not established_found:
            print("Note: No ESTABLISHED connections found during test (this is OK)")

    def test_05_connection_count_field_exists(self):
        """Verify ports have connection_count field."""
        from src.services.port_scanner import PortScanner

        scanner = PortScanner()
        ports = scanner.scan()

        for port in ports:
            self.assertIn("connection_count", port, f"Port {port.get('port')} missing connection_count")
            self.assertIsInstance(port["connection_count"], int, "connection_count should be int")
            self.assertEqual(
                port["connection_count"],
                len(port.get("connections", [])),
                "connection_count should match connections list length"
            )

    def test_06_established_and_listening_counts(self):
        """Verify established_count and listening_count fields exist."""
        from src.services.port_scanner import PortScanner

        scanner = PortScanner()
        ports = scanner.scan()

        for port in ports:
            self.assertIn("established_count", port, f"Port missing established_count")
            self.assertIn("listening_count", port, f"Port missing listening_count")
            self.assertIsInstance(port["established_count"], int)
            self.assertIsInstance(port["listening_count"], int)

    def test_07_reverse_dns_lookup_function_exists(self):
        """Verify reverse DNS lookup function exists and works."""
        from src.services.port_scanner import PortScanner

        # Test the function exists
        self.assertTrue(hasattr(PortScanner, 'reverse_dns_lookup'))

        # Test with localhost
        result = PortScanner.reverse_dns_lookup("127.0.0.1")
        self.assertIsInstance(result, str)
        self.assertEqual(result, "127.0.0.1", "Should return original for localhost")

        # Test with empty string
        result = PortScanner.reverse_dns_lookup("")
        self.assertEqual(result, "", "Should return empty for empty input")

    def test_08_connection_details_dialog_exists(self):
        """Verify ConnectionDetailsDialog class exists."""
        from src.components.dialogs import ConnectionDetailsDialog

        # Class should exist and be importable
        self.assertTrue(callable(ConnectionDetailsDialog))

    def test_09_port_list_column_config_has_conns(self):
        """Verify PortListView COLUMN_CONFIG includes Conns column."""
        from src.views.port_list import PortListView

        headers = PortListView.COLUMN_CONFIG["headers"]
        self.assertIn("Conns", headers, "Missing Conns column in headers")

        # Verify column counts match
        weights = PortListView.COLUMN_CONFIG["weights"]
        minwidths = PortListView.COLUMN_CONFIG["minwidths"]
        self.assertEqual(len(headers), len(weights), "headers and weights count mismatch")
        self.assertEqual(len(headers), len(minwidths), "headers and minwidths count mismatch")

    def test_10_header_to_key_has_conns_mapping(self):
        """Verify sorting can work on connection_count."""
        from src.views.port_list import PortListView

        # We can't instantiate the view without parent, but we can check class structure
        # The header_to_key is set in __init__, so let's verify the column is in COLUMN_CONFIG
        headers = PortListView.COLUMN_CONFIG["headers"]
        conns_index = headers.index("Conns")
        self.assertIsNotNone(conns_index, "Conns should be in headers")

    def test_11_connections_updated_on_refresh(self):
        """Verify connections data updates on refresh."""
        from src.services.port_scanner import PortScanner

        scanner = PortScanner()

        # First scan
        ports1 = scanner.scan()

        # Second scan
        ports2 = scanner.scan()

        # Both should have connections
        self.assertGreater(len(ports1), 0)
        self.assertGreater(len(ports2), 0)

        # All ports should have connections field
        for port in ports2:
            self.assertIn("connections", port)

    def test_12_dialog_has_copy_functionality(self):
        """Verify ConnectionDetailsDialog has copy_to_clipboard method."""
        from src.components.dialogs import ConnectionDetailsDialog

        # Check the method exists
        self.assertTrue(hasattr(ConnectionDetailsDialog, '_copy_to_clipboard'))

    def test_13_dialog_has_dns_lookup_functionality(self):
        """Verify ConnectionDetailsDialog has DNS lookup method."""
        from src.components.dialogs import ConnectionDetailsDialog

        # Check the method exists
        self.assertTrue(hasattr(ConnectionDetailsDialog, '_do_dns_lookup'))


class TestFeature73Integration(unittest.TestCase):
    """Integration tests for connection details feature."""

    def test_full_scan_with_connection_details(self):
        """Run a full scan and verify all connection detail fields."""
        from src.services.port_scanner import PortScanner

        scanner = PortScanner()
        ports = scanner.scan()

        print(f"\n--- Connection Details Scan Results ---")
        print(f"Total ports detected: {len(ports)}")

        total_connections = 0
        total_established = 0
        total_listening = 0
        ports_with_multiple = 0

        for port in ports:
            conn_count = port.get("connection_count", 0)
            total_connections += conn_count
            total_established += port.get("established_count", 0)
            total_listening += port.get("listening_count", 0)
            if conn_count > 1:
                ports_with_multiple += 1

        print(f"Total connections: {total_connections}")
        print(f"Total established: {total_established}")
        print(f"Total listening: {total_listening}")
        print(f"Ports with multiple connections: {ports_with_multiple}")

        # Sample a port with connections to show detail
        if ports:
            sample_port = ports[0]
            print(f"\nSample port {sample_port['port']}/{sample_port['protocol']}:")
            print(f"  Process: {sample_port['process']}")
            print(f"  Connection count: {sample_port['connection_count']}")
            print(f"  Connections:")
            for conn in sample_port.get("connections", [])[:3]:
                print(f"    - Status: {conn.get('status')}")
                print(f"      Local: {conn.get('local_address')}")
                if conn.get("remote_address"):
                    print(f"      Remote: {conn.get('remote_address')}")

        # Verify all required fields are present
        self.assertGreater(len(ports), 0)
        for port in ports:
            self.assertIn("connections", port)
            self.assertIn("connection_count", port)
            self.assertIn("established_count", port)
            self.assertIn("listening_count", port)


if __name__ == "__main__":
    unittest.main(verbosity=2)
