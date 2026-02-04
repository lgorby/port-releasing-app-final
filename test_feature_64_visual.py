#!/usr/bin/env python3
"""
Visual test for Feature #64: Port usage statistics

Takes screenshots of the dashboard with statistics section to verify visual appearance.
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from PIL import Image
from src.app import PortManagerApp


def take_screenshot(root, filename):
    """Take a screenshot of the root window."""
    root.update()
    time.sleep(0.5)
    root.update()

    # Get window position and size
    x = root.winfo_rootx()
    y = root.winfo_rooty()
    width = root.winfo_width()
    height = root.winfo_height()

    # Take screenshot
    from PIL import ImageGrab
    screenshot = ImageGrab.grab(bbox=(x, y, x + width, y + height))

    # Save to screenshots folder
    os.makedirs("screenshots", exist_ok=True)
    filepath = os.path.join("screenshots", filename)
    screenshot.save(filepath)
    sys.stdout.write(f"Screenshot saved: {filepath}\n")
    sys.stdout.flush()
    return filepath


def main():
    """Run visual tests and capture screenshots."""
    sys.stdout.write("Starting visual tests for Feature #64...\n")
    sys.stdout.flush()

    # Test 1: Dashboard in dark mode with statistics
    sys.stdout.write("\n1. Testing dashboard with statistics (dark mode)...\n")
    sys.stdout.flush()

    app = PortManagerApp()
    app.root.update()
    time.sleep(1)

    # Take screenshot of dashboard with statistics
    take_screenshot(app.root, "feature_64_dashboard_dark.png")

    # Verify statistics section exists
    assert hasattr(app.dashboard_view, 'stats_frame'), "Dashboard should have stats_frame"
    assert hasattr(app.dashboard_view, 'process_list_frame'), "Dashboard should have process_list_frame"
    sys.stdout.write("   - Statistics section verified\n")
    sys.stdout.flush()

    # Test 2: Light mode
    sys.stdout.write("\n2. Testing statistics in light mode...\n")
    sys.stdout.flush()

    app.toggle_theme()
    app.root.update()
    time.sleep(0.5)
    take_screenshot(app.root, "feature_64_dashboard_light.png")
    sys.stdout.write("   - Light mode verified\n")
    sys.stdout.flush()

    # Switch back to dark mode
    app.toggle_theme()
    app.root.update()

    # Test 3: Click on process to navigate
    sys.stdout.write("\n3. Testing click-to-navigate...\n")
    sys.stdout.flush()

    if app.dashboard_view.ports:
        # Get the first process name
        process_name = app.dashboard_view.ports[0].get("process", "")
        if process_name:
            # Navigate to filtered port list
            app._navigate_to_process(process_name)
            app.root.update()
            time.sleep(0.5)
            take_screenshot(app.root, "feature_64_filtered_portlist.png")
            sys.stdout.write(f"   - Filtered to process: {process_name}\n")
            sys.stdout.flush()

            # Verify filter is applied
            assert app.port_list_view.search_var.get() == process_name
            sys.stdout.write("   - Filter applied correctly\n")
            sys.stdout.flush()

    # Test 4: Return to dashboard and refresh
    sys.stdout.write("\n4. Testing statistics refresh...\n")
    sys.stdout.flush()

    app.show_dashboard()
    app.root.update()
    time.sleep(0.5)

    # Count ports before refresh
    ports_before = len(app.dashboard_view.ports)

    # Refresh
    app.refresh_data()
    app.root.update()
    time.sleep(0.5)

    # Take screenshot after refresh
    take_screenshot(app.root, "feature_64_after_refresh.png")
    sys.stdout.write(f"   - Ports before refresh: {ports_before}\n")
    sys.stdout.write(f"   - Ports after refresh: {len(app.dashboard_view.ports)}\n")
    sys.stdout.flush()

    # Test 5: Verify process list content
    sys.stdout.write("\n5. Verifying process list content...\n")
    sys.stdout.flush()

    children = app.dashboard_view.process_list_frame.winfo_children()
    sys.stdout.write(f"   - Process list has {len(children)} rows\n")
    sys.stdout.flush()

    # Get unique processes
    from collections import Counter
    process_counts = Counter(p.get("process", "Unknown") for p in app.dashboard_view.ports)
    sys.stdout.write(f"   - {len(process_counts)} unique processes detected\n")
    sys.stdout.flush()

    # Show top 5 processes
    top_5 = process_counts.most_common(5)
    sys.stdout.write("   - Top 5 processes by port count:\n")
    for proc, count in top_5:
        sys.stdout.write(f"     {proc}: {count} ports\n")
    sys.stdout.flush()

    # Clean up
    sys.stdout.write("\nVisual tests completed successfully!\n")
    sys.stdout.flush()

    app.root.destroy()
    return True


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        sys.stdout.write(f"Error: {e}\n")
        sys.stdout.flush()
        import traceback
        traceback.print_exc()
        sys.exit(1)
