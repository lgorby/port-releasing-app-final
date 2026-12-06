"""
Navigation Bar - Top navigation with view switching and controls.
"""

import customtkinter as ctk
from typing import Callable, Optional

# The button of the view on screen: one dark blue in both light and dark mode
ACTIVE_NAV_COLOR = "#144870"


class NavigationBar(ctk.CTkFrame):
    """Top navigation bar with view buttons and controls."""

    def __init__(
        self,
        parent,
        on_dashboard_click: Optional[Callable[[], None]] = None,
        on_port_list_click: Optional[Callable[[], None]] = None,
        on_theme_toggle: Optional[Callable[[], None]] = None,
        on_refresh: Optional[Callable[[], None]] = None,
        on_help: Optional[Callable[[], None]] = None,
        **kwargs
    ):
        """Initialize the navigation bar."""
        super().__init__(parent, **kwargs)

        self.on_dashboard_click = on_dashboard_click
        self.on_port_list_click = on_port_list_click
        self.on_theme_toggle = on_theme_toggle
        self.on_refresh = on_refresh
        self.on_help = on_help

        self.active_view: str = "port_list"

        self._setup_ui()

    def _setup_ui(self):
        """Set up the navigation bar UI."""
        self.grid_columnconfigure(1, weight=1)

        # App title
        title = ctk.CTkLabel(
            self,
            text="Port Manager",
            font=ctk.CTkFont(size=20, weight="bold"),
        )
        title.grid(row=0, column=0, padx=20, pady=10)

        # Navigation buttons frame
        nav_frame = ctk.CTkFrame(self, fg_color="transparent")
        nav_frame.grid(row=0, column=1, padx=10, pady=5)

        # Port List first: it is the start screen
        self.port_list_btn = ctk.CTkButton(
            nav_frame,
            text="Port List",
            command=self._on_port_list_click,
            width=100,
        )
        self.port_list_btn.grid(row=0, column=0, padx=5)

        self.dashboard_btn = ctk.CTkButton(
            nav_frame,
            text="Dashboard",
            command=self._on_dashboard_click,
            width=100,
        )
        self.dashboard_btn.grid(row=0, column=1, padx=5)

        # Controls frame
        controls_frame = ctk.CTkFrame(self, fg_color="transparent")
        controls_frame.grid(row=0, column=2, padx=10, pady=5)

        # Theme toggle
        self.theme_btn = ctk.CTkButton(
            controls_frame,
            text="Toggle Theme",
            command=self._on_theme_toggle,
            width=100,
        )
        self.theme_btn.grid(row=0, column=0, padx=5)

        # Refresh button
        self.refresh_btn = ctk.CTkButton(
            controls_frame,
            text="Refresh",
            command=self._on_refresh,
            width=80,
        )
        self.refresh_btn.grid(row=0, column=1, padx=5)

        # Help button (keyboard shortcuts)
        self.help_btn = ctk.CTkButton(
            controls_frame,
            text="? Help",
            command=self._on_help,
            width=70,
        )
        self.help_btn.grid(row=0, column=2, padx=5)

    def set_active(self, view: str):
        """Set the active view button."""
        self.active_view = view

        # The active view's button is dark blue in both modes, so it reads as selected (not as disabled)
        active, idle = self.dashboard_btn, self.port_list_btn
        if view != "dashboard":
            active, idle = idle, active
        active.configure(fg_color=ACTIVE_NAV_COLOR)
        idle.configure(fg_color=ctk.ThemeManager.theme["CTkButton"]["fg_color"])

    def _on_dashboard_click(self):
        """Handle dashboard button click."""
        if self.on_dashboard_click:
            self.on_dashboard_click()

    def _on_port_list_click(self):
        """Handle port list button click."""
        if self.on_port_list_click:
            self.on_port_list_click()

    def _on_theme_toggle(self):
        """Handle theme toggle click."""
        if self.on_theme_toggle:
            self.on_theme_toggle()

    def _on_refresh(self):
        """Handle refresh click."""
        if self.on_refresh:
            self.on_refresh()

    def _on_help(self):
        """Handle help button click."""
        if self.on_help:
            self.on_help()

    def set_loading(self, loading: bool):
        """Set the loading state of the refresh button."""
        if loading:
            self.refresh_btn.configure(text="Scanning...", state="disabled")
        else:
            self.refresh_btn.configure(text="Refresh", state="normal")
