#!/usr/bin/env python3
"""
Visual test for Feature #73: Network connection details

Takes screenshots of the connection details functionality.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
import time


def test_visual():
    """Run visual test for connection details."""
    from src.app import PortManagerApp

    # Create app
    app = PortManagerApp()
    app.root.geometry("1400x800")

    # Wait for initial scan
    app.root.update()
    time.sleep(1)
    app.root.update()

    # Navigate to port list view
    if hasattr(app, 'show_port_list'):
        app.show_port_list()
        app.root.update()
        time.sleep(0.5)

    # Take screenshot of port list with Conns column
    screenshot_dir = os.path.join(os.path.dirname(__file__), "screenshots")
    os.makedirs(screenshot_dir, exist_ok=True)

    # Screenshot 1: Port list with Conns column visible
    screenshot_path = os.path.join(screenshot_dir, "feature_73_port_list_conns.png")

    try:
        # Try PIL screenshot
        from PIL import ImageGrab
        import pyautogui

        # Get window position
        app.root.update_idletasks()
        x = app.root.winfo_rootx()
        y = app.root.winfo_rooty()
        w = app.root.winfo_width()
        h = app.root.winfo_height()

        # Capture the window
        img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
        img.save(screenshot_path)
        print(f"Screenshot saved: {screenshot_path}")
    except ImportError:
        print("PIL not available, skipping screenshot")

    # Find a port with multiple connections to click on
    if hasattr(app, 'port_list_view') and app.port_list_view:
        plv = app.port_list_view

        # Find port with highest connection count
        best_port = None
        best_count = 0
        best_index = -1

        for i, port in enumerate(plv.filtered_ports):
            conn_count = port.get("connection_count", 0)
            if conn_count > best_count:
                best_count = conn_count
                best_port = port
                best_index = i

        if best_port and best_count > 1:
            print(f"Found port {best_port.get('port')} with {best_count} connections")

            # Show connection details dialog
            from src.components.dialogs import ConnectionDetailsDialog

            dialog = ConnectionDetailsDialog(
                app.root,
                port_num=best_port.get("port", 0),
                protocol=best_port.get("protocol", "TCP"),
                process_name=best_port.get("process", "Unknown"),
                connections=best_port.get("connections", []),
            )

            app.root.update()
            time.sleep(0.5)

            # Screenshot 2: Connection details dialog
            screenshot_path2 = os.path.join(screenshot_dir, "feature_73_connection_dialog.png")
            try:
                from PIL import ImageGrab

                # Get dialog position
                dialog.update_idletasks()
                dx = dialog.winfo_rootx()
                dy = dialog.winfo_rooty()
                dw = dialog.winfo_width()
                dh = dialog.winfo_height()

                img = ImageGrab.grab(bbox=(dx, dy, dx + dw, dy + dh))
                img.save(screenshot_path2)
                print(f"Screenshot saved: {screenshot_path2}")
            except ImportError:
                pass

            # Close dialog
            dialog.destroy()
            app.root.update()

    # Clean up
    app.root.update()
    time.sleep(0.5)
    app.root.destroy()

    print("\nVisual test completed successfully!")


if __name__ == "__main__":
    test_visual()
