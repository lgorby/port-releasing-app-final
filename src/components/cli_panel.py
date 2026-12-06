"""
CLI Side Panel - Displays equivalent CLI commands for educational purposes.
Features syntax highlighting for better readability.
"""

import customtkinter as ctk
from typing import Callable, Optional, List, Tuple
import re


COLLAPSED_WIDTH = 40  # the panel's width when collapsed: just the arrow button


class CLIPanel(ctk.CTkFrame):
    """Side panel showing CLI commands and history with syntax highlighting. Collapsed by default."""

    # Syntax highlighting colors (for both light and dark mode)
    COLORS = {
        "light": {
            "command": "#0066CC",      # Blue for command names
            "flag": "#CC6600",         # Orange for flags
            "value": "#006600",        # Green for values
            "default": "#333333",      # Dark gray for other text
        },
        "dark": {
            "command": "#64B5F6",      # Light blue for command names
            "flag": "#FFB74D",         # Orange for flags
            "value": "#81C784",        # Light green for values
            "default": "#FFFFFF",      # White for other text
        }
    }

    def __init__(
        self,
        parent,
        width: int = 300,
        on_copy: Optional[Callable[[str], None]] = None,
        on_clear: Optional[Callable[[], None]] = None,
        on_collapse_change: Optional[Callable[[bool], None]] = None,
        collapsed: bool = True,
        **kwargs
    ):
        """Initialize the CLI panel. collapsed=True (the default) shows only the arrow button."""
        super().__init__(parent, width=width, **kwargs)
        # Keep the width we were given: a long command must not widen the panel and squeeze the Port List
        self.grid_propagate(False)

        self.panel_width = width
        self.on_copy = on_copy
        self.on_clear = on_clear
        self.on_collapse_change = on_collapse_change
        self.collapsed = collapsed
        self.current_command: str = ""
        self.history: List[str] = []

        self._setup_ui()
        self._apply_collapsed()
        # Re-colour the commands when the app switches between light and dark
        ctk.AppearanceModeTracker.add(self._on_appearance_change, self)

    def _on_appearance_change(self, *_args):
        """The app switched theme: redraw the commands in that theme's colours."""
        self.refresh_colors()

    def destroy(self):
        """Stop listening for theme changes, then remove the panel."""
        ctk.AppearanceModeTracker.remove(self._on_appearance_change)
        super().destroy()

    def _setup_ui(self):
        """Set up the CLI panel UI."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # Title
        self.title_label = ctk.CTkLabel(
            self,
            text="CLI Commands",
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        self.title_label.grid(row=0, column=0, pady=10)

        # Arrow button: collapses or opens the panel. Sits beside the title (or alone when collapsed).
        self.toggle_btn = ctk.CTkButton(
            self,
            text="",
            command=self.toggle_collapsed,
            width=28,
            height=28,
        )

        # Current command frame
        self.command_frame = ctk.CTkFrame(self)
        self.command_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=5)
        self.command_frame.grid_columnconfigure(0, weight=1)

        # Container for syntax-highlighted command parts
        self.command_container = ctk.CTkFrame(self.command_frame, fg_color="transparent")
        self.command_container.grid(row=0, column=0, padx=10, pady=10, sticky="w")

        # Fallback label for when no command is selected
        self.command_label = ctk.CTkLabel(
            self.command_container,
            text="No command selected",
            font=ctk.CTkFont(family="Consolas", size=12),
            wraplength=250,
            justify="left",
        )
        self.command_label.grid(row=0, column=0, sticky="w")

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

        # Everything except the arrow button hides when the panel is collapsed
        self._body_widgets = [self.title_label, self.command_frame, history_label,
                              self.history_frame, self.clear_btn]

    def toggle_collapsed(self):
        """Collapse the panel, or open it again."""
        self.set_collapsed(not self.collapsed)

    def set_collapsed(self, collapsed: bool):
        """Show or hide the panel's contents. The app narrows or restores the panel through on_collapse_change."""
        self.collapsed = collapsed
        self._apply_collapsed()
        if self.on_collapse_change:
            self.on_collapse_change(collapsed)

    def _apply_collapsed(self):
        """Lay out the panel for its current state: the arrow only, or the full panel."""
        if self.collapsed:
            for widget in self._body_widgets:
                widget.grid_remove()
            self.toggle_btn.grid(row=0, column=0, pady=10)
            self.toggle_btn.configure(text="◀")  # the panel is on the right edge: ◀ opens it
        else:
            for widget in self._body_widgets:
                widget.grid()
            self.toggle_btn.grid(row=0, column=1, padx=(0, 10), pady=10, sticky="e")
            self.toggle_btn.configure(text="▶")  # ▶ collapses it, back to the right edge

    def _get_theme_colors(self) -> dict:
        """Get colors based on current theme mode."""
        mode = ctk.get_appearance_mode().lower()
        return self.COLORS.get(mode, self.COLORS["dark"])

    def _parse_command(self, command: str) -> List[Tuple[str, str]]:
        """
        Parse a command into tokens with their types for syntax highlighting.

        Returns list of (text, token_type) tuples.
        Token types: 'command', 'flag', 'value', 'default'
        """
        if not command:
            return [("No command selected", "default")]

        tokens = []
        parts = command.split()

        for i, part in enumerate(parts):
            if i == 0:
                # First part is the command name
                tokens.append((part, "command"))
            elif part.startswith("/") or part.startswith("-"):
                # Flags start with / (Windows) or - (Unix)
                tokens.append((part, "flag"))
            elif i > 0 and (parts[i-1].startswith("/") or parts[i-1].startswith("-")):
                # Value after a flag
                tokens.append((part, "value"))
            else:
                # Numbers or other arguments
                if part.isdigit():
                    tokens.append((part, "value"))
                else:
                    tokens.append((part, "default"))

        return tokens

    def _create_highlighted_command(self, parent: ctk.CTkFrame, command: str, font_size: int = 12) -> None:
        """Create syntax-highlighted command labels in the parent frame."""
        # Clear existing labels
        for widget in parent.winfo_children():
            widget.destroy()

        tokens = self._parse_command(command)
        colors = self._get_theme_colors()

        # Create a label for each token with appropriate color
        for i, (text, token_type) in enumerate(tokens):
            color = colors.get(token_type, colors["default"])

            # Add space separator (except for first token)
            display_text = text if i == 0 else " " + text

            label = ctk.CTkLabel(
                parent,
                text=display_text,
                font=ctk.CTkFont(family="Consolas", size=font_size),
                text_color=color,
            )
            label.grid(row=0, column=i, sticky="w")

    def set_command(self, command: str):
        """Set the current command display with syntax highlighting."""
        self.current_command = command
        self._create_highlighted_command(self.command_container, command, font_size=12)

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
        """Update the history display with syntax highlighting."""
        # Clear existing items
        for widget in self.history_frame.winfo_children():
            widget.destroy()

        # Add history items (newest first) with syntax highlighting
        for i, cmd in enumerate(reversed(self.history)):
            # Create a frame for each history item
            item_frame = ctk.CTkFrame(self.history_frame, fg_color="transparent")
            item_frame.grid(row=i, column=0, sticky="ew", pady=2, padx=5)

            # Add syntax-highlighted command
            self._create_highlighted_command(item_frame, cmd, font_size=11)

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
        """Update the panel width and adjust content."""
        self.panel_width = new_width
        self.configure(width=new_width)
        # Note: Syntax highlighted labels don't need wraplength adjustment
        # as they are displayed inline

    def refresh_colors(self):
        """Refresh colors after theme change."""
        # Re-render current command with new colors
        if self.current_command:
            self._create_highlighted_command(self.command_container, self.current_command, font_size=12)
        # Re-render history with new colors
        self._update_history_display()
