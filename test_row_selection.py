#!/usr/bin/env python3
"""
Test Feature #19: Port list allows row selection

Verifies:
1. Launch application
2. Navigate to Port List view
3. Click on a port row
4. Verify row is visually highlighted as selected
5. Verify action buttons become available
"""

import sys
import time

# Add the project root to path
sys.path.insert(0, '.')


def test_row_selection():
    """Test row selection in port list view."""
    import customtkinter as ctk
    from src.app import PortManagerApp

    print("Test Feature #19: Port list allows row selection")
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

    # Step 3 & 4 & 5: Click on a port row and verify selection behavior
    port_list_view = app.port_list_view
    assert port_list_view is not None, "PortListView should be initialized"

    # Verify we have ports to test with
    num_ports = len(port_list_view.filtered_ports)
    print(f"       Found {num_ports} ports in the list")
    assert num_ports > 0, "Should have at least one port to test selection"

    # Check initial state
    assert port_list_view.selected_port is None, "No port should be selected initially"
    assert port_list_view.selected_row_frame is None, "No row frame should be selected initially"

    # Get release button initial state
    release_btn = port_list_view.release_btn
    assert release_btn.cget("state") == "disabled", "Release button should be disabled initially"
    print("[STEP 3] Initial state verified - no selection, button disabled... PASS")

    # Simulate clicking on the first row
    first_port = port_list_view.filtered_ports[0]
    first_row_frame = port_list_view.row_frames[0]

    # Simulate the click by calling the handler directly
    port_list_view._on_row_click(first_port, first_row_frame)
    root.update()

    # Verify selection happened
    assert port_list_view.selected_port == first_port, "First port should be selected"
    print("[STEP 4a] Click on port row - selected_port updated... PASS")

    # Verify visual highlight
    assert port_list_view.selected_row_frame == first_row_frame, "Selected row frame should be tracked"
    fg_color = first_row_frame.cget("fg_color")
    # Check if the row has the highlight color (blue #2196F3)
    # CustomTkinter returns colors in different formats, so check the value
    print(f"       Row fg_color after selection: {fg_color}")
    assert fg_color != "transparent", "Selected row should have a visible background color"
    print("[STEP 4b] Verify row is visually highlighted... PASS")

    # Verify action button becomes available
    assert release_btn.cget("state") == "normal", "Release button should be enabled after selection"
    print("[STEP 5] Action button (Release Port) becomes available... PASS")

    # Additional test: Select a different row and verify previous is unhighlighted
    if num_ports > 1:
        second_port = port_list_view.filtered_ports[1]
        second_row_frame = port_list_view.row_frames[1]

        # Click on second row
        port_list_view._on_row_click(second_port, second_row_frame)
        root.update()

        # Verify first row is now transparent (unhighlighted)
        first_fg_color = first_row_frame.cget("fg_color")
        print(f"       First row fg_color after deselection: {first_fg_color}")
        assert first_fg_color == "transparent", "Previous row should be unhighlighted"

        # Verify second row is highlighted
        second_fg_color = second_row_frame.cget("fg_color")
        print(f"       Second row fg_color after selection: {second_fg_color}")
        assert second_fg_color != "transparent", "New selected row should be highlighted"

        print("[BONUS] Selecting different row unhighlights previous row... PASS")

    print("=" * 60)
    print("ALL TESTS PASSED - Feature #19 verified!")
    print("=" * 60)

    # Close the window
    root.after(1000, root.destroy)
    try:
        root.mainloop()
    except:
        pass

    return True


if __name__ == "__main__":
    success = test_row_selection()
    sys.exit(0 if success else 1)
