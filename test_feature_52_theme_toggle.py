#!/usr/bin/env python3
"""
Test script to verify Feature #52: Theme toggle switches modes.

Steps:
1. Launch application
2. Note current theme
3. Click theme toggle
4. Verify theme changes immediately
5. Click toggle again
6. Verify theme reverts
"""

import sys
import os

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk


def test_theme_toggle():
    """Test that theme toggle switches modes correctly."""
    print("=" * 60)
    print("Testing Feature #52: Theme toggle switches modes")
    print("=" * 60)

    from src.app import PortManagerApp

    # Step 1: Launch application
    print("\n1. Launching application...")
    app = PortManagerApp()
    root = app.root

    # Step 2: Note current theme
    print("\n2. Noting current theme...")
    initial_mode = ctk.get_appearance_mode()
    print(f"   Initial theme: {initial_mode}")
    assert initial_mode in ["Light", "Dark"], f"Unexpected initial mode: {initial_mode}"
    print(f"   [OK] Initial theme is {initial_mode}")

    # Step 3: Click theme toggle
    print("\n3. Clicking theme toggle...")
    app.toggle_theme()
    root.update()

    # Step 4: Verify theme changes immediately
    print("\n4. Verifying theme changes immediately...")
    new_mode = ctk.get_appearance_mode()
    print(f"   New theme: {new_mode}")

    # Determine expected new mode
    if initial_mode == "Dark":
        expected_new_mode = "Light"
    else:
        expected_new_mode = "Dark"

    assert new_mode == expected_new_mode, f"Expected '{expected_new_mode}', got '{new_mode}'"
    print(f"   [OK] Theme changed from {initial_mode} to {new_mode}")

    # Step 5: Click toggle again
    print("\n5. Clicking toggle again...")
    app.toggle_theme()
    root.update()

    # Step 6: Verify theme reverts
    print("\n6. Verifying theme reverts...")
    reverted_mode = ctk.get_appearance_mode()
    print(f"   Reverted theme: {reverted_mode}")

    assert reverted_mode == initial_mode, f"Expected '{initial_mode}', got '{reverted_mode}'"
    print(f"   [OK] Theme reverted back to {initial_mode}")

    # Additional verification: Toggle multiple times to ensure consistency
    print("\n7. Verifying toggle consistency (multiple toggles)...")

    for i in range(4):
        before = ctk.get_appearance_mode()
        app.toggle_theme()
        root.update()
        after = ctk.get_appearance_mode()
        expected = "Light" if before == "Dark" else "Dark"
        assert after == expected, f"Toggle {i+1}: Expected '{expected}', got '{after}'"
        print(f"   Toggle {i+1}: {before} -> {after} [OK]")

    print("   [OK] Toggle consistency verified")

    # Verify navbar button is working
    print("\n8. Verifying navbar theme button exists and is clickable...")
    theme_btn = app.navbar.theme_btn
    assert theme_btn is not None, "Theme button not found in navbar"
    assert theme_btn.cget("text") == "Toggle Theme", f"Unexpected button text: {theme_btn.cget('text')}"
    print(f"   Button text: '{theme_btn.cget('text')}'")
    print("   [OK] Navbar theme button exists and is properly labeled")

    # Test clicking the navbar button directly
    print("\n9. Testing navbar button click...")
    before_mode = ctk.get_appearance_mode()
    app.navbar._on_theme_toggle()
    root.update()
    after_mode = ctk.get_appearance_mode()
    expected_after = "Light" if before_mode == "Dark" else "Dark"
    assert after_mode == expected_after, f"Navbar click: Expected '{expected_after}', got '{after_mode}'"
    print(f"   Navbar click: {before_mode} -> {after_mode} [OK]")

    # Auto-close after delay for automated testing
    def close_window():
        print("\n10. Closing test window...")
        root.destroy()
        print("    [OK] Window closed successfully")
        print("\n" + "=" * 60)
        print("Feature #52: Theme toggle switches modes - PASSED")
        print("=" * 60)

    root.after(2000, close_window)

    print("\n   Window will auto-close in 2 seconds...")
    print("   (Verify visually that theme toggles work)")

    root.mainloop()

    return True


if __name__ == "__main__":
    success = test_theme_toggle()
    sys.exit(0 if success else 1)
