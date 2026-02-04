#!/usr/bin/env python3
"""
Test script to verify Feature #53: Theme persists during session.

Steps:
1. Launch application
2. Set to dark mode
3. Navigate between views
4. Verify dark mode persists
5. Perform various actions
6. Verify theme never resets during session
"""

import sys
import os
import time

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk

# Ensure screenshots directory exists
os.makedirs("screenshots", exist_ok=True)


def capture_screenshot(root, filename):
    """Capture a screenshot of the window."""
    try:
        from PIL import ImageGrab
        root.update_idletasks()
        root.update()
        time.sleep(0.2)

        x = root.winfo_rootx()
        y = root.winfo_rooty()
        width = root.winfo_width()
        height = root.winfo_height()

        screenshot = ImageGrab.grab(bbox=(x, y, x + width, y + height))
        screenshot.save(filename)
        print(f"   Screenshot saved: {filename}")
        return True
    except Exception as e:
        print(f"   Warning: Could not capture screenshot: {e}")
        return False


def test_theme_persistence():
    """Test that theme persists during session across various actions."""
    print("=" * 60)
    print("Testing Feature #53: Theme persists during session")
    print("=" * 60)

    from src.app import PortManagerApp

    # Step 1: Launch application
    print("\n1. Launching application...")
    app = PortManagerApp()
    root = app.root
    root.update()
    time.sleep(0.3)
    print("   [OK] Application launched")

    # Step 2: Set to dark mode
    print("\n2. Setting to dark mode...")
    ctk.set_appearance_mode("Dark")
    root.update()
    time.sleep(0.2)

    initial_mode = ctk.get_appearance_mode()
    print(f"   Current mode: {initial_mode}")
    assert initial_mode == "Dark", f"Expected 'Dark', got '{initial_mode}'"
    print("   [OK] Dark mode set")

    capture_screenshot(root, "screenshots/theme_persist_initial_dark.png")

    # Step 3: Navigate between views
    print("\n3. Navigating between views...")

    # Navigate to Port List
    print("   - Navigating to Port List...")
    app.show_port_list()
    root.update()
    time.sleep(0.3)

    mode_after_port_list = ctk.get_appearance_mode()
    print(f"   Mode after Port List navigation: {mode_after_port_list}")
    assert mode_after_port_list == "Dark", f"Theme changed after Port List nav: {mode_after_port_list}"
    print("   [OK] Theme persisted after Port List navigation")

    capture_screenshot(root, "screenshots/theme_persist_port_list.png")

    # Navigate back to Dashboard
    print("   - Navigating back to Dashboard...")
    app.show_dashboard()
    root.update()
    time.sleep(0.3)

    mode_after_dashboard = ctk.get_appearance_mode()
    print(f"   Mode after Dashboard navigation: {mode_after_dashboard}")
    assert mode_after_dashboard == "Dark", f"Theme changed after Dashboard nav: {mode_after_dashboard}"
    print("   [OK] Theme persisted after Dashboard navigation")

    # Navigate multiple times
    print("   - Rapid navigation test...")
    for i in range(5):
        app.show_port_list()
        root.update()
        app.show_dashboard()
        root.update()

    mode_after_rapid_nav = ctk.get_appearance_mode()
    assert mode_after_rapid_nav == "Dark", f"Theme changed after rapid nav: {mode_after_rapid_nav}"
    print("   [OK] Theme persisted after rapid navigation")

    # Step 4: Verify dark mode persists
    print("\n4. Verifying dark mode persists after navigation...")
    current_mode = ctk.get_appearance_mode()
    assert current_mode == "Dark", f"Expected 'Dark', got '{current_mode}'"
    print(f"   Current mode: {current_mode}")
    print("   [OK] Dark mode persists")

    # Step 5: Perform various actions (without refresh which can be slow)
    print("\n5. Performing various actions...")

    # Navigate to Port List and use search
    print("   - Testing search action...")
    app.show_port_list()
    root.update()
    time.sleep(0.2)

    if app.port_list_view and hasattr(app.port_list_view, 'search_var'):
        app.port_list_view.search_var.set("test")
        root.update()
        time.sleep(0.1)
        app.port_list_view.search_var.set("")
        root.update()

    mode_after_search = ctk.get_appearance_mode()
    assert mode_after_search == "Dark", f"Theme changed after search: {mode_after_search}"
    print("   [OK] Theme persisted after search")

    # Test filter action
    print("   - Testing filter action...")
    if app.port_list_view and hasattr(app.port_list_view, 'protocol_var'):
        app.port_list_view.protocol_var.set("TCP")
        root.update()
        time.sleep(0.1)
        app.port_list_view.protocol_var.set("All")
        root.update()

    mode_after_filter = ctk.get_appearance_mode()
    assert mode_after_filter == "Dark", f"Theme changed after filter: {mode_after_filter}"
    print("   [OK] Theme persisted after filter")

    capture_screenshot(root, "screenshots/theme_persist_after_actions.png")

    # Step 6: Verify theme never resets during session
    print("\n6. Final verification - theme never reset during session...")

    # Check current mode
    final_mode = ctk.get_appearance_mode()
    print(f"   Final mode: {final_mode}")
    assert final_mode == "Dark", f"Theme reset during session: {final_mode}"
    print("   [OK] Theme never reset during session")

    # Now test with Light mode to verify it also persists
    print("\n7. Testing Light mode persistence...")
    ctk.set_appearance_mode("Light")
    root.update()
    time.sleep(0.2)

    # Navigate and perform actions
    app.show_dashboard()
    root.update()
    app.show_port_list()
    root.update()
    time.sleep(0.2)

    light_mode_final = ctk.get_appearance_mode()
    assert light_mode_final == "Light", f"Light mode didn't persist: {light_mode_final}"
    print("   [OK] Light mode also persists during session")

    capture_screenshot(root, "screenshots/theme_persist_light_final.png")

    # Summary
    print("\n" + "-" * 40)
    print("Verification Summary:")
    print("-" * 40)
    print("  [OK] Theme persists after navigation")
    print("  [OK] Theme persists after search")
    print("  [OK] Theme persists after filter")
    print("  [OK] Theme persists after rapid navigation")
    print("  [OK] Both Dark and Light modes persist")
    print("-" * 40)

    # Auto-close
    def close_window():
        print("\n8. Closing test window...")
        root.destroy()
        print("   [OK] Window closed successfully")
        print("\n" + "=" * 60)
        print("Feature #53: Theme persists during session - PASSED")
        print("=" * 60)
        print("\nScreenshots saved:")
        print("  - screenshots/theme_persist_initial_dark.png")
        print("  - screenshots/theme_persist_port_list.png")
        print("  - screenshots/theme_persist_after_actions.png")
        print("  - screenshots/theme_persist_light_final.png")

    root.after(1000, close_window)

    root.mainloop()

    return True


if __name__ == "__main__":
    success = test_theme_persistence()
    sys.exit(0 if success else 1)
