#!/usr/bin/env python3
"""
Test Feature #48: CLI panel has syntax highlighting
Verify commands have visual formatting with monospace font.
"""

import sys
import os
import time

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from src.components.cli_panel import CLIPanel


def test_syntax_highlighting():
    """Test that CLI panel has syntax highlighting for commands."""
    print("\n=== Test Feature #48: CLI Panel Syntax Highlighting ===\n")

    # Create test window
    root = ctk.CTk()
    root.title("Test - CLI Syntax Highlighting")
    root.geometry("400x600")

    # Create CLI panel
    cli_panel = CLIPanel(root, width=350)
    cli_panel.pack(fill="both", expand=True, padx=10, pady=10)

    test_results = []

    # Step 1: Verify monospace font is used
    print("Step 1: Verify monospace font is used...")
    # Check that Consolas font is configured (check _family attribute of CTkFont)
    font_obj = cli_panel.command_label.cget("font")
    has_consolas = hasattr(font_obj, '_family') and font_obj._family == "Consolas"
    print(f"  - Command label has Consolas font: {has_consolas} (font family: {getattr(font_obj, '_family', 'unknown')})")
    test_results.append(("Monospace font (Consolas)", has_consolas))

    # Step 2: Verify COLORS dictionary exists for syntax highlighting
    print("\nStep 2: Verify syntax highlighting colors are defined...")
    has_colors = hasattr(cli_panel, 'COLORS')
    print(f"  - COLORS dictionary exists: {has_colors}")
    test_results.append(("COLORS dictionary exists", has_colors))

    if has_colors:
        has_light = "light" in cli_panel.COLORS
        has_dark = "dark" in cli_panel.COLORS
        print(f"  - Light mode colors: {has_light}")
        print(f"  - Dark mode colors: {has_dark}")
        test_results.append(("Light mode colors", has_light))
        test_results.append(("Dark mode colors", has_dark))

        # Check color types
        for mode in ["light", "dark"]:
            colors = cli_panel.COLORS.get(mode, {})
            has_command = "command" in colors
            has_flag = "flag" in colors
            has_value = "value" in colors
            print(f"  - {mode} mode: command={has_command}, flag={has_flag}, value={has_value}")
            test_results.append((f"{mode} mode has all color types", has_command and has_flag and has_value))

    # Step 3: Verify _parse_command method exists and works
    print("\nStep 3: Test command parsing...")
    has_parse = hasattr(cli_panel, '_parse_command')
    print(f"  - _parse_command method exists: {has_parse}")
    test_results.append(("_parse_command method exists", has_parse))

    if has_parse:
        # Test Windows command
        win_cmd = "taskkill /PID 12345"
        tokens = cli_panel._parse_command(win_cmd)
        print(f"  - Parse '{win_cmd}': {tokens}")

        # Verify tokens
        expected_types = ["command", "flag", "value"]
        actual_types = [t[1] for t in tokens]
        correct_parsing = actual_types == expected_types
        print(f"  - Token types correct: {correct_parsing} (expected {expected_types}, got {actual_types})")
        test_results.append(("Windows command parsed correctly", correct_parsing))

        # Test Unix command
        unix_cmd = "kill -9 12345"
        tokens = cli_panel._parse_command(unix_cmd)
        print(f"  - Parse '{unix_cmd}': {tokens}")

        expected_types = ["command", "flag", "value"]
        actual_types = [t[1] for t in tokens]
        correct_parsing = actual_types == expected_types
        print(f"  - Token types correct: {correct_parsing} (expected {expected_types}, got {actual_types})")
        test_results.append(("Unix command parsed correctly", correct_parsing))

    # Step 4: Verify _create_highlighted_command method exists
    print("\nStep 4: Test highlighted command creation...")
    has_create = hasattr(cli_panel, '_create_highlighted_command')
    print(f"  - _create_highlighted_command method exists: {has_create}")
    test_results.append(("_create_highlighted_command method exists", has_create))

    # Step 5: Test set_command with syntax highlighting
    print("\nStep 5: Test setting a command with syntax highlighting...")
    cli_panel.set_command("taskkill /PID 12345")

    # Process events
    root.update()
    time.sleep(0.1)

    # Check that command_container has children (highlighted labels)
    children = cli_panel.command_container.winfo_children()
    has_highlighted = len(children) == 3  # 3 tokens: taskkill, /PID, 12345
    print(f"  - Command container has {len(children)} children (expected 3)")
    test_results.append(("Command has highlighted labels", has_highlighted))

    # Check each label has correct color
    if len(children) >= 3:
        colors = cli_panel._get_theme_colors()

        # Check first label (command)
        label1 = children[0]
        color1 = label1.cget("text_color")
        expected_color1 = colors["command"]
        correct_color1 = str(color1) == str(expected_color1) or expected_color1 in str(color1)
        print(f"  - Command 'taskkill' color: {color1} (expected {expected_color1})")
        test_results.append(("Command has correct color", correct_color1))

        # Check second label (flag)
        label2 = children[1]
        color2 = label2.cget("text_color")
        expected_color2 = colors["flag"]
        correct_color2 = str(color2) == str(expected_color2) or expected_color2 in str(color2)
        print(f"  - Flag '/PID' color: {color2} (expected {expected_color2})")
        test_results.append(("Flag has correct color", correct_color2))

        # Check third label (value)
        label3 = children[2]
        color3 = label3.cget("text_color")
        expected_color3 = colors["value"]
        correct_color3 = str(color3) == str(expected_color3) or expected_color3 in str(color3)
        print(f"  - Value '12345' color: {color3} (expected {expected_color3})")
        test_results.append(("Value has correct color", correct_color3))

    # Step 6: Test history with syntax highlighting
    print("\nStep 6: Test history with syntax highlighting...")
    cli_panel.add_command("kill -15 99999")
    cli_panel.add_command("taskkill /F /PID 55555")
    root.update()
    time.sleep(0.1)

    history_children = cli_panel.history_frame.winfo_children()
    print(f"  - History frame has {len(history_children)} items (expected 2)")
    test_results.append(("History has highlighted items", len(history_children) >= 2))

    # Check that history items are frames (for syntax highlighting)
    if history_children:
        is_frame = isinstance(history_children[0], ctk.CTkFrame)
        print(f"  - History items are frames (for highlighting): {is_frame}")
        test_results.append(("History uses frames for highlighting", is_frame))

    # Print summary
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)

    passed = 0
    failed = 0
    for name, result in test_results:
        status = "PASS" if result else "FAIL"
        if result:
            passed += 1
        else:
            failed += 1
        print(f"  [{status}] {name}")

    print(f"\nTotal: {passed}/{len(test_results)} tests passed")

    # Cleanup
    root.destroy()

    return failed == 0


if __name__ == "__main__":
    success = test_syntax_highlighting()
    sys.exit(0 if success else 1)
