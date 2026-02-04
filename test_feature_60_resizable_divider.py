#!/usr/bin/env python
"""
Test for Feature #60: Resizable CLI command pane with drag handle.

This test verifies:
1. Draggable divider exists between main content and CLI panel
2. Visible drag handle is present
3. Divider supports horizontal resizing
4. Min/max width constraints are enforced
5. Panel content reflows correctly when resized
"""

import sys
import time
import threading

# Test imports
try:
    import customtkinter as ctk
    from src.app import PortManagerApp
    from src.components.dialogs import ResizableDivider
    print("[PASS] All imports successful")
except ImportError as e:
    print(f"[FAIL] Import error: {e}")
    sys.exit(1)


def test_resizable_divider_component():
    """Test the ResizableDivider component exists and works."""
    print("\n--- Testing ResizableDivider Component ---")

    # Create test window
    root = ctk.CTk()
    root.geometry("800x600")

    resize_values = []

    def on_resize(width):
        resize_values.append(width)

    # Create divider
    divider = ResizableDivider(
        root,
        on_resize=on_resize,
        min_panel_width=200,
        max_panel_width=600,
        initial_width=300,
    )
    divider.pack(fill="y", expand=True)

    root.update()
    time.sleep(0.1)

    # Test 1: Divider exists
    assert divider is not None, "Divider should exist"
    print("[PASS] ResizableDivider created successfully")

    # Test 2: Handle frame exists
    assert hasattr(divider, 'handle_frame'), "Divider should have handle_frame"
    assert divider.handle_frame is not None, "Handle frame should exist"
    print("[PASS] Visible drag handle exists")

    # Test 3: Check initial width
    assert divider.get_panel_width() == 300, f"Initial width should be 300, got {divider.get_panel_width()}"
    print("[PASS] Initial panel width is correct (300)")

    # Test 4: Test min constraint
    divider.set_panel_width(100)  # Below min
    assert divider.get_panel_width() == 200, f"Width should be clamped to min 200, got {divider.get_panel_width()}"
    print("[PASS] Minimum width constraint enforced (200)")

    # Test 5: Test max constraint
    divider.set_panel_width(800)  # Above max
    assert divider.get_panel_width() == 600, f"Width should be clamped to max 600, got {divider.get_panel_width()}"
    print("[PASS] Maximum width constraint enforced (600)")

    # Test 6: Test callback is called
    initial_callback_count = len(resize_values)
    divider.set_panel_width(400)
    assert len(resize_values) > initial_callback_count, "Callback should be called on resize"
    assert resize_values[-1] == 400, f"Callback should receive correct width, got {resize_values[-1]}"
    print("[PASS] Resize callback is called with correct width")

    # Test 7: Cursor should be resize cursor
    cursor = divider.cget("cursor")
    assert cursor == "sb_h_double_arrow", f"Cursor should be resize cursor, got {cursor}"
    print("[PASS] Divider has resize cursor")

    root.destroy()
    print("\n[PASS] All ResizableDivider component tests passed!")
    return True


def test_app_integration():
    """Test that the resizable divider is integrated into the app."""
    print("\n--- Testing App Integration ---")

    app = PortManagerApp()

    # Test 1: App has divider
    assert hasattr(app, 'divider'), "App should have divider attribute"
    assert isinstance(app.divider, ResizableDivider), "App divider should be ResizableDivider"
    print("[PASS] App has ResizableDivider integrated")

    # Test 2: App has main_container
    assert hasattr(app, 'main_container'), "App should have main_container"
    print("[PASS] App has main container for layout")

    # Test 3: Divider is visible (has grid info)
    grid_info = app.divider.grid_info()
    assert grid_info, "Divider should be gridded"
    assert grid_info['column'] == 1, "Divider should be in column 1"
    print("[PASS] Divider is visible in correct position")

    # Test 4: CLI panel width settings exist
    assert hasattr(app, 'cli_panel_width'), "App should have cli_panel_width"
    assert hasattr(app, 'cli_min_width'), "App should have cli_min_width"
    assert hasattr(app, 'cli_max_width'), "App should have cli_max_width"
    print("[PASS] CLI panel width settings exist")

    # Test 5: Default width settings are reasonable
    assert app.cli_min_width == 200, f"Min width should be 200, got {app.cli_min_width}"
    assert app.cli_max_width == 600, f"Max width should be 600, got {app.cli_max_width}"
    assert app.cli_panel_width == 300, f"Initial width should be 300, got {app.cli_panel_width}"
    print("[PASS] Width constraints are set correctly (200-600, initial 300)")

    # Test 6: Test resize callback works
    initial_width = app.cli_panel_width
    app._on_cli_panel_resize(400)
    assert app.cli_panel_width == 400, f"Width should update to 400, got {app.cli_panel_width}"
    print("[PASS] Resize callback updates panel width")

    # Test 7: CLI panel has update_width method
    assert hasattr(app.cli_panel, 'update_width'), "CLI panel should have update_width method"
    print("[PASS] CLI panel has update_width method for content reflow")

    app.root.destroy()
    print("\n[PASS] All app integration tests passed!")
    return True


