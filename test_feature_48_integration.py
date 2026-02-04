#!/usr/bin/env python3
"""
Integration test for Feature #48: CLI panel has syntax highlighting
Tests syntax highlighting in the context of the full application.
"""

import sys
import os
import time

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk


def test_integration():
    """Integration test for syntax highlighting."""
    results = []

    # Import and create app
    from src.app import PortManagerApp

    app = PortManagerApp()
    app.root.update()

    # Test 1: CLI panel exists
    cli_panel = app.cli_panel
    has_cli_panel = cli_panel is not None
    results.append(("CLI panel exists", has_cli_panel))

    # Test 2: CLI panel has syntax highlighting capability
    has_colors = hasattr(cli_panel, 'COLORS')
    results.append(("Has COLORS dict for highlighting", has_colors))

    has_parse = hasattr(cli_panel, '_parse_command')
    results.append(("Has _parse_command method", has_parse))

    has_create = hasattr(cli_panel, '_create_highlighted_command')
    results.append(("Has _create_highlighted_command method", has_create))

    # Test 3: Set a command and verify highlighting
    cli_panel.set_command("taskkill /PID 12345")
    app.root.update()

    children = cli_panel.command_container.winfo_children()
    has_multiple_parts = len(children) >= 2
    results.append(("Command split into multiple parts", has_multiple_parts))

    # Test 4: Check colors are different
    if len(children) >= 2:
        colors = [str(c.cget("text_color")) for c in children]
        has_different_colors = len(set(colors)) >= 2
        results.append(("Parts have different colors", has_different_colors))
    else:
        results.append(("Parts have different colors", False))

    # Test 5: Check monospace font
    if children:
        font = children[0].cget("font")
        is_consolas = getattr(font, '_family', '') == "Consolas"
        results.append(("Uses Consolas monospace font", is_consolas))
    else:
        results.append(("Uses Consolas monospace font", False))

    # Test 6: Add to history and verify highlighting there too
    cli_panel.add_command("kill -9 99999")
    app.root.update()

    history_items = cli_panel.history_frame.winfo_children()
    has_history = len(history_items) >= 1
    results.append(("History items created", has_history))

    if history_items:
        first_item = history_items[0]
        is_frame = isinstance(first_item, ctk.CTkFrame)
        results.append(("History uses frames for highlighting", is_frame))
    else:
        results.append(("History uses frames for highlighting", False))

    # Cleanup
    app.root.destroy()

    # Print results
    passed = sum(1 for _, r in results if r)
    total = len(results)

    for name, result in results:
        status = "PASS" if result else "FAIL"

    return passed == total


if __name__ == "__main__":
    success = test_integration()
    sys.exit(0 if success else 1)
