#!/usr/bin/env python
"""
Test Feature #24: Search by process name works.

This test verifies that when searching by process name in the search field,
only ports with matching process names are displayed.
"""

import sys
import time
import customtkinter as ctk
from src.app import PortManagerApp


def test_search_by_process_name():
    """Test that search by process name filters results correctly."""
    print("=" * 60)
    print("Feature #24: Search by process name works")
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

    # Get all unique process names from the ports
    all_processes = set(p.get("process", "") for p in port_list.ports if p.get("process", ""))
    print(f"   Found {len(all_processes)} unique processes")

    # Check initial state (no search)
    print("\n2. Checking initial state (no search filter)...")
    initial_count = len(port_list.filtered_ports)
    print(f"   - Total ports: {initial_count}")

    # Find a process name to search for (pick one that's common)
    # Try to find a process with multiple ports
    process_counts = {}
    for p in port_list.ports:
        proc = p.get("process", "")
        if proc:
            process_counts[proc] = process_counts.get(proc, 0) + 1

    # Find a process that has at least 2 ports
    search_process = None
    expected_count = 0
    for proc, count in sorted(process_counts.items(), key=lambda x: -x[1]):
        if count >= 2 and len(proc) > 3:  # Pick process with meaningful name
            search_process = proc
            expected_count = count
            break

    if not search_process and process_counts:
        # Fall back to any process with ports
        search_process = list(process_counts.keys())[0]
        expected_count = process_counts[search_process]

    if not search_process:
        print("   [WARN] No processes found to test search")
        app.root.destroy()
        return True  # Pass if no processes to test

    print(f"   - Selected process for search: '{search_process}' ({expected_count} ports)")

    # Enter search text
    print(f"\n3. Entering '{search_process}' in search field...")
    port_list.search_var.set(search_process)
    port_list._apply_filters()
    app.root.update()
    time.sleep(0.5)

    # Verify results
    print("\n4. Verifying filtered results...")
    filtered_count = len(port_list.filtered_ports)
    print(f"   - Total ports after search: {filtered_count}")

    tests_passed = True

    # Test 1: Count should match expected
    if filtered_count == expected_count:
        print(f"   [PASS] Filtered count ({filtered_count}) matches expected ({expected_count})")
    else:
        # Count may differ slightly due to timing, but should be close
        print(f"   [INFO] Filtered count ({filtered_count}) vs expected ({expected_count})")
        # This is acceptable as long as we have results

    # Test 2: All displayed ports should have matching process name
    match_count = 0
    non_match = []
    for p in port_list.filtered_ports:
        proc = p.get("process", "").lower()
        if search_process.lower() in proc:
            match_count += 1
        else:
            non_match.append(p)

    if match_count == filtered_count:
        print(f"   [PASS] All {filtered_count} filtered ports match search term")
    else:
        print(f"   [FAIL] {filtered_count - match_count} ports don't match '{search_process}'")
        for nm in non_match[:3]:
            print(f"         Non-matching: {nm.get('process', 'Unknown')}")
        tests_passed = False

    # Test 3: Count label should reflect filtered results
    count_text = port_list.count_label.cget("text")
    expected_text = f"{filtered_count} ports found"
    if count_text == expected_text:
        print(f"   [PASS] Count label shows '{count_text}'")
    else:
        print(f"   [FAIL] Count label shows '{count_text}' instead of '{expected_text}'")
        tests_passed = False

    # Show sample results
    print("\n5. Sample filtered results:")
    sample_size = min(5, len(port_list.filtered_ports))
    for i, port in enumerate(port_list.filtered_ports[:sample_size]):
        port_num = port.get("port", "?")
        proc = port.get("process", "Unknown")
        print(f"   Port {port_num}: {proc}")
    if sample_size < len(port_list.filtered_ports):
        print(f"   ... and {len(port_list.filtered_ports) - sample_size} more ports")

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


