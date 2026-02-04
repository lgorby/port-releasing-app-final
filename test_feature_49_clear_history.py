#!/usr/bin/env python
"""
Test Feature #49: Clear history option works

Steps:
1. Launch application
2. Perform actions to build history
3. Click clear history button
4. Verify history is emptied
5. Verify current command still displays
"""

import sys
import time
import customtkinter as ctk

# Add src to path
sys.path.insert(0, '.')

from src.app import PortManagerApp
from src.components.cli_panel import CLIPanel


def test_clear_history():
    """Test that clear history option works correctly."""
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

        # Verify clear button exists
        if not hasattr(cli_panel, 'clear_btn'):
            result["errors"].append("clear_btn not found in CLI panel")
            result["success"] = False
        else:
            result["info"].append("Clear history button found")
            # Check button is visible
            btn_info = cli_panel.clear_btn.grid_info()
            if not btn_info:
                result["errors"].append("clear_btn is not gridded (not visible)")
                result["success"] = False
            else:
                result["info"].append("Clear history button is visible")

        # Step 2: Perform actions to build history
        test_commands = [
            "taskkill /PID 1234",
            "taskkill /PID 5678",
            "netstat -ano | findstr :80",
            "kill -9 9012",
            "lsof -i :3000",
        ]

        for cmd in test_commands:
            cli_panel.add_command(cmd)
            app.root.update()
            time.sleep(0.05)

        result["info"].append(f"Added {len(test_commands)} commands to history")

        # Verify history is populated
        if len(cli_panel.history) != len(test_commands):
            result["errors"].append(f"Expected {len(test_commands)} commands in history, got: {len(cli_panel.history)}")
            result["success"] = False
        else:
            result["info"].append(f"History populated with {len(test_commands)} commands")

        # Verify display shows all commands
        history_children_before = cli_panel.history_frame.winfo_children()
        if len(history_children_before) != len(test_commands):
            result["errors"].append(f"Expected {len(test_commands)} items displayed, got: {len(history_children_before)}")
            result["success"] = False
        else:
            result["info"].append(f"History display shows {len(test_commands)} commands")

        # Record the current command (should be the last one added)
        current_cmd_before = cli_panel.current_command
        current_cmd_label_before = cli_panel.command_label.cget('text')
        expected_current = test_commands[-1]

        if current_cmd_before != expected_current:
            result["errors"].append(f"Current command should be '{expected_current}', got '{current_cmd_before}'")
            result["success"] = False
        else:
            result["info"].append(f"Current command set to: {current_cmd_before}")

        # Step 3: Click clear history button (simulate click via invoke)
        cli_panel.clear_btn.invoke()
        app.root.update()
        time.sleep(0.2)
        result["info"].append("Clear history button clicked")

        # Step 4: Verify history is emptied
        if len(cli_panel.history) != 0:
            result["errors"].append(f"History should be empty, got {len(cli_panel.history)} items")
            result["success"] = False
        else:
            result["info"].append("History list is empty")

        # Verify display is cleared
        history_children_after = cli_panel.history_frame.winfo_children()
        if len(history_children_after) != 0:
            result["errors"].append(f"Display should be empty, got {len(history_children_after)} widgets")
            result["success"] = False
        else:
            result["info"].append("History display is cleared")

        # Step 5: Verify current command still displays
        current_cmd_after = cli_panel.current_command
        current_cmd_label_after = cli_panel.command_label.cget('text')

        if current_cmd_after != current_cmd_before:
            result["errors"].append(f"Current command changed from '{current_cmd_before}' to '{current_cmd_after}'")
            result["success"] = False
        else:
            result["info"].append(f"Current command preserved: {current_cmd_after}")

        if current_cmd_label_after != current_cmd_label_before:
            result["errors"].append(f"Command label changed from '{current_cmd_label_before}' to '{current_cmd_label_after}'")
            result["success"] = False
        else:
            result["info"].append(f"Command label still shows: {current_cmd_label_after}")

        # Additional test: Verify can add new commands after clearing
        new_command = "taskkill /PID 9999"
        cli_panel.add_command(new_command)
        app.root.update()
        time.sleep(0.1)

        if len(cli_panel.history) != 1:
            result["errors"].append(f"After clearing and adding, should have 1 command, got {len(cli_panel.history)}")
            result["success"] = False
        else:
            result["info"].append("Can add new commands after clearing")

        # Verify clear_history method works directly
        cli_panel.clear_history()
        app.root.update()
        time.sleep(0.1)

        if len(cli_panel.history) != 0:
            result["errors"].append("clear_history() method didn't clear history")
            result["success"] = False
        else:
            result["info"].append("clear_history() method works correctly")

        # Close the app
        app.root.after(500, app.root.destroy)
        app.root.mainloop()

    except Exception as e:
        result["errors"].append(f"Exception: {str(e)}")
        result["success"] = False

    return result


if __name__ == "__main__":
    result = test_clear_history()

    if result["success"]:
        sys.stdout.write("PASS: Feature #49 - Clear history option works\n")
        for info in result["info"]:
            sys.stdout.write(f"  - {info}\n")
        sys.exit(0)
    else:
        sys.stdout.write("FAIL: Feature #49 - Clear history option works\n")
        for error in result["errors"]:
            sys.stdout.write(f"  ERROR: {error}\n")
        for info in result["info"]:
            sys.stdout.write(f"  INFO: {info}\n")
        sys.exit(1)
