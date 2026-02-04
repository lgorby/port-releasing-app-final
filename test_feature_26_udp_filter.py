#!/usr/bin/env python
"""
Test Feature #26: Protocol filter shows UDP only.

This test verifies that when the UDP protocol filter is selected,
only UDP ports are displayed and no TCP ports are shown.
"""

import sys
import time
import customtkinter as ctk
from src.app import PortManagerApp


def test_udp_filter():
    """Test that UDP filter shows only UDP ports."""
    print("=" * 60)
    print("Feature #26: Protocol filter shows UDP only")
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

    # Select UDP filter
    print("\n3. Selecting 'UDP' from protocol filter...")
    port_list.protocol_var.set("UDP")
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

    # Test 1: All displayed ports should be UDP
    if filtered_count == udp_filtered:
        print("\n[PASS] All displayed ports are UDP")
    else:
        print(f"\n[FAIL] Expected all {filtered_count} ports to be UDP, but got {udp_filtered} UDP ports")
        tests_passed = False

    # Test 2: No TCP ports should be shown
    if tcp_filtered == 0:
        print("[PASS] No TCP ports are shown")
    else:
        print(f"[FAIL] Expected 0 TCP ports, but found {tcp_filtered}")
        tests_passed = False

    # Test 3: Count should match initial UDP count
    if filtered_count == udp_initial:
        print(f"[PASS] Filtered count ({filtered_count}) matches initial UDP count ({udp_initial})")
    else:
        print(f"[FAIL] Filtered count ({filtered_count}) doesn't match initial UDP count ({udp_initial})")
        tests_passed = False

    # Test 4: Count label should reflect filtered results
    count_text = port_list.count_label.cget("text")
    expected_text = f"{filtered_count} ports found"
    if count_text == expected_text:
        print(f"[PASS] Count label shows '{count_text}'")
    else:
        print(f"[FAIL] Count label shows '{count_text}' instead of '{expected_text}'")
        tests_passed = False

    # Test 5: Protocol menu value should be "UDP"
    if port_list.protocol_var.get() == "UDP":
        print("[PASS] Protocol filter dropdown shows 'UDP'")
    else:
        print(f"[FAIL] Protocol dropdown shows '{port_list.protocol_var.get()}' instead of 'UDP'")
        tests_passed = False

    # Verify each port in the list visually
    print("\n5. Verifying each port shows UDP protocol...")
    sample_size = min(5, len(port_list.filtered_ports))
    for i, port in enumerate(port_list.filtered_ports[:sample_size]):
        protocol = port.get("protocol", "")
        port_num = port.get("port", "?")
        print(f"   Port {port_num}: {protocol}")
    if sample_size < len(port_list.filtered_ports):
        print(f"   ... and {len(port_list.filtered_ports) - sample_size} more UDP ports")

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


def test_udp_filter_data_integrity():
    """Test that UDP filter preserves data integrity."""
    print("\n" + "=" * 60)
    print("Additional Test: UDP Filter Data Integrity")
    print("=" * 60)

    # Create app
    app = PortManagerApp()
    app.show_port_list()
    app.root.update()
    time.sleep(0.3)

    port_list = app.port_list_view

    # Capture all ports before filtering
    all_ports = list(port_list.ports)
    original_udp_ports = [p for p in all_ports if p.get("protocol", "").upper() == "UDP"]

    # Apply UDP filter
    port_list.protocol_var.set("UDP")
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
            for op in original_udp_ports
        )
        if not found:
            print(f"[FAIL] Filtered port {fp.get('port')} not found in original data")
            tests_passed = False
            break

    if tests_passed:
        print("[PASS] All filtered ports exist in original data")
        print(f"   - Original UDP ports: {len(original_udp_ports)}")
        print(f"   - Filtered ports: {len(filtered_ports)}")

    # Close app
    app.root.destroy()

    return tests_passed


def test_filter_switching():
    """Test switching between filter options."""
    print("\n" + "=" * 60)
    print("Additional Test: Filter Switching")
    print("=" * 60)

    # Create app
    app = PortManagerApp()
    app.show_port_list()
    app.root.update()
    time.sleep(0.3)

    port_list = app.port_list_view
    tests_passed = True

    # Get baseline counts
    all_count = len(port_list.filtered_ports)
    tcp_count_initial = sum(1 for p in port_list.ports if p.get("protocol", "").upper() == "TCP")
    udp_count_initial = sum(1 for p in port_list.ports if p.get("protocol", "").upper() == "UDP")

    print(f"\n1. Initial state (All): {all_count} ports")
    print(f"   - TCP: {tcp_count_initial}, UDP: {udp_count_initial}")

    # Switch to UDP
    print("\n2. Switching to UDP filter...")
    port_list.protocol_var.set("UDP")
    port_list._apply_filters()
    app.root.update()
    udp_filtered = len(port_list.filtered_ports)
    print(f"   Found {udp_filtered} UDP ports")

    # Switch to TCP
    print("\n3. Switching to TCP filter...")
    port_list.protocol_var.set("TCP")
    port_list._apply_filters()
    app.root.update()
    tcp_filtered = len(port_list.filtered_ports)
    print(f"   Found {tcp_filtered} TCP ports")

    # Switch back to All
    print("\n4. Switching back to All...")
    port_list.protocol_var.set("All")
    port_list._apply_filters()
    app.root.update()
    final_count = len(port_list.filtered_ports)
    print(f"   Found {final_count} total ports")

    # Verify filter switching works correctly
    if udp_filtered == udp_count_initial:
        print("\n[PASS] UDP filter count matches")
    else:
        print(f"\n[FAIL] UDP count mismatch: {udp_filtered} vs {udp_count_initial}")
        tests_passed = False

    if tcp_filtered == tcp_count_initial:
        print("[PASS] TCP filter count matches")
    else:
        print(f"[FAIL] TCP count mismatch: {tcp_filtered} vs {tcp_count_initial}")
        tests_passed = False

    if final_count == all_count:
        print("[PASS] All filter restored correctly")
    else:
        print(f"[FAIL] All filter mismatch: {final_count} vs {all_count}")
        tests_passed = False

    # Close app
    app.root.destroy()

    return tests_passed


if __name__ == "__main__":
    result1 = test_udp_filter()
    result2 = test_udp_filter_data_integrity()
    result3 = test_filter_switching()

    print("\n" + "=" * 60)
    print("FINAL SUMMARY")
    print("=" * 60)

    if result1 and result2 and result3:
        print("ALL TESTS PASSED - Feature #26 verified")
        sys.exit(0)
    else:
        print("SOME TESTS FAILED - Feature #26 needs attention")
        sys.exit(1)
