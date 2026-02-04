#!/usr/bin/env python3
"""
Test Feature #8: Navigation bar displays all buttons

Verifies:
1. App title is displayed
2. Dashboard button is visible
3. Port List button is visible
4. Theme toggle is visible
5. Refresh button is visible
"""

import sys
sys.path.insert(0, '.')

import customtkinter as ctk
from src.components.navbar import NavigationBar


def test_navbar_elements():
    """Test that all navbar elements are present."""
    print("=== Feature #8: Navigation bar displays all buttons ===")
    print()

    # Create test window
    ctk.set_appearance_mode('dark')
    root = ctk.CTk()
    root.title('Navbar Test')
    root.geometry('1000x100')

    # Create navbar
    navbar = NavigationBar(
        root,
        on_dashboard_click=lambda: None,
        on_port_list_click=lambda: None,
        on_theme_toggle=lambda: None,
        on_refresh=lambda: None,
    )
    navbar.pack(fill='x', padx=10, pady=5)

    # Check for required elements
    results = {
        'title': False,
        'dashboard_btn': False,
        'port_list_btn': False,
        'theme_toggle': False,
        'refresh_btn': False,
    }

    # Check all widgets
    for widget in navbar.winfo_children():
        if isinstance(widget, ctk.CTkLabel):
            text = widget.cget('text')
            if 'Port Manager' in text:
                results['title'] = True
                print(f"[PASS] Step 2: App title is displayed: '{text}'")

        # Check frames for buttons
        if isinstance(widget, ctk.CTkFrame):
            for child in widget.winfo_children():
                if isinstance(child, ctk.CTkButton):
                    btn_text = child.cget('text')
                    if 'Dashboard' in btn_text:
                        results['dashboard_btn'] = True
                        print(f"[PASS] Step 3: Dashboard button is visible")
                    elif 'Port List' in btn_text:
                        results['port_list_btn'] = True
                        print(f"[PASS] Step 4: Port List button is visible")
                    elif 'Theme' in btn_text or 'Toggle' in btn_text:
                        results['theme_toggle'] = True
                        print(f"[PASS] Step 5: Theme toggle is visible: '{btn_text}'")
                    elif 'Refresh' in btn_text:
                        results['refresh_btn'] = True
                        print(f"[PASS] Step 6: Refresh button is visible")

    # Verify named attributes exist
    print()
    print("=== Additional Attribute Checks ===")
    if hasattr(navbar, 'dashboard_btn'):
        print(f"[PASS] navbar.dashboard_btn attribute exists")
    if hasattr(navbar, 'port_list_btn'):
        print(f"[PASS] navbar.port_list_btn attribute exists")
    if hasattr(navbar, 'theme_btn'):
        print(f"[PASS] navbar.theme_btn attribute exists")
    if hasattr(navbar, 'refresh_btn'):
        print(f"[PASS] navbar.refresh_btn attribute exists")

    root.destroy()

    # Summary
    print()
    print("=== Summary ===")
    all_passed = all(results.values())
    for key, value in results.items():
        status = "PASS" if value else "FAIL"
        print(f"  {key}: [{status}]")

    print()
    if all_passed:
        print("RESULT: ALL TESTS PASSED - Feature #8 verified")
    else:
        print("RESULT: SOME TESTS FAILED")

    return all_passed


if __name__ == "__main__":
    success = test_navbar_elements()
    sys.exit(0 if success else 1)
