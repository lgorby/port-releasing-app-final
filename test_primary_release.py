#!/usr/bin/env python3
"""
Test Feature #37: Primary release method executes correctly

Verifies:
1. Launch application
2. Navigate to Port List view
3. Select a safe test port
4. Initiate release
5. Confirm in dialog
6. Verify primary method is tried (taskkill/kill)
7. Verify CLI panel shows the command used

Note: We use a mock approach to avoid actually killing processes during tests.
"""

import sys
import time
from unittest.mock import patch, MagicMock

# Add the project root to path
sys.path.insert(0, '.')


def test_primary_release_method():
    """Test primary release method is executed and shown in CLI panel."""
    import customtkinter as ctk
    from src.app import PortManagerApp
    from src.services.port_releaser import PortReleaser

    print("Test Feature #37: Primary release method executes correctly")
    print("=" * 60)

    # Track commands sent to CLI panel
    cli_commands = []

    def mock_add_command(cmd):
        cli_commands.append(cmd)
        print(f"       CLI Panel received: {cmd}")

    # Initialize app
    app = PortManagerApp()
    root = app.root

    # Override the on_command callback to track CLI commands
    original_on_command = app._add_command_to_history
    app._add_command_to_history = mock_add_command

    # Also update the port_list_view's callback if it exists
    app.show_port_list()
    root.update()

    if app.port_list_view:
        app.port_list_view.on_command = mock_add_command

    print("[STEP 1] Application launches without errors... PASS")

    # Step 2: Navigate to Port List view
    assert app.current_view == "port_list", "Should be on port_list view"
    print("[STEP 2] Navigate to Port List view... PASS")

    # Step 3: Select a port row
    port_list_view = app.port_list_view
    num_ports = len(port_list_view.filtered_ports)
    print(f"       Found {num_ports} ports")
    assert num_ports > 0, "Should have at least one port"

    # Find a "safe" port for testing (higher port number, likely user process)
    safe_port = None
    for port in port_list_view.filtered_ports:
        port_num = port.get("port", 0)
        if port_num > 1024 and port.get("process", "").lower() not in ["system", "svchost.exe"]:
            safe_port = port
            break

    if not safe_port:
        # Just use the first port for the test flow (we'll mock the release)
        safe_port = port_list_view.filtered_ports[0]

    # Find the index of the port in filtered_ports
    port_index = port_list_view.filtered_ports.index(safe_port)
    row_frame = port_list_view.row_frames[port_index]
    port_list_view._on_row_click(safe_port, row_frame)
    root.update()

    selected_pid = safe_port.get("pid", 0)
    selected_process = safe_port.get("process", "Unknown")
    print(f"[STEP 3] Select port: {safe_port.get('port')} ({selected_process}, PID: {selected_pid})... PASS")

    # Clear CLI commands from selection
    cli_commands.clear()

    # Step 4 & 5: Click release and confirm
    # Mock the PortReleaser.release method to avoid actually killing processes
    mock_result = (True, "Process terminated successfully", [f"taskkill /PID {selected_pid}"])

    with patch.object(PortReleaser, 'release', return_value=mock_result) as mock_release:
        # Click release button to open dialog
        port_list_view._on_release_click()
        root.update()
        time.sleep(0.2)
        root.update()

        # Verify dialog appeared
        assert hasattr(port_list_view, 'confirmation_dialog'), "Dialog should be created"
        dialog = port_list_view.confirmation_dialog
        print("[STEP 4] Click release button... PASS")

        # Simulate clicking Confirm
        dialog._on_confirm()
        root.update()
        time.sleep(0.2)
        root.update()

        print("[STEP 5] Confirm in dialog... PASS")

        # Step 6: Verify primary method was tried
        mock_release.assert_called_once()
        call_args = mock_release.call_args
        assert call_args[0][0] == selected_pid, f"Should try to kill PID {selected_pid}"
        print(f"[STEP 6] Primary method called with PID {selected_pid}... PASS")

    # Step 7: Verify CLI panel shows the command used
    print(f"       Commands sent to CLI: {cli_commands}")

    # Check that the primary command (taskkill on Windows, kill on Unix) was sent
    from src.utils.platform import get_platform
    os_type = get_platform()

    found_primary_cmd = False
    expected_cmd_part = "taskkill /PID" if os_type == "windows" else "kill "

    for cmd in cli_commands:
        if expected_cmd_part in cmd and str(selected_pid) in cmd:
            found_primary_cmd = True
            print(f"       Found primary command: {cmd}")
            break

    assert found_primary_cmd, f"CLI panel should show primary kill command containing '{expected_cmd_part}'"
    print("[STEP 7] CLI panel shows the command used... PASS")

    print("=" * 60)
    print("ALL TESTS PASSED - Feature #37 verified!")
    print("=" * 60)

    # Close the window
    root.after(500, root.destroy)
    try:
        root.mainloop()
    except:
        pass

    return True


if __name__ == "__main__":
    success = test_primary_release_method()
    sys.exit(0 if success else 1)
