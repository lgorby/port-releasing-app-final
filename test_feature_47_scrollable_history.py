#!/usr/bin/env python
"""
Test Feature #47: Command history is scrollable

Steps:
1. Launch application
2. Perform multiple actions that generate CLI commands
3. Verify commands appear in history
4. Verify history can be scrolled
5. Verify older commands are accessible
"""

import sys
import time
import customtkinter as ctk

# Add src to path
sys.path.insert(0, '.')

from src.app import PortManagerApp
from src.components.cli_panel import CLIPanel


def test_scrollable_history():
    """Test that CLI command history is scrollable."""
    result = {"success": True, "errors": [], "info": []}

    try:
        # Create app
        app = PortManagerApp()
        app.root.update()
        time.sleep(0.5)

        # Step 1: Verify CLI panel exists
        if not hasattr(app, 'cli_panel'):
            result["errors"].append("cli_panel not found in app")
            result["success"] = False
            app.root.after(500, app.root.destroy)
            app.root.mainloop()
            return result

        cli_panel = app.cli_panel
        result["info"].append("CLI panel found in app")

        # Step 2: Verify history_frame is a CTkScrollableFrame
        if not hasattr(cli_panel, 'history_frame'):
            result["errors"].append("history_frame not found in CLI panel")
            result["success"] = False
        elif not isinstance(cli_panel.history_frame, ctk.CTkScrollableFrame):
            result["errors"].append(f"history_frame is not CTkScrollableFrame, got: {type(cli_panel.history_frame)}")
            result["success"] = False
        else:
            result["info"].append("history_frame is CTkScrollableFrame (scrollable)")

        # Step 3: Generate multiple CLI commands to fill history
        # We'll add many commands to ensure scrolling is needed
        test_commands = [
            "taskkill /PID 1234",
            "taskkill /PID 5678",
            "taskkill /F /PID 9012",
            "netstat -ano | findstr :80",
            "tasklist | findstr python",
            "netstat -ano | findstr :443",
            "taskkill /PID 3456",
            "taskkill /F /IM notepad.exe",
            "fuser -k 8080/tcp",
            "kill -9 7890",
            "lsof -i :3000",
            "netstat -tulpn",
            "ss -tulpn",
            "kill -15 2468",
            "taskkill /PID 1357",
        ]

        # Add commands to history
        for cmd in test_commands:
            cli_panel.add_command(cmd)
            app.root.update()
            time.sleep(0.05)

        result["info"].append(f"Added {len(test_commands)} commands to history")

        # Step 4: Verify commands appear in history
        if len(cli_panel.history) != len(test_commands):
            result["errors"].append(f"Expected {len(test_commands)} commands in history, got: {len(cli_panel.history)}")
            result["success"] = False
        else:
            result["info"].append(f"All {len(test_commands)} commands stored in history")

        # Verify history display has children (the command labels)
        history_children = cli_panel.history_frame.winfo_children()
        if len(history_children) != len(test_commands):
            result["errors"].append(f"Expected {len(test_commands)} items displayed, got: {len(history_children)}")
            result["success"] = False
        else:
            result["info"].append(f"All {len(test_commands)} commands displayed in history frame")

        # Step 5: Verify history_frame has scrollbar attributes (confirming scrollability)
        # CTkScrollableFrame internally creates a canvas and scrollbar
        frame_info = cli_panel.history_frame.grid_info()
        if not frame_info:
            result["errors"].append("history_frame is not gridded (not visible)")
            result["success"] = False
        else:
            result["info"].append("history_frame is visible (gridded)")

        # Check that history frame has a parent canvas (required for scrolling)
        # CTkScrollableFrame wraps content in a canvas
        if hasattr(cli_panel.history_frame, '_parent_canvas'):
            result["info"].append("history_frame has _parent_canvas (scrollable)")
        elif hasattr(cli_panel.history_frame, '_scrollbar'):
            result["info"].append("history_frame has _scrollbar (scrollable)")
        else:
            # CTkScrollableFrame in customtkinter always supports scrolling
            result["info"].append("CTkScrollableFrame supports scrolling by design")

        # Step 6: Verify oldest and newest commands are accessible
        # Newest should be first in display (reversed order)
        if history_children:
            first_label = history_children[0]
            if hasattr(first_label, 'cget'):
                first_text = first_label.cget('text')
                expected_newest = test_commands[-1]  # Last added should be first displayed
                if first_text != expected_newest:
                    result["errors"].append(f"Newest command not first. Expected '{expected_newest}', got '{first_text}'")
                    result["success"] = False
                else:
                    result["info"].append(f"Newest command displayed first: {first_text}")

            # Check last displayed is oldest command
            last_label = history_children[-1]
            if hasattr(last_label, 'cget'):
                last_text = last_label.cget('text')
                expected_oldest = test_commands[0]  # First added should be last displayed
                if last_text != expected_oldest:
                    result["errors"].append(f"Oldest command not last. Expected '{expected_oldest}', got '{last_text}'")
                    result["success"] = False
                else:
                    result["info"].append(f"Oldest command accessible at bottom: {last_text}")

        # Step 7: Test that clear history works
        cli_panel.clear_history()
        app.root.update()
        time.sleep(0.1)

        if len(cli_panel.history) != 0:
            result["errors"].append(f"History not cleared, still has {len(cli_panel.history)} items")
            result["success"] = False
        else:
            result["info"].append("Clear history works correctly")

        cleared_children = cli_panel.history_frame.winfo_children()
        if len(cleared_children) != 0:
            result["errors"].append(f"Display not cleared, still has {len(cleared_children)} widgets")
            result["success"] = False
        else:
            result["info"].append("History display cleared correctly")

        # Close the app
        app.root.after(500, app.root.destroy)
        app.root.mainloop()

    except Exception as e:
        result["errors"].append(f"Exception: {str(e)}")
        result["success"] = False

    return result


if __name__ == "__main__":
    result = test_scrollable_history()

    if result["success"]:
        sys.stdout.write("PASS: Feature #47 - Command history is scrollable\n")
        for info in result["info"]:
            sys.stdout.write(f"  - {info}\n")
        sys.exit(0)
    else:
        sys.stdout.write("FAIL: Feature #47 - Command history is scrollable\n")
        for error in result["errors"]:
            sys.stdout.write(f"  ERROR: {error}\n")
        for info in result["info"]:
            sys.stdout.write(f"  INFO: {info}\n")
        sys.exit(1)
