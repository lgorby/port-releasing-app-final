#!/usr/bin/env python
"""
Visual test for Feature #66: Network interface filtering

Takes screenshots to verify the interface filter dropdown appears and works.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from PIL import ImageGrab
import time


def take_screenshot(widget, filename):
    """Take a screenshot of a widget."""
    widget.update_idletasks()
    time.sleep(0.3)  # Give UI time to render

    # Get widget coordinates
    x = widget.winfo_rootx()
    y = widget.winfo_rooty()
    w = widget.winfo_width()
    h = widget.winfo_height()

    # Take screenshot
    img = ImageGrab.grab(bbox=(x, y, x + w, y + h))

    # Ensure screenshots directory exists
    os.makedirs("screenshots", exist_ok=True)
    filepath = os.path.join("screenshots", filename)
    img.save(filepath)
    print(f"Saved screenshot: {filepath}")
    return filepath


def main():
    """Run visual test."""
    from src.app import PortManagerApp

    # Create the app
    app = PortManagerApp()
    app.root.geometry("1200x800")

    # Navigate to Port List view
    app.show_port_list()
    app.root.update_idletasks()
    time.sleep(0.5)

    # Take initial screenshot showing the interface filter
    take_screenshot(app.root, "feature_66_port_list_with_filter.png")

    # Get the port list view
    port_list = app.port_list_view

    # Get initial counts
    total_ports = len(port_list.filtered_ports)
    print(f"Total ports: {total_ports}")

    # Test 1: Apply Localhost filter
    port_list.interface_var.set("Localhost")
    port_list._apply_filters()
    app.root.update_idletasks()
    time.sleep(0.3)

    localhost_count = len(port_list.filtered_ports)
    print(f"Localhost ports: {localhost_count}")
    take_screenshot(app.root, "feature_66_localhost_filter.png")

    # Test 2: Apply External filter
    port_list.interface_var.set("External")
    port_list._apply_filters()
    app.root.update_idletasks()
    time.sleep(0.3)

    external_count = len(port_list.filtered_ports)
    print(f"External ports: {external_count}")
    take_screenshot(app.root, "feature_66_external_filter.png")

    # Test 3: Apply specific IP filter (if available)
    values = port_list.interface_menu.cget("values")
    specific_ips = [v for v in values if v not in ("All", "Localhost", "External")]
    if specific_ips:
        port_list.interface_var.set(specific_ips[0])
        port_list._apply_filters()
        app.root.update_idletasks()
        time.sleep(0.3)

        specific_count = len(port_list.filtered_ports)
        print(f"Specific IP ({specific_ips[0]}) ports: {specific_count}")
        take_screenshot(app.root, "feature_66_specific_ip_filter.png")

    # Test 4: Combined filter (interface + protocol)
    port_list.interface_var.set("Localhost")
    port_list.protocol_var.set("TCP")
    port_list._apply_filters()
    app.root.update_idletasks()
    time.sleep(0.3)

    combined_count = len(port_list.filtered_ports)
    print(f"Localhost + TCP ports: {combined_count}")
    take_screenshot(app.root, "feature_66_combined_filter.png")

    # Test 5: Clear filters
    port_list._clear_filters()
    app.root.update_idletasks()
    time.sleep(0.3)

    cleared_count = len(port_list.filtered_ports)
    print(f"After clear: {cleared_count}")
    print(f"Interface filter reset: {port_list.interface_var.get()}")
    take_screenshot(app.root, "feature_66_cleared_filters.png")

    # Verify count label updates
    count_text = port_list.count_label.cget("text")
    print(f"Count label: {count_text}")

    # Print summary
    print("\n=== Visual Test Summary ===")
    print(f"Total ports: {total_ports}")
    print(f"Localhost ports: {localhost_count}")
    print(f"External ports: {external_count}")
    print(f"After clear: {cleared_count}")
    print("All screenshots saved to screenshots/ directory")

    # Close the app
    app.root.destroy()
    print("\nVisual test completed!")


if __name__ == "__main__":
    main()
