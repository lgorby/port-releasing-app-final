#!/usr/bin/env python3
"""Quick test to check font representation."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from src.components.cli_panel import CLIPanel

root = ctk.CTk()
root.geometry("400x300")

cli_panel = CLIPanel(root, width=350)
cli_panel.pack(fill="both", expand=True)

# Check font
font_obj = cli_panel.command_label.cget("font")
print(f"Font object: {font_obj}")
print(f"Font type: {type(font_obj)}")

# Try different ways to check
if hasattr(font_obj, '_family'):
    print(f"Font family (_family): {font_obj._family}")
if hasattr(font_obj, 'actual'):
    print(f"Font actual: {font_obj.actual()}")

# Check the highlighted labels after setting a command
cli_panel.set_command("taskkill /PID 123")
root.update()

children = cli_panel.command_container.winfo_children()
if children:
    first_label = children[0]
    font = first_label.cget("font")
    print(f"\nHighlighted label font: {font}")
    print(f"Font type: {type(font)}")
    if hasattr(font, '_family'):
        print(f"Font family: {font._family}")

root.destroy()
