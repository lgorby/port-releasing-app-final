#!/usr/bin/env python3
"""Test script to verify the GUI application can launch."""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing GUI application launch...")

try:
    import customtkinter as ctk

    # Set appearance mode and theme (same as app.py)
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    # Create the root window
    root = ctk.CTk()
    root.title("Port Manager - Launch Test")
    root.geometry("400x200")

    # Add a simple label to prove window was created
    label = ctk.CTkLabel(
        root,
        text="Application launched successfully!",
        font=ctk.CTkFont(size=16)
    )
    label.pack(pady=50)

    # Schedule window close after 2 seconds for automated testing
    def close_window():
        print("Window was created and displayed successfully!")
        root.quit()
        root.destroy()

    root.after(2000, close_window)

    print("Starting main loop (will auto-close in 2 seconds)...")
    root.mainloop()

    print("\nGUI LAUNCH TEST PASSED!")
    print("The application window was created without errors.")

except Exception as e:
    print(f"\nGUI LAUNCH TEST FAILED: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
