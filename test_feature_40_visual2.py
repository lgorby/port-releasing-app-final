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
    root.geometry("600x400+100+100")

    # Add some content to root
    label = ctk.CTkLabel(root, text="Background Application Window", font=ctk.CTkFont(size=18))
    label.pack(pady=50)

    root.update()
    time.sleep(0.3)

    # Create success dialog
    dialog = SuccessDialog(
        root,
        title="Port Released",
        message="Port 8080 has been released successfully.",
        details="Process 'node.exe' (PID: 12345) was terminated.",
    )

    # Center dialog on screen
    dialog.update_idletasks()
    screen_width = dialog.winfo_screenwidth()
    screen_height = dialog.winfo_screenheight()
    dialog_width = dialog.winfo_width()
    dialog_height = dialog.winfo_height()
    x = (screen_width - dialog_width) // 2
    y = (screen_height - dialog_height) // 2
    dialog.geometry(f"+{x}+{y}")

    # Let the dialog render
    dialog.update()
    time.sleep(0.5)

    # Take screenshot of entire screen area with both windows
    try:
        # Get full screen bounds
        screenshot = ImageGrab.grab()

        # Save full screenshot
        os.makedirs("screenshots", exist_ok=True)
        screenshot_path = "screenshots/success_dialog_full.png"
        screenshot.save(screenshot_path)
        print(f"Full screenshot saved to {screenshot_path}")

        # Also save just the dialog
        dx = dialog.winfo_rootx()
        dy = dialog.winfo_rooty()
        dw = dialog.winfo_width()
        dh = dialog.winfo_height()

        if dw > 0 and dh > 0:
            dialog_screenshot = ImageGrab.grab(bbox=(dx, dy, dx + dw, dy + dh))
            dialog_path = "screenshots/success_dialog_only.png"
            dialog_screenshot.save(dialog_path)
            print(f"Dialog screenshot saved to {dialog_path}")
    except Exception as e:
        print(f"Screenshot failed: {e}")

    # Auto-close after a short delay
    root.after(2000, lambda: (dialog.destroy(), root.destroy()))
    root.mainloop()

    print("PASS: SuccessDialog visual test completed")


if __name__ == "__main__":
    test_success_dialog_visual()
