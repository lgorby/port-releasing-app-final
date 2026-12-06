"""The CLI panel redraws its commands when the app switches light and dark."""

import customtkinter as ctk

from src.components.cli_panel import CLIPanel


def _command_colours(panel):
    return [label.cget("text_color") for label in panel.command_container.winfo_children()]


def test_commands_change_colour_when_the_theme_changes(tk_root):
    ctk.set_appearance_mode("light")
    panel = CLIPanel(tk_root)
    panel.set_command("taskkill /PID 33748")
    light = _command_colours(panel)
    ctk.set_appearance_mode("dark")
    panel._on_appearance_change()
    dark = _command_colours(panel)
    ctk.set_appearance_mode("light")
    assert light != dark
    assert light[0] == CLIPanel.COLORS["light"]["command"]
    assert dark[0] == CLIPanel.COLORS["dark"]["command"]


def test_destroyed_panel_is_not_called_on_theme_change(tk_root):
    panel = CLIPanel(tk_root)
    panel.destroy()
    assert panel._on_appearance_change not in ctk.AppearanceModeTracker.callback_list
    ctk.set_appearance_mode("dark")
    ctk.set_appearance_mode("light")