def test_cli_panel_reflow():
    """Test that CLI panel content reflows when resized."""
    print("\n--- Testing CLI Panel Content Reflow ---")

    app = PortManagerApp()
    app.root.update()

    # Get initial wraplength
    initial_wraplength = app.cli_panel.command_label.cget("wraplength")
    print(f"Initial command label wraplength: {initial_wraplength}")

    # Resize to larger width
    app._on_cli_panel_resize(500)
    app.root.update()

    new_wraplength = app.cli_panel.command_label.cget("wraplength")
    print(f"New command label wraplength after resize to 500: {new_wraplength}")

    # The wraplength should have increased
    assert new_wraplength > initial_wraplength, "Wraplength should increase when panel is wider"
    print("[PASS] Command label wraplength increases with panel width")

    # Resize to smaller width
    app._on_cli_panel_resize(250)
    app.root.update()

    smaller_wraplength = app.cli_panel.command_label.cget("wraplength")
    print(f"Command label wraplength after resize to 250: {smaller_wraplength}")

    assert smaller_wraplength < new_wraplength, "Wraplength should decrease when panel is narrower"
    print("[PASS] Command label wraplength decreases with panel width")

    app.root.destroy()
    print("\n[PASS] All content reflow tests passed!")
    return True


def test_visual_appearance():
    """Test the visual appearance of the divider."""
    print("\n--- Testing Visual Appearance ---")

    app = PortManagerApp()
    app.root.update()

    # Test 1: Divider is positioned between content and CLI panel
    divider_grid = app.divider.grid_info()
    content_grid = app.content_frame.grid_info()
    cli_grid = app.cli_panel.grid_info()

    assert int(content_grid['column']) < int(divider_grid['column']) < int(cli_grid['column']), \
        "Divider should be between content and CLI panel"
    print("[PASS] Divider is positioned between content and CLI panel")

    # Test 2: Handle frame has visible color
    handle_fg = app.divider.handle_frame.cget("fg_color")
    assert handle_fg is not None, "Handle should have foreground color"
    print(f"[PASS] Handle has visible color: {handle_fg}")

    # Test 3: Divider width is reasonable (8 pixels)
    divider_width = app.divider.cget("width")
    assert divider_width == 8, f"Divider width should be 8, got {divider_width}"
    print("[PASS] Divider has appropriate width for dragging")

    # Test 4: Handle frame is larger for better discoverability
    handle_height = app.divider.handle_frame.cget("height")
    assert handle_height >= 40, f"Handle height should be at least 40 for visibility, got {handle_height}"
    print(f"[PASS] Handle has sufficient height for discoverability: {handle_height}px")

    app.root.destroy()
    print("\n[PASS] All visual appearance tests passed!")
    return True


def main():
    """Run all tests."""
    print("=" * 60)
    print("Feature #60: Resizable CLI Command Pane with Drag Handle")
    print("=" * 60)

    all_passed = True

    try:
        if not test_resizable_divider_component():
            all_passed = False
    except Exception as e:
        print(f"[FAIL] ResizableDivider component test failed: {e}")
        all_passed = False

    try:
        if not test_app_integration():
            all_passed = False
    except Exception as e:
        print(f"[FAIL] App integration test failed: {e}")
        all_passed = False

    try:
        if not test_cli_panel_reflow():
            all_passed = False
    except Exception as e:
        print(f"[FAIL] Content reflow test failed: {e}")
        all_passed = False

    try:
        if not test_visual_appearance():
            all_passed = False
    except Exception as e:
        print(f"[FAIL] Visual appearance test failed: {e}")
        all_passed = False

    print("\n" + "=" * 60)
    if all_passed:
        print("ALL TESTS PASSED!")
        print("Feature #60: Resizable CLI command pane with drag handle - VERIFIED")
    else:
        print("SOME TESTS FAILED")
    print("=" * 60)

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
