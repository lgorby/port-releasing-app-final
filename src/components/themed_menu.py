"""
Themed right-click menus.

A plain tk.Menu uses the Windows look (white, system font). make_menu() returns
the same menu in the app's colours, following the current light or dark mode.
"""

import tkinter as tk

import customtkinter as ctk

# Colours per appearance mode: background, text, hover background, hover text, disabled text
MENU_COLORS = {
    "dark": {
        "bg": "#2B2B2B",
        "fg": "#EDEDED",
        "active_bg": "#1F6AA5",
        "active_fg": "#FFFFFF",
        "disabled_fg": "#7A7A7A",
    },
    "light": {
        "bg": "#F5F5F5",
        "fg": "#1A1A1A",
        "active_bg": "#3B8ED0",
        "active_fg": "#FFFFFF",
        "disabled_fg": "#9A9A9A",
    },
}

MENU_FONT = ("Segoe UI", 10)


def make_menu(parent) -> tk.Menu:
    """Create an empty menu styled for the current appearance mode."""
    mode = "light" if ctk.get_appearance_mode().lower() == "light" else "dark"
    colors = MENU_COLORS[mode]
    return tk.Menu(
        parent,
        tearoff=0,
        font=MENU_FONT,
        bg=colors["bg"],
        fg=colors["fg"],
        activebackground=colors["active_bg"],
        activeforeground=colors["active_fg"],
        disabledforeground=colors["disabled_fg"],
        relief="flat",
        bd=1,
        activeborderwidth=0,
    )
