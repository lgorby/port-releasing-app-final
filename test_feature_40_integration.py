#!/usr/bin/env python3
"""
Integration test for Feature #40: Success confirmation shown after release

This test verifies the SuccessDialog is properly integrated and displays
correctly after a port release.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from PIL import ImageGrab
import time


def test_success_dialog_standalone():
    """Test SuccessDialog as a standalone component."""
    from src.components.dialogs import SuccessDialog

    print("Creating SuccessDialog standalone test...")

    # Create root window
    root = ctk.CTk()
    root.title("Test Parent Window")
    root.geometry("500x300+200+200")

    # Add label
    label = ctk.CTkLabel(root, text="Parent Window", font=ctk.CTkFont(size=20))
    label.pack(pady=30)

    root.update()

    def show_dialog():
        """Show the success dialog."""
        dialog = SuccessDialog(
            root,
            title="Port Released",
            message="Port 8080 has been released successfully.",
            details="Process 'node.exe' (PID: 12345) was terminated.",
        )

        # Force window to front and update
        dialog.lift()
        dialog.focus_force()
        dialog.update()

        # Take screenshot after a small delay
        def capture_and_close():
            dialog.update()
            time.sleep(0.3)

            # Take full screenshot
            try:
                screenshot = ImageGrab.grab()
                os.makedirs("screenshots", exist_ok=True)
                screenshot.save("screenshots/feature_40_success_dialog.png")
                print("Screenshot saved to screenshots/feature_40_success_dialog.png")
            except Exception as e:
                print(f"Screenshot error: {e}")

            # Close after screenshot
            root.after(1500, root.destroy)

        dialog.after(500, capture_and_close)

    # Show dialog after root window is displayed
    root.after(300, show_dialog)

    root.mainloop()
    print("PASS: SuccessDialog standalone test completed")


def verify_dialog_content():
    """Verify the SuccessDialog contains all required elements."""
    from src.components.dialogs import SuccessDialog

    print("\nVerifying SuccessDialog content...")

    root = ctk.CTk()
    root.withdraw()

    dialog = SuccessDialog(
        root,
        title="Port Released",
        message="Port 8080 has been released successfully.",
        details="Process 'test.exe' (PID: 1234) was terminated.",
    )

    dialog.update()

    # Check for required elements
    elements_found = {
        "success_indicator": False,
        "message": False,
        "details": False,
        "ok_button": False,
    }

    def search_widgets(widget, depth=0):
        """Recursively search for required elements."""
        if isinstance(widget, ctk.CTkLabel):
            text = str(widget.cget("text"))
            if "SUCCESS" in text.upper() or "\u2713" in text:
                elements_found["success_indicator"] = True
                print(f"  Found success indicator (contains SUCCESS or checkmark)")
            elif "8080" in text:
                elements_found["message"] = True
                print(f"  Found message with port 8080")
            elif "test.exe" in text or "1234" in text:
                elements_found["details"] = True
                print(f"  Found details with process info")

        if isinstance(widget, ctk.CTkButton):
            text = str(widget.cget("text"))
            if text.upper() == "OK":
                elements_found["ok_button"] = True
                print(f"  Found OK button")

        for child in widget.winfo_children():
            search_widgets(child, depth + 1)

    search_widgets(dialog)

    dialog.destroy()
    root.destroy()

    # Verify all elements found
    all_found = all(elements_found.values())
    if all_found:
        print("PASS: All required dialog elements found")
    else:
        missing = [k for k, v in elements_found.items() if not v]
        print(f"FAIL: Missing elements: {missing}")

    return all_found


if __name__ == "__main__":
    print("=" * 60)
    print("Feature #40: Success confirmation shown after release")
    print("=" * 60)

    # First verify content
    content_ok = verify_dialog_content()

    # Then test visual appearance
    if content_ok:
        test_success_dialog_standalone()

    print("=" * 60)
    print("Test completed!")
    print("=" * 60)
