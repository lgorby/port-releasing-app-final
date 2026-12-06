"""
Themed right-click menus.

A plain tk.Menu uses the Windows look (square, white, system font). make_menu() returns a menu with
rounded corners in the app's colours, following the current light or dark mode.
"""

import sys
import tkinter as tk
from typing import Callable, Optional

import customtkinter as ctk

# Colours per appearance mode: background, text, hover background, hover text, disabled text
MENU_COLORS = {
    "dark": {
        "bg": "#2B2B2B",
        "fg": "#EDEDED",
        "active_bg": "#1F6AA5",
        "active_fg": "#FFFFFF",
        "disabled_fg": "#7A7A7A",
        "line": "#4A4A4A",
    },
    "light": {
        "bg": "#F5F5F5",
        "fg": "#1A1A1A",
        "active_bg": "#3B8ED0",
        "active_fg": "#FFFFFF",
        "disabled_fg": "#9A9A9A",
        "line": "#C4C4C4",
    },
}



def _round_corners(window: tk.Toplevel, radius: int) -> None:
    """Clip a Windows window to a rounded rectangle, so its corners are round. Does nothing elsewhere."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        user32 = ctypes.windll.user32
        gdi32 = ctypes.windll.gdi32
        hwnd = user32.GetParent(window.winfo_id()) or window.winfo_id()
        width, height = window.winfo_width(), window.winfo_height()
        region = gdi32.CreateRoundRectRgn(0, 0, width + 1, height + 1, radius * 2, radius * 2)
        user32.SetWindowRgn(hwnd, region, True)
    except Exception:
        pass  # the menu still works with square corners


class RoundedMenu:
    """A right-click menu with rounded corners. A native menu cannot have them (Windows draws square corners),
    so this is a small window of rounded buttons. It has the four calls the app uses: add_command, add_separator,
    tk_popup and grab_release. It closes when an item is picked, on Escape, or when the focus leaves it."""

    CORNER = 10  # corner radius in pixels

    def __init__(self, parent):
        self._parent = parent
        self._entries: list = []  # (label, command, enabled) or None for a separator
        self._window: Optional[tk.Toplevel] = None
        self._buttons: list = []  # (button, enabled, command) for each item, in order
        self._highlight = -1  # index in _buttons of the item the keyboard is on; -1 = none
        self._colors: dict = {}

    def add_command(self, label: str = "", command: Optional[Callable[[], None]] = None,
                    state: str = "normal", **_options) -> None:
        self._entries.append((label, command, state != "disabled"))

    def add_separator(self, **_options) -> None:
        self._entries.append(None)

    def tk_popup(self, x: int, y: int) -> None:
        """Show the menu with its top left corner at (x, y), in screen pixels."""
        self._close()
        mode = "light" if ctk.get_appearance_mode().lower() == "light" else "dark"
        colors = MENU_COLORS[mode]
        top = tk.Toplevel(self._parent)
        top.withdraw()
        top.overrideredirect(True)
        top.configure(bg=colors["bg"])
        panel = ctk.CTkFrame(top, fg_color=colors["bg"], corner_radius=self.CORNER,
                             border_width=1, border_color=colors["line"])
        panel.pack(padx=2, pady=2)
        items = [entry for entry in self._entries if entry is not None]
        self._colors = colors
        self._buttons = []
        self._highlight = -1
        for index, (label, command, enabled) in enumerate(items):
            if index > 0:  # a line between every two items
                tk.Frame(panel, height=1, bg=colors["line"]).pack(fill="x", padx=8)
            button = ctk.CTkButton(
                panel,
                text=label,
                anchor="w",
                height=30,
                corner_radius=6,
                fg_color="transparent",
                hover_color=colors["active_bg"],
                text_color=colors["fg"],
                text_color_disabled=colors["disabled_fg"],
                font=ctk.CTkFont(family="Segoe UI", size=12),
                state="normal" if enabled else "disabled",
                command=lambda c=command: self._run(c),
            )
            button.pack(fill="x", padx=4, pady=0)
            self._buttons.append((button, enabled, command))
        top.geometry(f"+{int(x)}+{int(y)}")
        top.update_idletasks()
        _round_corners(top, self.CORNER)
        top.deiconify()
        top.bind("<Escape>", lambda _e: self._close())
        top.bind("<Up>", lambda _e: self._move(-1))
        top.bind("<Down>", lambda _e: self._move(1))
        top.bind("<Return>", lambda _e: self._activate_highlighted())
        top.bind("<FocusOut>", self._on_focus_out)
        top.lift()
        top.focus_force()
        self._window = top

    def _move(self, step: int) -> None:
        """Move the keyboard highlight up or down, skipping items that are disabled. Wraps at the ends."""
        count = len(self._buttons)
        if count == 0:
            return
        index = self._highlight
        for _ in range(count):
            index = (index + step) % count
            if self._buttons[index][1]:
                self._set_highlight(index)
                return

    def _set_highlight(self, index: int) -> None:
        if 0 <= self._highlight < len(self._buttons):
            old_button = self._buttons[self._highlight][0]
            old_button.configure(fg_color="transparent", text_color=self._colors["fg"])
        self._highlight = index
        button = self._buttons[index][0]
        button.configure(fg_color=self._colors["active_bg"], text_color=self._colors["active_fg"])

    def _activate_highlighted(self) -> None:
        """Return runs the highlighted item, as a native menu does."""
        if 0 <= self._highlight < len(self._buttons):
            _button, enabled, command = self._buttons[self._highlight]
            if enabled:
                self._run(command)

    def grab_release(self) -> None:
        """Kept for the callers that used the native menu; the rounded menu needs no grab release."""

    def _on_focus_out(self, _event=None) -> None:
        if self._window is not None:
            self._window.after_idle(self._close_if_unfocused)

    def _close_if_unfocused(self) -> None:
        top = self._window
        if top is None:
            return
        try:
            focus = top.focus_get()
        except KeyError:
            focus = None
        if focus is not None and str(focus).startswith(str(top)):
            return  # focus is still inside the menu
        self._close()

    def _run(self, command: Optional[Callable[[], None]]) -> None:
        self._close()
        if command is not None:
            command()

    def _close(self) -> None:
        if self._window is not None:
            try:
                self._window.destroy()
            except tk.TclError:
                pass
            self._window = None


def make_menu(parent) -> RoundedMenu:
    """Create an empty menu styled for the current appearance mode, with rounded corners."""
    return RoundedMenu(parent)


def popup_menu(parent, entries, x: int, y: int) -> None:
    """Show a menu at (x, y), in screen pixels. Every menu in the app opens through this function.

    entries: one item per entry, in order.
      (label, command)         a normal item
      (label, command, False)  an item shown greyed out, which cannot be picked
      None                     a separator: the rounded menu draws a line between every item,
                               so this is kept only to show the groups in the code
    """
    menu = make_menu(parent)
    for entry in entries:
        if entry is None:
            menu.add_separator()
            continue
        label, command, *rest = entry
        enabled = rest[0] if rest else True
        menu.add_command(label=label, command=command, state="normal" if enabled else "disabled")
    try:
        menu.tk_popup(x, y)
    finally:
        menu.grab_release()
