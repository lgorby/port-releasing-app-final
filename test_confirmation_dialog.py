#!/usr/bin/env python3
"""
Test Feature #36: Confirmation dialog appears before release

Verifies:
1. Launch application
2. Navigate to Port List view
3. Select a port row
4. Click release/kill button
5. Verify confirmation dialog appears
6. Verify dialog shows process name that will be killed
7. Verify Cancel button available
"""

import sys
import time

# Add the project root to path
sys.path.insert(0, '.')


def test_confirmation_dialog():
    """Test confirmation dialog for port release."""
    import customtkinter as ctk
    from src.app import PortManagerApp

    print("Test Feature #36: Confirmation dialog appears before release")
    print("=" * 60)

    # Initialize app
    app = PortManagerApp()
    root = app.root

    # Step 1: Application launches successfully
    print("[STEP 1] Application launches without errors... PASS")

    # Step 2: Navigate to Port List view
    app.show_port_list()
    root.update()
    time.sleep(0.5)
    root.update()

    assert app.current_view == "port_list", "Should be on port_list view"
    print("[STEP 2] Navigate to Port List view... PASS")

    # Step 3: Select a port row
    port_list_view = app.port_list_view
    assert port_list_view is not None, "PortListView should be initialized"

    num_ports = len(port_list_view.filtered_ports)
    print(f"       Found {num_ports} ports in the list")
    assert num_ports > 0, "Should have at least one port to test"

    # Select the first port
    first_port = port_list_view.filtered_ports[0]
    first_row_frame = port_list_view.row_frames[0]
    port_list_view._on_row_click(first_port, first_row_frame)
    root.update()

    assert port_list_view.selected_port == first_port, "First port should be selected"
    print("[STEP 3] Select a port row... PASS")

    # Store port details for later verification
    selected_process = first_port.get("process", "Unknown")
    selected_pid = first_port.get("pid", "?")
    selected_port_num = first_port.get("port", "?")
    print(f"       Selected: Port {selected_port_num}, Process: {selected_process}, PID: {selected_pid}")

    # Step 4: Click release button
    # This should open the confirmation dialog
    port_list_view._on_release_click()
    root.update()
    time.sleep(0.3)
    root.update()

    # Step 5: Verify confirmation dialog appears
    assert hasattr(port_list_view, 'confirmation_dialog'), "Confirmation dialog should be created"
    dialog = port_list_view.confirmation_dialog
    assert dialog is not None, "Dialog should exist"
    assert dialog.winfo_exists(), "Dialog window should be visible"
    print("[STEP 4&5] Click release button, confirmation dialog appears... PASS")

    # Step 6: Verify dialog shows process name that will be killed
    # Check dialog title
    dialog_title = dialog.title()
    print(f"       Dialog title: {dialog_title}")
    assert "Confirm" in dialog_title, "Dialog title should contain 'Confirm'"

    # Search for process name in dialog widgets
    found_process_info = False
    for child in dialog.winfo_children():
        for subchild in child.winfo_children():
            if isinstance(subchild, ctk.CTkLabel):
                label_text = subchild.cget("text")
                if selected_process in label_text or str(selected_pid) in label_text:
                    found_process_info = True
                    print(f"       Found process info in dialog: '{label_text}'")
                    break
        if found_process_info:
            break

    assert found_process_info, "Dialog should show process name/PID"
    print("[STEP 6] Dialog shows process name/PID... PASS")

    # Step 7: Verify Cancel button is available
    found_cancel = False
    for child in dialog.winfo_children():
        for subchild in child.winfo_children():
            if isinstance(subchild, ctk.CTkFrame):  # Button frame
                for btn in subchild.winfo_children():
                    if isinstance(btn, ctk.CTkButton):
                        btn_text = btn.cget("text")
                        if "Cancel" in btn_text:
                            found_cancel = True
                            print(f"       Found Cancel button: '{btn_text}'")
                            # Verify button is clickable
                            assert btn.cget("state") != "disabled", "Cancel button should be enabled"
                            break
            if found_cancel:
                break
        if found_cancel:
            break

    assert found_cancel, "Cancel button should be present"
    print("[STEP 7] Cancel button available... PASS")

    # Bonus: Test Cancel button works
    dialog._on_cancel()
    root.update()
    time.sleep(0.1)
    root.update()

    # Dialog should be destroyed after cancel
    dialog_destroyed = False
    try:
        dialog.winfo_exists()
        dialog_destroyed = not dialog.winfo_exists()
    except:
        dialog_destroyed = True

    assert dialog_destroyed, "Dialog should be closed after Cancel"
    print("[BONUS] Cancel button closes dialog... PASS")

    print("=" * 60)
    print("ALL TESTS PASSED - Feature #36 verified!")
    print("=" * 60)

    # Close the window
    root.after(500, root.destroy)
    try:
        root.mainloop()
    except:
        pass

    return True


if __name__ == "__main__":
    success = test_confirmation_dialog()
    sys.exit(0 if success else 1)
