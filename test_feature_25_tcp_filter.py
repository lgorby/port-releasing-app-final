#!/usr/bin/env python
"""
Test Feature #25: Protocol filter shows TCP only.

This test verifies that when the TCP protocol filter is selected,
only TCP ports are displayed and no UDP ports are shown.
"""

import sys
import time
import customtkinter as ctk
from src.app import PortManagerApp


def test_tcp_filter():
    """Test that TCP filter shows only TCP ports."""
    print("=" * 60)
    print("Feature #25: Protocol filter shows TCP only")
    print("=" * 60)

    # Create app
    app = PortManagerApp()

    # Navigate to Port List view
    print("\n1. Navigating to Port List view...")
    app.show_port_list()
    app.root.update()
    time.sleep(0.5)

    # Get reference to port list view
    port_list = app.port_list_view

    # Check initial state (All protocols)
    print("\n2. Checking initial state (All protocols)...")
    initial_count = len(port_list.filtered_ports)
    tcp_initial = sum(1 for p in port_list.filtered_ports if p.get("protocol", "").upper() == "TCP")
    udp_initial = sum(1 for p in port_list.filtered_ports if p.get("protocol", "").upper() == "UDP")

    print(f"   - Total ports: {initial_count}")
    print(f"   - TCP ports: {tcp_initial}")
    print(f"   - UDP ports: {udp_initial}")

    # Select TCP filter
    print("\n3. Selecting 'TCP' from protocol filter...")
    port_list.protocol_var.set("TCP")
    port_list._apply_filters()
    app.root.update()
    time.sleep(0.5)

    # Verify results
    print("\n4. Verifying filtered results...")
    filtered_count = len(port_list.filtered_ports)
    tcp_filtered = sum(1 for p in port_list.filtered_ports if p.get("protocol", "").upper() == "TCP")
    udp_filtered = sum(1 for p in port_list.filtered_ports if p.get("protocol", "").upper() == "UDP")
    other_filtered = sum(1 for p in port_list.filtered_ports if p.get("protocol", "").upper() not in ["TCP", "UDP"])

    print(f"   - Total ports after filter: {filtered_count}")
    print(f"   - TCP ports: {tcp_filtered}")
    print(f"   - UDP ports: {udp_filtered}")
    print(f"   - Other protocols: {other_filtered}")

    # Assertions
    tests_passed = True

    # Test 1: All displayed ports should be TCP
    if filtered_count == tcp_filtered:
        print("\n[PASS] All displayed ports are TCP")
    else:
        print(f"\n[FAIL] Expected all {filtered_count} ports to be TCP, but got {tcp_filtered} TCP ports")
        tests_passed = False

    # Test 2: No UDP ports should be shown
    if udp_filtered == 0:
        print("[PASS] No UDP ports are shown")
    else:
        print(f"[FAIL] Expected 0 UDP ports, but found {udp_filtered}")
        tests_passed = False

    # Test 3: Count should match initial TCP count
    if filtered_count == tcp_initial:
        print(f"[PASS] Filtered count ({filtered_count}) matches initial TCP count ({tcp_initial})")
    else:
        print(f"[FAIL] Filtered count ({filtered_count}) doesn't match initial TCP count ({tcp_initial})")
        tests_passed = False

    # Test 4: Count label should reflect filtered results
    count_text = port_list.count_label.cget("text")
    expected_text = f"{filtered_count} ports found"
    if count_text == expected_text:
        print(f"[PASS] Count label shows '{count_text}'")
    else:
        print(f"[FAIL] Count label shows '{count_text}' instead of '{expected_text}'")
        tests_passed = False

    # Test 5: Protocol menu value should be "TCP"
    if port_list.protocol_var.get() == "TCP":
        print("[PASS] Protocol filter dropdown shows 'TCP'")
    else:
        print(f"[FAIL] Protocol dropdown shows '{port_list.protocol_var.get()}' instead of 'TCP'")

    # Verify each port in the list visually
    print("\n5. Verifying each port shows TCP protocol...")
    sample_size = min(5, len(port_list.filtered_ports))
    for i, port in enumerate(port_list.filtered_ports[:sample_size]):
        protocol = port.get("protocol", "")
        port_num = port.get("port", "?")
        print(f"   Port {port_num}: {protocol}")
    if sample_size < len(port_list.filtered_ports):
        print(f"   ... and {len(port_list.filtered_ports) - sample_size} more TCP ports")

    # Close app
    print("\n6. Closing application...")
    app.root.destroy()

    print("\n" + "=" * 60)
    if tests_passed:
        print("RESULT: ALL TESTS PASSED")
    else:
        print("RESULT: SOME TESTS FAILED")
    print("=" * 60)

    return tests_passed


def test_tcp_filter_data_integrity():
    """Test that TCP filter preserves data integrity."""
    print("\n" + "=" * 60)
    print("Additional Test: TCP Filter Data Integrity")
    print("=" * 60)

    # Create app
    app = PortManagerApp()
    app.show_port_list()
    app.root.update()
    time.sleep(0.3)

    port_list = app.port_list_view

    # Capture all ports before filtering
    all_ports = list(port_list.ports)
    original_tcp_ports = [p for p in all_ports if p.get("protocol", "").upper() == "TCP"]

    # Apply TCP filter
    port_list.protocol_var.set("TCP")
    port_list._apply_filters()
    app.root.update()

    # Check that filtered ports are a subset of original ports
    filtered_ports = list(port_list.filtered_ports)

    tests_passed = True

    # Verify each filtered port exists in original data
    for fp in filtered_ports:
        found = any(
            fp.get("port") == op.get("port") and
            fp.get("protocol") == op.get("protocol") and
            fp.get("pid") == op.get("pid")
            for op in original_tcp_ports
        )
        if not found:
            print(f"[FAIL] Filtered port {fp.get('port')} not found in original data")
            tests_passed = False
            break

    if tests_passed:
        print("[PASS] All filtered ports exist in original data")
        print(f"   - Original TCP ports: {len(original_tcp_ports)}")
        print(f"   - Filtered ports: {len(filtered_ports)}")

    # Close app
    app.root.destroy()

    return tests_passed


if __name__ == "__main__":
    result1 = test_tcp_filter()
    result2 = test_tcp_filter_data_integrity()

    print("\n" + "=" * 60)
    print("FINAL SUMMARY")
    print("=" * 60)

    if result1 and result2:
        print("ALL TESTS PASSED - Feature #25 verified")
        sys.exit(0)
    else:
        print("SOME TESTS FAILED - Feature #25 needs attention")
        sys.exit(1)
