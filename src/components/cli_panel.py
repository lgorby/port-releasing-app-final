"""
CLI Side Panel - Displays equivalent CLI commands for educational purposes.
"""

import customtkinter as ctk
from typing import Callable, Optional, List


class CLIPanel(ctk.CTkFrame):
    """Side panel showing CLI commands and history."""

    def __init__(
        self,
        parent,
        width: int = 300,
        on_copy: Optional[Callable[[str], None]] = None,
        on_clear: Optional[Callable[[], None]] = None,
        **kwargs
    ):
        """Initialize the CLI panel."""
        super().__init__(parent, width=width, **kwargs)

        self.panel_width = width
        self.on_copy = on_copy
        self.on_clear = on_clear
        self.current_command: str = ""
        self.history: List[str] = []

        self._setup_ui()

    def _setup_ui(self):
        """Set up the CLI panel UI."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Title
        title = ctk.CTkLabel(
            self,
            text="CLI Commands",
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        title.grid(row=0, column=0, pady=10)

        # Current command frame
        self.command_frame = ctk.CTkFrame(self)
        self.command_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=5)
        self.command_frame.grid_columnconfigure(0, weight=1)

        self.command_label = ctk.CTkLabel(
            self.command_frame,
            text="No command selected",
            font=ctk.CTkFont(family="Consolas", size=12),
            wraplength=250,
            justify="left",
        )
        self.command_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")

        # Copy button
        self.copy_btn = ctk.CTkButton(
            self.command_frame,
            text="Copy",
            command=self._on_copy_click,
            width=60,
            height=28,
        )
        self.copy_btn.grid(row=0, column=1, padx=5, pady=10)

        # History section
        history_label = ctk.CTkLabel(
            self,
            text="Command History",
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        history_label.grid(row=2, column=0, pady=(15, 5), sticky="w", padx=10)

        # Scrollable history
        self.history_frame = ctk.CTkScrollableFrame(self, height=300)
        self.history_frame.grid(row=3, column=0, sticky="nsew", padx=10, pady=5)
        self.history_frame.grid_columnconfigure(0, weight=1)

        # Clear history button
        self.clear_btn = ctk.CTkButton(
            self,
            text="Clear History",
            command=self._on_clear_click,
            width=100,
        )
        self.clear_btn.grid(row=4, column=0, pady=10)

    def set_command(self, command: str):
        """Set the current command display."""
        self.current_command = command
        self.command_label.configure(text=command if command else "No command selected")

    def add_command(self, command: str):
        """Add a command to history and set as current."""
        self.set_command(command)

        if command and (not self.history or self.history[-1] != command):
            self.history.append(command)
            self._update_history_display()

    def clear_history(self):
        """Clear the command history."""
        self.history.clear()
        self._update_history_display()

    def _update_history_display(self):
        """Update the history display."""
        # Clear existing items
        for widget in self.history_frame.winfo_children():
            widget.destroy()

        # Add history items (newest first)
        for i, cmd in enumerate(reversed(self.history)):
            cmd_label = ctk.CTkLabel(
                self.history_frame,
                text=cmd,
                font=ctk.CTkFont(family="Consolas", size=11),
                wraplength=240,
                justify="left",
                anchor="w",
            )
            cmd_label.grid(row=i, column=0, sticky="ew", pady=2, padx=5)

    def _on_copy_click(self):
        """Handle copy button click."""
        if self.current_command and self.on_copy:
            self.on_copy(self.current_command)

    def _on_clear_click(self):
        """Handle clear button click."""
        if self.on_clear:
            self.on_clear()
        self.clear_history()

    def update_width(self, new_width: int):
        """Update the panel width and adjust content wraplength."""
        self.panel_width = new_width
        self.configure(width=new_width)

        # Calculate wraplength based on width (accounting for padding and button)
        wraplength = max(100, new_width - 100)  # Leave room for copy button and padding
        history_wraplength = max(100, new_width - 60)  # History labels have less padding

        # Update command label wraplength
        self.command_label.configure(wraplength=wraplength)

        # Update history labels wraplength
        for widget in self.history_frame.winfo_children():
            if isinstance(widget, ctk.CTkLabel):
                widget.configure(wraplength=history_wraplength)
