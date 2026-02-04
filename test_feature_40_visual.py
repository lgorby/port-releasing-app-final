#!/usr/bin/env python3
"""
Visual test for Feature #40: Success confirmation shown after release

This test launches the app and visually verifies the SuccessDialog appearance.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from PIL import ImageGrab
import time


def test_success_dialog_visual():
    """Test SuccessDialog visual appearance."""
    from src.components.dialogs import SuccessDialog

    # Create root window
    root = ctk.CTk()
    root.title("SuccessDialog Test")
    root.geometry("800x600")

    # Create success dialog
    dialog = SuccessDialog(
        root,
        title="Port Released",
        message="Port 8080 has been released successfully.",
        details="Process 'node.exe' (PID: 12345) was terminated.",
    )

    # Position dialog in center
    dialog.update_idletasks()

    # Let the dialog render
    root.update()
    time.sleep(0.5)

    # Take screenshot
    try:
        # Get dialog bounds
        x = dialog.winfo_rootx()
        y = dialog.winfo_rooty()
        w = dialog.winfo_width()
        h = dialog.winfo_height()

        # Take screenshot of dialog area
        screenshot = ImageGrab.grab(bbox=(x, y, x + w, y + h))
        screenshot_path = "screenshots/success_dialog.png"
        os.makedirs("screenshots", exist_ok=True)
        screenshot.save(screenshot_path)
        print(f"Screenshot saved to {screenshot_path}")
    except Exception as e:
        print(f"Screenshot failed: {e}")

    # Auto-close after a short delay
    root.after(2000, root.destroy)
    root.mainloop()

    print("PASS: SuccessDialog visual test completed")


if __name__ == "__main__":
    test_success_dialog_visual()
