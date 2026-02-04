#!/usr/bin/env python3
"""
Test Feature #23: Search by port number works

Tests:
1. Launch application
2. Navigate to Port List view
3. Enter a port number in search field (e.g., '80')
4. Verify results show only ports matching the search
5. Verify partial matches work (e.g., '80' shows 80, 8080, 8000)
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from src.app import PortManagerApp


def test_search_by_port_number():
    """Test that searching by port number filters results correctly."""
    print("=" * 60)
    print("Feature #23: Search by port number works")
    print("=" * 60)

    # Create app
    app = PortManagerApp()
    results = {"passed": True, "errors": []}

    def run_tests():
        try:
            # Step 1: Navigate to Port List view
            print("\n[Step 1] Navigating to Port List view...")
            app.show_port_list()
            app.root.update()

            port_list_view = app.port_list_view
            if port_list_view is None:
                results["errors"].append("Port List view is None")
                results["passed"] = False
                return
            print("  -> Port List view is active")

            # Get the initial port count
            initial_ports = len(port_list_view.ports)
            print(f"  -> Total ports detected: {initial_ports}")

            if initial_ports == 0:
                results["errors"].append("No ports detected for testing")
                results["passed"] = False
                return

            # Step 2: Find some port numbers to test
            print("\n[Step 2] Analyzing available port numbers...")
            port_numbers = [str(p.get("port", "")) for p in port_list_view.ports]

            # Find ports containing '8' for partial match testing
            ports_with_8 = [p for p in port_numbers if '8' in p]
            print(f"  -> Ports containing '8': {len(ports_with_8)} (e.g., {ports_with_8[:5] if len(ports_with_8) > 5 else ports_with_8})")

            # Step 3: Test searching for '8' (common digit in dev ports)
            print("\n[Step 3] Testing search for '8' (partial match)...")
            port_list_view.search_var.set("8")
            app.root.update()

            filtered_count_8 = len(port_list_view.filtered_ports)
            print(f"  -> Filtered results for '8': {filtered_count_8}")

            # Verify all filtered ports contain '8' in port number
            all_contain_8 = True
            for port in port_list_view.filtered_ports:
                port_str = str(port.get("port", ""))
                if '8' not in port_str:
                    all_contain_8 = False
                    results["errors"].append(f"Port {port_str} shown but doesn't contain '8'")

            if all_contain_8 and filtered_count_8 > 0:
                print(f"  -> PASS: All {filtered_count_8} results contain '8' in port number")
            elif filtered_count_8 == 0:
                print("  -> WARNING: No ports containing '8' found (may be system-specific)")
            else:
                print(f"  -> FAIL: Some results don't contain '8'")
                results["passed"] = False

            # Step 4: Test specific port number search
            print("\n[Step 4] Testing exact port search...")

            # Pick the first available port for exact match test
            test_port = port_numbers[0]
            print(f"  -> Searching for exact port: {test_port}")

            port_list_view.search_var.set(test_port)
            app.root.update()

            filtered_exact = len(port_list_view.filtered_ports)
            print(f"  -> Filtered results: {filtered_exact}")

            # Verify exact port is in results
            found_exact = False
            for port in port_list_view.filtered_ports:
                if str(port.get("port", "")) == test_port:
                    found_exact = True
                    break

            if found_exact:
                print(f"  -> PASS: Exact port {test_port} found in results")
            else:
                print(f"  -> FAIL: Exact port {test_port} not in results")
                results["errors"].append(f"Exact port {test_port} not found in filtered results")
                results["passed"] = False

            # Step 5: Test partial match (find port that has partial match)
            print("\n[Step 5] Testing partial port match...")

            # Look for ports like 80, 8080, 8000 etc
            partial_test = "80"
            port_list_view.search_var.set(partial_test)
            app.root.update()

            filtered_partial = port_list_view.filtered_ports
            partial_ports = [str(p.get("port", "")) for p in filtered_partial]
            print(f"  -> Searching for '{partial_test}': {len(partial_ports)} results")
            print(f"  -> Matches: {partial_ports[:10] if len(partial_ports) > 10 else partial_ports}")

            # Check that all results contain '80'
            all_match = all('80' in str(p.get("port", "")) for p in filtered_partial)
            if len(filtered_partial) > 0 and all_match:
                print(f"  -> PASS: All partial matches for '80' are correct")
            elif len(filtered_partial) == 0:
                print(f"  -> INFO: No ports containing '80' (system-specific)")
            else:
                print(f"  -> FAIL: Some partial matches are incorrect")
                results["passed"] = False

            # Step 6: Test clearing search
            print("\n[Step 6] Testing search clear...")
            port_list_view.search_var.set("")
            app.root.update()

            cleared_count = len(port_list_view.filtered_ports)
            print(f"  -> After clearing: {cleared_count} ports shown")

            if cleared_count == initial_ports:
                print(f"  -> PASS: All {initial_ports} ports restored after clearing search")
            else:
                print(f"  -> FAIL: Expected {initial_ports} ports, got {cleared_count}")
                results["errors"].append(f"Clear didn't restore all ports: {cleared_count} vs {initial_ports}")
                results["passed"] = False

            # Step 7: Verify count label updates
            print("\n[Step 7] Verifying result count label...")
            port_list_view.search_var.set("8")
            app.root.update()

            count_text = port_list_view.count_label.cget("text")
            filtered_count = len(port_list_view.filtered_ports)
            expected_text = f"{filtered_count} ports found"

            if count_text == expected_text:
                print(f"  -> PASS: Count label shows '{count_text}'")
            else:
                print(f"  -> FAIL: Expected '{expected_text}', got '{count_text}'")
                results["errors"].append(f"Count label mismatch: {count_text}")
                results["passed"] = False

        except Exception as e:
            results["passed"] = False
            results["errors"].append(f"Exception: {str(e)}")
            import traceback
            traceback.print_exc()
        finally:
            app.root.after(2000, app.root.destroy)

    # Schedule tests after app is ready
    app.root.after(500, run_tests)
    app.run()

    # Print results
    print("\n" + "=" * 60)
    if results["passed"]:
        print("RESULT: PASSED - Search by port number works correctly")
    else:
        print("RESULT: FAILED")
        for error in results["errors"]:
            print(f"  - {error}")
    print("=" * 60)

    return results["passed"]


if __name__ == "__main__":
    success = test_search_by_port_number()
    sys.exit(0 if success else 1)