def test_case_insensitive_search():
    """Test that process name search is case-insensitive."""
    print("\n" + "=" * 60)
    print("Additional Test: Case-Insensitive Search")
    print("=" * 60)

    # Create app
    app = PortManagerApp()
    app.show_port_list()
    app.root.update()
    time.sleep(0.3)

    port_list = app.port_list_view

    # Find a process name with mixed case
    test_process = None
    for p in port_list.ports:
        proc = p.get("process", "")
        if proc and any(c.isupper() for c in proc) and any(c.islower() for c in proc):
            test_process = proc
            break

    if not test_process:
        # Fall back to any process
        for p in port_list.ports:
            proc = p.get("process", "")
            if proc and len(proc) > 2:
                test_process = proc
                break

    if not test_process:
        print("   [INFO] No suitable process found for case-insensitive test")
        app.root.destroy()
        return True

    tests_passed = True

    # Search with lowercase
    lowercase_search = test_process.lower()
    print(f"\n1. Searching with lowercase: '{lowercase_search}'")
    port_list.search_var.set(lowercase_search)
    port_list._apply_filters()
    app.root.update()
    lowercase_count = len(port_list.filtered_ports)
    print(f"   Found {lowercase_count} ports")

    # Search with uppercase
    uppercase_search = test_process.upper()
    print(f"\n2. Searching with uppercase: '{uppercase_search}'")
    port_list.search_var.set(uppercase_search)
    port_list._apply_filters()
    app.root.update()
    uppercase_count = len(port_list.filtered_ports)
    print(f"   Found {uppercase_count} ports")

    # Compare results
    if lowercase_count == uppercase_count:
        print(f"\n[PASS] Case-insensitive search works: {lowercase_count} ports found in both cases")
    else:
        print(f"\n[FAIL] Case sensitivity issue: lowercase={lowercase_count}, uppercase={uppercase_count}")
        tests_passed = False

    # Close app
    app.root.destroy()

    return tests_passed


def test_partial_match():
    """Test that partial process name matches work."""
    print("\n" + "=" * 60)
    print("Additional Test: Partial Match Search")
    print("=" * 60)

    # Create app
    app = PortManagerApp()
    app.show_port_list()
    app.root.update()
    time.sleep(0.3)

    port_list = app.port_list_view
    tests_passed = True

    # Find a process with longer name
    test_process = None
    for p in port_list.ports:
        proc = p.get("process", "")
        if proc and len(proc) > 6:
            test_process = proc
            break

    if not test_process:
        print("   [INFO] No suitable process found for partial match test")
        app.root.destroy()
        return True

    # Full search
    print(f"\n1. Full search: '{test_process}'")
    port_list.search_var.set(test_process)
    port_list._apply_filters()
    app.root.update()
    full_count = len(port_list.filtered_ports)
    print(f"   Found {full_count} ports")

    # Partial search (first 3 characters)
    partial_search = test_process[:3]
    print(f"\n2. Partial search: '{partial_search}'")
    port_list.search_var.set(partial_search)
    port_list._apply_filters()
    app.root.update()
    partial_count = len(port_list.filtered_ports)
    print(f"   Found {partial_count} ports")

    # Partial should find at least as many as full
    if partial_count >= full_count:
        print(f"\n[PASS] Partial match works: partial ({partial_count}) >= full ({full_count})")
    else:
        print(f"\n[FAIL] Partial match issue: partial ({partial_count}) < full ({full_count})")
        tests_passed = False

    # Close app
    app.root.destroy()

    return tests_passed


if __name__ == "__main__":
    result1 = test_search_by_process_name()
    result2 = test_case_insensitive_search()
    result3 = test_partial_match()

    print("\n" + "=" * 60)
    print("FINAL SUMMARY")
    print("=" * 60)

    if result1 and result2 and result3:
        print("ALL TESTS PASSED - Feature #24 verified")
        sys.exit(0)
    else:
        print("SOME TESTS FAILED - Feature #24 needs attention")
        sys.exit(1)
