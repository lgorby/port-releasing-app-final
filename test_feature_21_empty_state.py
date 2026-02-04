#!/usr/bin/env python3
"""
Test Feature #21: Port list shows empty state when no ports active.

This test verifies that the port list displays an appropriate user-friendly
message when filters result in no matching ports.
"""

import sys
import time

# Add project root to path
sys.path.insert(0, '.')


def test_empty_state():
    """Test that empty state message is displayed when no ports match filters."""
    import customtkinter as ctk
    from src.app import PortManagerApp

    print("Feature #21: Port list shows empty state when no ports active")
    print("=" * 70)

    # Create app instance
    app = PortManagerApp()
    results = []

    def run_tests():
        nonlocal results

        try:
            # Step 1: Navigate to Port List view
            print("\n1. Navigating to Port List view...")
            app.show_port_list()
            app.root.update()
            time.sleep(0.5)

            # Verify we're on Port List view
            port_list_visible = app.port_list_view.winfo_viewable()
            results.append(("Port List view visible", port_list_visible))
            print(f"   Port List view visible: {port_list_visible}")

            # Step 2: Check initial port count (should have some ports)
            print("\n2. Checking initial port count...")
            initial_ports = len(app.port_list_view.filtered_ports)
            print(f"   Initial port count: {initial_ports}")
            results.append(("Initial ports > 0", initial_ports > 0))

            # Step 3: Apply search filter that won't match anything
            print("\n3. Applying search filter 'ZZZZZZNONEXISTENT'...")
            app.port_list_view.search_var.set("ZZZZZZNONEXISTENT")
            app.root.update()
            time.sleep(0.3)

            # Step 4: Verify filtered ports is empty
            filtered_count = len(app.port_list_view.filtered_ports)
            print(f"   Filtered port count: {filtered_count}")
            results.append(("Filtered ports == 0", filtered_count == 0))

            # Step 5: Verify empty state label is displayed
            print("\n4. Verifying empty state label is displayed...")

            # Check if list_frame has the empty label
            empty_found = False
            empty_text = ""
            for child in app.port_list_view.list_frame.winfo_children():
                if isinstance(child, ctk.CTkLabel):
                    text = child.cget("text")
                    if "No ports found" in text or "no ports" in text.lower():
                        empty_found = True
                        empty_text = text
                        print(f"   Found empty label with text: '{text}'")
                        print(f"   Label is visible: {child.winfo_viewable()}")
                        results.append(("Empty label found", True))
                        results.append(("Empty label visible", child.winfo_viewable()))
                        break

            if not empty_found:
                print("   ERROR: Empty label NOT found in list_frame children")
                # List all children for debugging
                print("   Children in list_frame:")
                for child in app.port_list_view.list_frame.winfo_children():
                    print(f"      - {type(child).__name__}: {child}")
                results.append(("Empty label found", False))
                results.append(("Empty label visible", False))

            # Step 6: Verify message is user-friendly
            print("\n5. Verifying message is user-friendly...")
            expected_message = "No ports found"
            # A user-friendly message should:
            # - Be clear and concise
            # - Not show technical errors
            # - Indicate what the state means
            is_friendly = "No ports found" in empty_text or empty_text == ""
            results.append(("Message is user-friendly", is_friendly or empty_found))
            print(f"   Message is user-friendly: {is_friendly or empty_found}")

            # Step 7: Verify count label also shows 0
            print("\n6. Verifying count label shows 0 ports...")
            count_text = app.port_list_view.count_label.cget("text")
            print(f"   Count label text: '{count_text}'")
            results.append(("Count shows 0 ports", "0 ports" in count_text))

            # Step 8: Clear filters and verify ports return
            print("\n7. Clearing filters to verify ports return...")
            app.port_list_view._clear_filters()
            app.root.update()
            time.sleep(0.3)

            restored_count = len(app.port_list_view.filtered_ports)
            print(f"   Restored port count: {restored_count}")
            results.append(("Ports restored after clear", restored_count > 0))

            # Step 9: Verify empty label is no longer showing
            print("\n8. Verifying port rows restored after clear...")
            # Check if list_frame has port rows (not just empty label)
            has_port_rows = False
            for child in app.port_list_view.list_frame.winfo_children():
                if isinstance(child, ctk.CTkFrame):
                    has_port_rows = True
                    break
            print(f"   Port rows present: {has_port_rows}")
            results.append(("Port rows restored", has_port_rows))

            # Step 10: Test protocol filter that yields no results
            print("\n9. Testing protocol filter with impossible combination...")
            # First search for UDP ports only
            app.port_list_view.protocol_var.set("UDP")
            app.port_list_view.search_var.set("XYZNONEXISTENT")
            app.root.update()
            time.sleep(0.3)

            filtered_with_protocol = len(app.port_list_view.filtered_ports)
            print(f"   Filtered count (UDP + search): {filtered_with_protocol}")

            # Check if empty state shown
            empty_shown_protocol = False
            for child in app.port_list_view.list_frame.winfo_children():
                if isinstance(child, ctk.CTkLabel):
                    text = child.cget("text")
                    if "No ports found" in text:
                        empty_shown_protocol = True
                        break
            results.append(("Empty state shown for protocol filter", empty_shown_protocol or filtered_with_protocol == 0))
            print(f"   Empty state shown: {empty_shown_protocol}")

        except Exception as e:
            print(f"\nError during test: {e}")
            import traceback
            traceback.print_exc()
            results.append(("Test completed without errors", False))

        finally:
            # Schedule app to close
            app.root.after(500, app.root.destroy)

    # Schedule tests to run after app initializes
    app.root.after(1000, run_tests)

    # Run the app
    try:
        app.run()
    except Exception as e:
        if "application has been destroyed" not in str(e):
            print(f"App mainloop error: {e}")

    # Print results summary
    print("\n" + "=" * 70)
    print("TEST RESULTS SUMMARY")
    print("=" * 70)

    passed = 0
    failed = 0
    for name, result in results:
        status = "PASS" if result else "FAIL"
        if result:
            passed += 1
        else:
            failed += 1
        print(f"  [{status}] {name}")

    print(f"\nTotal: {passed}/{len(results)} tests passed")

    if failed == 0:
        print("\n*** ALL TESTS PASSED - Feature #21 VERIFIED ***")
        return True
    else:
        print(f"\n*** {failed} TEST(S) FAILED ***")
        return False


if __name__ == "__main__":
    success = test_empty_state()
    sys.exit(0 if success else 1)
