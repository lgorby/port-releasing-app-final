#!/usr/bin/env python
"""
Test Feature #46: Copy command to clipboard works

Steps:
1. Launch application
2. Navigate to Port List view
3. Select a port to display a command
4. Click copy button
5. Verify command is copied to clipboard
6. Paste in external app to confirm (simulated via clipboard read)
"""

import sys
import time
import customtkinter as ctk

# Add src to path
sys.path.insert(0, '.')

from src.app import PortManagerApp


def test_copy_to_clipboard():
    """Test that copy button copies command to clipboard."""
    result = {"success": True, "errors": [], "info": []}

    try:
        # Create app
        app = PortManagerApp()
        app.root.update()
        time.sleep(0.5)

        # Step 1: Verify CLI panel exists and has copy button
        if not hasattr(app, 'cli_panel'):
            result["errors"].append("cli_panel not found in app")
            result["success"] = False
            app.root.after(500, app.root.destroy)
            app.root.mainloop()
            return result

        cli_panel = app.cli_panel
        result["info"].append("CLI panel found in app")

        # Verify copy button exists
        if not hasattr(cli_panel, 'copy_btn'):
            result["errors"].append("copy_btn not found in CLI panel")
            result["success"] = False
        else:
            result["info"].append("Copy button found")
            # Check button is visible
            btn_info = cli_panel.copy_btn.grid_info()
            if not btn_info:
                result["errors"].append("copy_btn is not gridded (not visible)")
                result["success"] = False
            else:
                result["info"].append("Copy button is visible")

        # Step 2: Navigate to Port List view
        app.show_port_list()
        app.root.update()
        time.sleep(0.5)

        if app.current_view != "port_list":
            result["errors"].append(f"Should be on port_list view, got: {app.current_view}")
            result["success"] = False
        else:
            result["info"].append("Navigated to Port List view")

        # Step 3: Select a port to display a command
        # The Port List view should have rows that can be selected
        port_list_view = app.port_list_view

        if not port_list_view:
            result["errors"].append("port_list_view is None")
            result["success"] = False
            app.root.after(500, app.root.destroy)
            app.root.mainloop()
            return result

        # Check if we have ports to select
        if not hasattr(port_list_view, 'ports') or len(port_list_view.ports) == 0:
            result["errors"].append("No ports available to select")
            result["success"] = False
            app.root.after(500, app.root.destroy)
            app.root.mainloop()
            return result

        result["info"].append(f"Found {len(port_list_view.ports)} ports")

        # Select the first port
        first_port = port_list_view.ports[0]
        port_number = first_port.get('port', 'unknown')
        pid = first_port.get('pid', 'unknown')
        result["info"].append(f"Selecting port {port_number} (PID: {pid})")

        # Simulate row selection by calling the selection callback
        # The method is _on_row_click and requires both port and row_frame
        if hasattr(port_list_view, '_on_row_click') and hasattr(port_list_view, 'row_frames'):
            # Get the first row frame (index 0)
            if 0 in port_list_view.row_frames:
                row_frame = port_list_view.row_frames[0]
                port_list_view._on_row_click(first_port, row_frame)
                app.root.update()
                time.sleep(0.2)
            else:
                result["errors"].append("row_frames[0] not found")
                result["success"] = False
        else:
            result["errors"].append("_on_row_click method or row_frames not found")
            result["success"] = False

        # Verify a command is now displayed in CLI panel
        current_command = cli_panel.current_command
        if not current_command or current_command == "No command selected":
            result["errors"].append(f"No command displayed after selection: '{current_command}'")
            result["success"] = False
        else:
            result["info"].append(f"Command displayed: {current_command}")

        # Step 4: Click copy button (simulate click via invoke)
        # First, clear the clipboard to ensure clean test
        app.root.clipboard_clear()
        app.root.update()

        cli_panel.copy_btn.invoke()
        app.root.update()
        time.sleep(0.2)
        result["info"].append("Copy button clicked")

        # Step 5: Verify command is copied to clipboard
        try:
            clipboard_content = app.root.clipboard_get()

            if clipboard_content == current_command:
                result["info"].append(f"Clipboard contains correct command: {clipboard_content}")
            else:
                result["errors"].append(f"Clipboard mismatch. Expected: '{current_command}', Got: '{clipboard_content}'")
                result["success"] = False
        except Exception as e:
            result["errors"].append(f"Could not read clipboard: {str(e)}")
            result["success"] = False

        # Additional test: Test copy with different command
        test_command_2 = "netstat -ano | findstr :443"
        cli_panel.set_command(test_command_2)
        app.root.update()
        time.sleep(0.1)

        cli_panel.copy_btn.invoke()
        app.root.update()
        time.sleep(0.1)

        try:
            clipboard_content_2 = app.root.clipboard_get()
            if clipboard_content_2 == test_command_2:
                result["info"].append(f"Second copy test passed: {test_command_2}")
            else:
                result["errors"].append(f"Second copy failed. Expected: '{test_command_2}', Got: '{clipboard_content_2}'")
                result["success"] = False
        except Exception as e:
            result["errors"].append(f"Could not read clipboard on second test: {str(e)}")
            result["success"] = False

        # Test that empty command doesn't cause error
        cli_panel.set_command("")
        app.root.update()
        cli_panel.copy_btn.invoke()
        app.root.update()
        result["info"].append("Empty command copy handled without error")

        # Test the _on_command_copy callback directly
        test_direct = "direct copy test"
        app._on_command_copy(test_direct)
        app.root.update()
        time.sleep(0.1)

        try:
            clipboard_direct = app.root.clipboard_get()
            if clipboard_direct == test_direct:
                result["info"].append("Direct callback copy works correctly")
            else:
                result["errors"].append(f"Direct callback failed. Expected: '{test_direct}', Got: '{clipboard_direct}'")
                result["success"] = False
        except Exception as e:
            result["errors"].append(f"Could not read clipboard on direct test: {str(e)}")
            result["success"] = False

        # Close the app
        app.root.after(500, app.root.destroy)
        app.root.mainloop()

    except Exception as e:
        result["errors"].append(f"Exception: {str(e)}")
        result["success"] = False

    return result


if __name__ == "__main__":
    result = test_copy_to_clipboard()

    if result["success"]:
        sys.stdout.write("PASS: Feature #46 - Copy command to clipboard works\n")
        for info in result["info"]:
            sys.stdout.write(f"  - {info}\n")
        sys.exit(0)
    else:
        sys.stdout.write("FAIL: Feature #46 - Copy command to clipboard works\n")
        for error in result["errors"]:
            sys.stdout.write(f"  ERROR: {error}\n")
        for info in result["info"]:
            sys.stdout.write(f"  INFO: {info}\n")
        sys.exit(1)
