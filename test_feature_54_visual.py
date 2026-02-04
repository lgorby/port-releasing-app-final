#!/usr/bin/env python3
"""
Visual test for Feature #54: Permission errors handled gracefully.

Takes screenshots of the error dialog to verify visual appearance.
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk


def test_visual_error_dialog():
    """Create and screenshot an ErrorDialog with permission error."""
    from src.components.dialogs import ErrorDialog

    root = ctk.CTk()
    root.title("Port Manager - Error Dialog Test")
    root.geometry("600x400")

    # Create a frame to hold the test
    frame = ctk.CTkFrame(root)
    frame.pack(fill="both", expand=True, padx=20, pady=20)

    label = ctk.CTkLabel(frame, text="Testing Permission Error Dialog", font=ctk.CTkFont(size=16))
    label.pack(pady=20)

    dialog = None

    def show_error():
        nonlocal dialog
        dialog = ErrorDialog(
            root,
            title="Release Failed",
            message="Failed to release port 443 (System, PID: 4).",
            error_details="Error: Access is denied.\nCommands tried: 1\nSuggestion: Try running the application as Administrator.",
            on_retry=lambda: print("Retry clicked"),
        )

    def take_screenshot():
        if dialog and dialog.winfo_exists():
            # Give time for dialog to render
            root.update()
            root.after(100, save_screenshot)

    def save_screenshot():
        # Take screenshot using PIL
        try:
            from PIL import ImageGrab
            # Get dialog position
            x = dialog.winfo_rootx()
            y = dialog.winfo_rooty()
            w = dialog.winfo_width()
            h = dialog.winfo_height()

            # Capture the dialog area
            screenshot = ImageGrab.grab(bbox=(x, y, x+w, y+h))
            screenshot.save("screenshots/feature_54_error_dialog.png")
            print("Screenshot saved: screenshots/feature_54_error_dialog.png")
        except Exception as e:
            print(f"Screenshot failed: {e}")

    # Button to show error
    btn = ctk.CTkButton(frame, text="Show Error Dialog", command=show_error)
    btn.pack(pady=10)

    # Button to take screenshot
    ss_btn = ctk.CTkButton(frame, text="Take Screenshot", command=take_screenshot)
    ss_btn.pack(pady=10)

    # Auto-show error dialog after 500ms
    root.after(500, show_error)
    root.after(1000, take_screenshot)
    root.after(3000, root.destroy)  # Auto-close after 3 seconds

    root.mainloop()


if __name__ == "__main__":
    test_visual_error_dialog()
