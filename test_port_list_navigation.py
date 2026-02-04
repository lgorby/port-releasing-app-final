#!/usr/bin/env python3
"""
Test Feature #10: Port List button navigates to port list view

Verifies:
1. Launch application
2. Ensure on Dashboard view
3. Click Port List button
4. Verify port list table is displayed
5. Verify search and filter options are visible
"""

import sys
sys.path.insert(0, '.')

import customtkinter as ctk
from src.app import PortManagerApp


def test_port_list_navigation():
    """Test that Port List button navigates to port list view."""
    print("=== Feature #10: Port List button navigates to port list view ===")
    print()

    # Create application
    ctk.set_appearance_mode('dark')
    app = PortManagerApp()

    results = {
        'starts_on_dashboard': False,
        'navigation_works': False,
        'table_displayed': False,
        'search_visible': False,
        'filter_visible': False,
    }

    # Step 1 & 2: Verify we start on dashboard
    print("Step 1: Launch application")
    print("Step 2: Checking if on Dashboard view...")
    if app.current_view == "dashboard":
        results['starts_on_dashboard'] = True
        print(f"  [PASS] Currently on Dashboard view")
    else:
        print(f"  [FAIL] Current view is: {app.current_view}")

    # Step 3: Click Port List button
    print()
    print("Step 3: Clicking Port List button...")
    app.show_port_list()

    if app.current_view == "port_list":
        results['navigation_works'] = True
        print(f"  [PASS] Navigated to Port List view")
    else:
        print(f"  [FAIL] Failed to navigate. Current view: {app.current_view}")

    # Step 4: Verify port list table is displayed
    print()
    print("Step 4: Verifying port list table is displayed...")
    if app.port_list_view is not None:
        # Check for headers frame (table headers)
        if hasattr(app.port_list_view, 'headers_frame') and app.port_list_view.headers_frame.winfo_exists():
            results['table_displayed'] = True
            print(f"  [PASS] Port list table headers are displayed")

            # Check for expected columns
            headers_found = []
            for widget in app.port_list_view.headers_frame.winfo_children():
                if isinstance(widget, ctk.CTkLabel):
                    headers_found.append(widget.cget('text'))
            print(f"  [INFO] Headers found: {headers_found}")
        else:
            print(f"  [FAIL] Table headers not found")

        # Check for scrollable list frame
        if hasattr(app.port_list_view, 'list_frame') and app.port_list_view.list_frame.winfo_exists():
            print(f"  [PASS] Scrollable list frame exists")
        else:
            print(f"  [FAIL] Scrollable list frame not found")
    else:
        print(f"  [FAIL] Port list view not initialized")

    # Step 5: Verify search and filter options are visible
    print()
    print("Step 5: Verifying search and filter options are visible...")
    if app.port_list_view is not None:
        # Check for search entry
        if hasattr(app.port_list_view, 'search_entry') and app.port_list_view.search_entry.winfo_exists():
            results['search_visible'] = True
            placeholder = app.port_list_view.search_entry.cget('placeholder_text')
            print(f"  [PASS] Search entry is visible (placeholder: '{placeholder}')")
        else:
            print(f"  [FAIL] Search entry not found")

        # Check for protocol filter
        if hasattr(app.port_list_view, 'protocol_menu') and app.port_list_view.protocol_menu.winfo_exists():
            results['filter_visible'] = True
            current_value = app.port_list_view.protocol_var.get()
            print(f"  [PASS] Protocol filter is visible (current: '{current_value}')")
        else:
            print(f"  [FAIL] Protocol filter not found")

        # Check for clear filters button
        if hasattr(app.port_list_view, 'clear_btn') and app.port_list_view.clear_btn.winfo_exists():
            print(f"  [PASS] Clear Filters button is visible")
        else:
            print(f"  [INFO] Clear Filters button not found (optional)")

        # Check for count label
        if hasattr(app.port_list_view, 'count_label') and app.port_list_view.count_label.winfo_exists():
            count_text = app.port_list_view.count_label.cget('text')
            print(f"  [PASS] Result count is visible: '{count_text}'")
        else:
            print(f"  [INFO] Result count label not found (optional)")

    # Clean up
    app.root.destroy()

    # Summary
    print()
    print("=== Summary ===")
    all_passed = all(results.values())
    for key, value in results.items():
        status = "PASS" if value else "FAIL"
        print(f"  {key}: [{status}]")

    print()
    if all_passed:
        print("RESULT: ALL TESTS PASSED - Feature #10 verified")
    else:
        print("RESULT: SOME TESTS FAILED")

    return all_passed


if __name__ == "__main__":
    success = test_port_list_navigation()
    sys.exit(0 if success else 1)
