"""
Main Application Class for Port Manager.
"""

import customtkinter as ctk
from typing import Optional

from .views.dashboard import DashboardView
from .views.port_list import PortListView
from .components.cli_panel import CLIPanel
from .components.navbar import NavigationBar
from .services.port_scanner import PortScanner
from .services.classifier import PortClassifier


class PortManagerApp:
    """Main application class that manages the window and views."""

    def __init__(self):
        """Initialize the application."""
        # Set appearance mode and theme
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # Create main window
        self.root = ctk.CTk()
        self.root.title("Port Manager")
        self.root.geometry("1200x800")
        self.root.minsize(900, 600)

        # Initialize services
        self.port_scanner = PortScanner()
        self.classifier = PortClassifier()

        # Current view
        self.current_view: Optional[str] = None

        # CLI command history
        self.command_history: list[str] = []

        # Setup UI
        self._setup_ui()

        # Show dashboard by default
        self.show_dashboard()

    def _setup_ui(self):
        """Set up the main UI layout."""
        # Configure grid
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=0)  # CLI panel fixed width
        self.root.grid_rowconfigure(0, weight=0)  # Navbar
        self.root.grid_rowconfigure(1, weight=1)  # Main content

        # Create navigation bar
        self.navbar = NavigationBar(
            self.root,
            on_dashboard_click=self.show_dashboard,
            on_port_list_click=self.show_port_list,
            on_theme_toggle=self.toggle_theme,
            on_refresh=self.refresh_data,
        )
        self.navbar.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=5)

        # Create main content frame
        self.content_frame = ctk.CTkFrame(self.root)
        self.content_frame.grid(row=1, column=0, sticky="nsew", padx=(10, 5), pady=10)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)

        # Create CLI panel
        self.cli_panel = CLIPanel(
            self.root,
            width=300,
            on_copy=self._on_command_copy,
            on_clear=self._clear_history,
        )
        self.cli_panel.grid(row=1, column=1, sticky="ns", padx=(5, 10), pady=10)

        # Initialize views (lazy loading)
        self.dashboard_view: Optional[DashboardView] = None
        self.port_list_view: Optional[PortListView] = None

    def show_dashboard(self):
        """Show the dashboard view."""
        if self.current_view == "dashboard":
            return

        self._hide_current_view()

        if self.dashboard_view is None:
            self.dashboard_view = DashboardView(
                self.content_frame,
                port_scanner=self.port_scanner,
                classifier=self.classifier,
            )

        self.dashboard_view.grid(row=0, column=0, sticky="nsew")
        self.current_view = "dashboard"
        self.navbar.set_active("dashboard")

    def show_port_list(self):
        """Show the port list view."""
        if self.current_view == "port_list":
            return

        self._hide_current_view()

        if self.port_list_view is None:
            self.port_list_view = PortListView(
                self.content_frame,
                port_scanner=self.port_scanner,
                classifier=self.classifier,
                on_command=self._add_command_to_history,
            )

        self.port_list_view.grid(row=0, column=0, sticky="nsew")
        self.current_view = "port_list"
        self.navbar.set_active("port_list")

    def _hide_current_view(self):
        """Hide the current view."""
        if self.current_view == "dashboard" and self.dashboard_view:
            self.dashboard_view.grid_forget()
        elif self.current_view == "port_list" and self.port_list_view:
            self.port_list_view.grid_forget()

    def toggle_theme(self):
        """Toggle between light and dark theme."""
        current_mode = ctk.get_appearance_mode()
        new_mode = "Light" if current_mode == "Dark" else "Dark"
        ctk.set_appearance_mode(new_mode)

    def refresh_data(self):
        """Refresh port data in the current view."""
        # Show loading state on navbar
        self.navbar.set_loading(True)
        self.root.update()  # Force UI update to show loading state

        try:
            if self.current_view == "dashboard" and self.dashboard_view:
                self.dashboard_view.refresh()
            elif self.current_view == "port_list" and self.port_list_view:
                self.port_list_view.refresh()
        finally:
            # Always restore navbar to non-loading state
            self.navbar.set_loading(False)

    def _add_command_to_history(self, command: str):
        """Add a command to the CLI history."""
        self.command_history.append(command)
        self.cli_panel.add_command(command)

    def _on_command_copy(self, command: str):
        """Handle command copy to clipboard."""
        self.root.clipboard_clear()
        self.root.clipboard_append(command)

    def _clear_history(self):
        """Clear command history."""
        self.command_history.clear()
        self.cli_panel.clear_history()

    def run(self):
        """Start the application main loop."""
        self.root.mainloop()
