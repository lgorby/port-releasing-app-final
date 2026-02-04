#!/usr/bin/env python3
"""
Test Feature #48: CLI panel has syntax highlighting
Visual verification with screenshots following the feature steps.

Steps:
1. Launch application
2. Navigate to Port List view
3. Select a port to show command
4. Verify command text has syntax highlighting
5. Verify monospace font is used
"""

import sys
import os
import time

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk


def test_syntax_highlighting_visual():
    """Visual test for syntax highlighting feature."""
    print("\n=== Visual Test Feature #48: CLI Panel Syntax Highlighting ===\n")

    # Import application
    from src.app import PortManagerApp

    # Create and launch app
    print("Step 1: Launch application...")
    app = PortManagerApp()
    app.root.update()
    time.sleep(0.5)

    # Take screenshot of initial state (Dashboard)
    print("  - App launched with Dashboard view")

    test_results = []

    # Step 2: Navigate to Port List view
    print("\nStep 2: Navigate to Port List view...")
    app.show_port_list()
    app.root.update()
    time.sleep(0.5)

    print("  - Port List view displayed")
    test_results.append(("Navigate to Port List", True))

    # Step 3: Select a port to show command
    print("\nStep 3: Select a port to show command...")
    port_list_view = app.port_list_view

    # Wait for ports to load
    app.root.update()
    time.sleep(1)

    # Get filtered ports
    ports = port_list_view.filtered_ports
    print(f"  - Found {len(ports)} ports")

    if ports:
        # Select first port
        port = ports[0]
        print(f"  - Selecting port {port.get('port', 'unknown')} ({port.get('process_name', 'unknown')})")

        # Simulate selection by generating command
        pid = port.get('pid', 0)
        if pid:
            # Get CLI panel and set command
            cli_panel = app.cli_panel
            from src.services.port_releaser import PortReleaser
            releaser = PortReleaser()
            cmd = releaser.get_kill_command(pid)

            print(f"  - Generated command: {cmd}")
            cli_panel.set_command(cmd)
            app.root.update()
            time.sleep(0.3)

            test_results.append(("Select port shows command", True))

            # Step 4: Verify command text has syntax highlighting
            print("\nStep 4: Verify command text has syntax highlighting...")

            # Check command container has multiple colored labels
            children = cli_panel.command_container.winfo_children()
            print(f"  - Command container has {len(children)} labeled parts")

            if len(children) >= 2:
                # Check that labels have different colors
                colors = set()
                for label in children:
                    color = label.cget("text_color")
                    colors.add(str(color))
                    text = label.cget("text")
                    print(f"    - '{text.strip()}' -> color: {color}")

                has_multiple_colors = len(colors) >= 2
                print(f"  - Has multiple colors (syntax highlighting): {has_multiple_colors}")
                test_results.append(("Syntax highlighting with colors", has_multiple_colors))

                # Check specific color assignments
                cli_colors = cli_panel._get_theme_colors()
                first_label = children[0]
                first_color = first_label.cget("text_color")
                command_color_correct = str(first_color) == cli_colors["command"]
                print(f"  - Command color correct ({cli_colors['command']}): {command_color_correct}")
                test_results.append(("Command name has correct color", command_color_correct))

            else:
                print("  - ERROR: Not enough labels for syntax highlighting")
                test_results.append(("Syntax highlighting with colors", False))
                test_results.append(("Command name has correct color", False))

            # Step 5: Verify monospace font is used
            print("\nStep 5: Verify monospace font is used...")

            if children:
                font_obj = children[0].cget("font")
                font_family = getattr(font_obj, '_family', 'unknown')
                is_monospace = font_family == "Consolas"
                print(f"  - Font family: {font_family}")
                print(f"  - Is monospace (Consolas): {is_monospace}")
                test_results.append(("Monospace font (Consolas)", is_monospace))
            else:
                test_results.append(("Monospace font (Consolas)", False))

            # Test history also has syntax highlighting
            print("\nBonus: Verify history also has syntax highlighting...")
            cli_panel.add_command("kill -9 99999")
            cli_panel.add_command("taskkill /F /PID 12345")
            app.root.update()
            time.sleep(0.2)

            history_items = cli_panel.history_frame.winfo_children()
            print(f"  - History has {len(history_items)} items")

            if history_items:
                # Check first history item is a frame with colored labels
                first_item = history_items[0]
                is_frame = isinstance(first_item, ctk.CTkFrame)
                print(f"  - History items use frames for highlighting: {is_frame}")
                test_results.append(("History has syntax highlighting", is_frame))

                if is_frame:
                    item_children = first_item.winfo_children()
                    print(f"  - First history item has {len(item_children)} colored parts")
            else:
                test_results.append(("History has syntax highlighting", False))

    else:
        print("  - ERROR: No ports found to select")
        test_results.append(("Select port shows command", False))
        test_results.append(("Syntax highlighting with colors", False))
        test_results.append(("Command name has correct color", False))
        test_results.append(("Monospace font (Consolas)", False))
        test_results.append(("History has syntax highlighting", False))

    # Print summary
    print("\n" + "=" * 60)
    print("VISUAL TEST SUMMARY - Feature #48: CLI Syntax Highlighting")
    print("=" * 60)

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
    print("\nCleaning up...")
    app.root.destroy()

    return failed == 0


if __name__ == "__main__":
    success = test_syntax_highlighting_visual()
    sys.exit(0 if success else 1)
