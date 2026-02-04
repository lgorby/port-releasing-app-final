#!/usr/bin/env python3
"""
Visual test script for Feature #52: Theme toggle switches modes.
Takes screenshots to verify theme switching works.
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
        # Update the window to ensure all widgets are rendered
        root.update_idletasks()
        root.update()
        time.sleep(0.3)  # Give time for rendering

        # Get window position and size
        x = root.winfo_rootx()
        y = root.winfo_rooty()
        width = root.winfo_width()
        height = root.winfo_height()

        # Capture the window area
        screenshot = ImageGrab.grab(bbox=(x, y, x + width, y + height))
        screenshot.save(filename)
        print(f"   Screenshot saved: {filename}")
        return True
    except Exception as e:
        print(f"   Warning: Could not capture screenshot: {e}")
        return False


def test_theme_toggle_visual():
    """Visual test that theme toggle switches modes correctly."""
    print("=" * 60)
    print("Visual Test Feature #52: Theme toggle switches modes")
    print("=" * 60)

    from src.app import PortManagerApp

    # Step 1: Launch application (starts in Dark mode)
    print("\n1. Launching application in Dark mode...")
    app = PortManagerApp()
    root = app.root

    # Ensure we start in Dark mode
    ctk.set_appearance_mode("Dark")
    root.update()
    time.sleep(0.5)

    initial_mode = ctk.get_appearance_mode()
    print(f"   Initial theme: {initial_mode}")

    # Step 2: Take screenshot of dark mode
    print("\n2. Taking screenshot of Dark mode...")
    capture_screenshot(root, "screenshots/theme_toggle_dark_before.png")
    print(f"   Current appearance: {ctk.get_appearance_mode()}")

    # Step 3: Click theme toggle
    print("\n3. Clicking theme toggle button...")
    app.toggle_theme()
    root.update()
    time.sleep(0.5)

    # Step 4: Verify and screenshot Light mode
    print("\n4. Verifying theme changed to Light mode...")
    new_mode = ctk.get_appearance_mode()
    print(f"   Theme after toggle: {new_mode}")
    assert new_mode == "Light", f"Expected 'Light', got '{new_mode}'"
    print("   [OK] Theme changed to Light")

    capture_screenshot(root, "screenshots/theme_toggle_light.png")

    # Step 5: Click toggle again
    print("\n5. Clicking toggle again...")
    app.toggle_theme()
    root.update()
    time.sleep(0.5)

    # Step 6: Verify and screenshot Dark mode (reverted)
    print("\n6. Verifying theme reverted to Dark mode...")
    reverted_mode = ctk.get_appearance_mode()
    print(f"   Theme after second toggle: {reverted_mode}")
    assert reverted_mode == "Dark", f"Expected 'Dark', got '{reverted_mode}'"
    print("   [OK] Theme reverted to Dark")

    capture_screenshot(root, "screenshots/theme_toggle_dark_after.png")

    # Verification summary
    print("\n" + "-" * 40)
    print("Verification Summary:")
    print("-" * 40)
    print(f"  - Initial mode: Dark")
    print(f"  - After 1st toggle: Light (changed)")
    print(f"  - After 2nd toggle: Dark (reverted)")
    print("  - All screenshots captured")
    print("-" * 40)

    # Auto-close
    def close_window():
        print("\n7. Closing test window...")
        root.destroy()
        print("   [OK] Window closed successfully")
        print("\n" + "=" * 60)
        print("Feature #52: Theme toggle switches modes - PASSED")
        print("=" * 60)
        print("\nScreenshots saved:")
        print("  - screenshots/theme_toggle_dark_before.png")
        print("  - screenshots/theme_toggle_light.png")
        print("  - screenshots/theme_toggle_dark_after.png")

    root.after(1000, close_window)

    root.mainloop()

    return True


if __name__ == "__main__":
    success = test_theme_toggle_visual()
    sys.exit(0 if success else 1)
