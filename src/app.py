"""
Main Application Class for Port Manager.
"""

import customtkinter as ctk
from typing import Optional

from .views.dashboard import DashboardView
from .views.port_list import PortListView
from .components.cli_panel import COLLAPSED_WIDTH, CLIPanel
from .components.navbar import NavigationBar
from .components.dialogs import ResizableDivider
from .services.port_scanner import PortScanner
from .services.classifier import PortClassifier
from .services.anomaly_detector import AnomalyDetector
from .services.security_score import SecurityScore
from .services.vulnerability_db import VulnerabilityDatabase
from .services.custom_categories import CustomCategoriesService
from .services.favorites import FavoritesService
from .services.win_service_resolver import WinServiceResolver
from .services.owner_resolver import OwnerResolver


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
        self.root.geometry("1280x800")
        self.root.minsize(900, 600)
        # Largest size, also when maximised: a bigger window only adds empty space to the list
        self.root.maxsize(1440, 900)

        # Initialize services
        self.win_service_resolver = WinServiceResolver()
        self.owner_resolver = OwnerResolver()
        self.port_scanner = PortScanner(
            win_service_resolver=self.win_service_resolver,
            owner_resolver=self.owner_resolver,
        )
        self.vulnerability_db = VulnerabilityDatabase()
        self.classifier = PortClassifier(vulnerability_db=self.vulnerability_db)
        self.anomaly_detector = AnomalyDetector()
        self.security_score = SecurityScore(classifier=self.classifier)
        self.custom_categories = CustomCategoriesService()
        self.favorites_service = FavoritesService()

        # Current view
        self.current_view: Optional[str] = None

        # CLI command history
        self.command_history: list[str] = []

        # Setup UI
        self._setup_ui()

        # Show the port list by default
        self.show_port_list()

    def _setup_ui(self):
        """Set up the main UI layout."""
        # CLI panel width settings
        self.cli_panel_width = 300
        self.cli_min_width = 200
        self.cli_max_width = 600

        # Set up global keyboard shortcuts
        self._setup_keyboard_shortcuts()

        # Configure grid for navbar
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(0, weight=0)  # Navbar
        self.root.grid_rowconfigure(1, weight=1)  # Main content area

        # Create navigation bar
        self.navbar = NavigationBar(
            self.root,
            on_dashboard_click=self.show_dashboard,
            on_port_list_click=self.show_port_list,
            on_theme_toggle=self.toggle_theme,
            on_refresh=self.refresh_data,
            on_help=lambda: self._show_shortcuts_help(),
        )
        self.navbar.grid(row=0, column=0, sticky="ew", padx=10, pady=5)

        # Create container for main content + divider + CLI panel
        self.main_container = ctk.CTkFrame(self.root, fg_color="transparent")
        self.main_container.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.main_container.grid_columnconfigure(0, weight=1)  # Content frame expands
        self.main_container.grid_columnconfigure(1, weight=0)  # Divider fixed
        self.main_container.grid_columnconfigure(2, weight=0)  # CLI panel fixed
        self.main_container.grid_rowconfigure(0, weight=1)

        # Create main content frame
        self.content_frame = ctk.CTkFrame(self.main_container)
        self.content_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 0), pady=0)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)

        # Create resizable divider
        self.divider = ResizableDivider(
            self.main_container,
            on_resize=self._on_cli_panel_resize,
            min_panel_width=self.cli_min_width,
            max_panel_width=self.cli_max_width,
            initial_width=self.cli_panel_width,
        )
        self.divider.grid(row=0, column=1, sticky="ns", padx=0, pady=0)

        # Create CLI panel
        # The panel starts collapsed: only its arrow shows, and the divider beside it is hidden
        self.cli_panel = CLIPanel(
            self.main_container,
            width=COLLAPSED_WIDTH,
            on_copy=self._on_command_copy,
            on_clear=self._clear_history,
            on_collapse_change=self._on_cli_collapse_change,
        )
        self.cli_panel.grid(row=0, column=2, sticky="ns", padx=(0, 0), pady=0)
        self.divider.grid_remove()

        # Initialize views (lazy loading)
        self.dashboard_view: Optional[DashboardView] = None
        self.port_list_view: Optional[PortListView] = None

    def _on_cli_collapse_change(self, collapsed: bool):
        """Narrow the panel to its arrow, or open it again at the width the user chose."""
        if collapsed:
            self.divider.grid_remove()
            self.cli_panel.update_width(COLLAPSED_WIDTH)
        else:
            self.divider.grid()
            self.cli_panel.update_width(self.cli_panel_width)

    def _on_cli_panel_resize(self, new_width: int):
        """Handle CLI panel resize event."""
        self.cli_panel_width = new_width
        # Use the CLI panel's update_width method for proper content reflow
        self.cli_panel.update_width(new_width)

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
                anomaly_detector=self.anomaly_detector,
                security_score=self.security_score,
                vulnerability_db=self.vulnerability_db,
                on_process_click=self._navigate_to_process,
                on_risk_card_click=self._navigate_to_risk_level,
                on_resolve_click=self._navigate_to_resolve,
            )

        self.dashboard_view.grid(row=0, column=0, sticky="nsew")
        self.current_view = "dashboard"
        self.navbar.set_active("dashboard")

    def show_port_list(self, filter_process: Optional[str] = None, filter_risk: Optional[str] = None, filter_port: Optional[str] = None):
        """Show the port list view.

        Args:
            filter_process: Optional process name to filter by
            filter_risk: Optional risk level to filter by ("safe", "caution", "critical")
            filter_port: Optional port number to filter by (as string)
        """
        # Always navigate even if already on port list (to apply new filter)
        if self.current_view != "port_list":
            self._hide_current_view()

        if self.port_list_view is None:
            self.port_list_view = PortListView(
                self.content_frame,
                port_scanner=self.port_scanner,
                classifier=self.classifier,
                vulnerability_db=self.vulnerability_db,
                custom_categories=self.custom_categories,
                favorites_service=self.favorites_service,
                on_command=self._add_command_to_history,
                on_port_released=self.refresh_data,
            )

        self.port_list_view.grid(row=0, column=0, sticky="nsew")
        self.current_view = "port_list"
        self.navbar.set_active("port_list")

        # Apply process filter if provided
        if filter_process:
            self.port_list_view.search_var.set(filter_process)
            self.port_list_view._apply_filters()

        # Apply risk level filter if provided
        if filter_risk:
            # Clear search filter first to avoid conflicts
            self.port_list_view.search_var.set("")
            # Now apply the risk level filter
            self.port_list_view._filter_by_risk_level(filter_risk)

        # Apply port number filter if provided
        if filter_port:
            self.port_list_view.search_var.set(filter_port)
            self.port_list_view._apply_filters()

    def _navigate_to_process(self, process_name: str):
        """Navigate to port list filtered by the given process name.

        Args:
            process_name: Name of the process to filter by
        """
        self.show_port_list(filter_process=process_name)

    def _navigate_to_risk_level(self, risk_level: str):
        """Navigate to port list filtered by the given risk level.

        Args:
            risk_level: Risk level to filter by ("safe", "caution", "critical", or "all" for no filter)
        """
        if risk_level == "all":
            self.show_port_list()
        else:
            self.show_port_list(filter_risk=risk_level)

    def _navigate_to_resolve(self, port_num: int, pid: int):
        """Navigate to port list filtered to and pre-selecting a specific port.

        Args:
            port_num: Port number to select
            pid: Process ID to match
        """
        self.show_port_list(filter_port=str(port_num))
        if self.port_list_view:
            self.port_list_view.select_port(port_num, pid)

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

    def _setup_keyboard_shortcuts(self):
        """Set up global keyboard shortcuts for the application."""
        # F5 - Refresh data
        self.root.bind("<F5>", self._on_f5_refresh)

        # Ctrl+F - Focus search (when in port list view)
        self.root.bind("<Control-f>", self._on_ctrl_f_search)
        self.root.bind("<Control-F>", self._on_ctrl_f_search)

        # Escape - Close dialogs or clear search focus
        self.root.bind("<Escape>", self._on_escape)

        # Delete / Ctrl+D - Initiate release for selected port
        self.root.bind("<Delete>", self._on_delete_release)
        self.root.bind("<Control-d>", self._on_delete_release)
        self.root.bind("<Control-D>", self._on_delete_release)

        # Arrow keys - Navigate between rows (when in port list)
        self.root.bind("<Up>", self._on_arrow_up)
        self.root.bind("<Down>", self._on_arrow_down)

        # Enter - Activate/open details for selected row
        self.root.bind("<Return>", self._on_enter_activate)

        # F1 - Show keyboard shortcuts help
        self.root.bind("<F1>", self._show_shortcuts_help)
        self.root.bind("<Control-question>", self._show_shortcuts_help)

        # Tab navigation is handled by CustomTkinter automatically

    def _on_f5_refresh(self, event=None):
        """Handle F5 key press to refresh data."""
        self.refresh_data()
        return "break"

    def _on_ctrl_f_search(self, event=None):
        """Handle Ctrl+F to focus search box."""
        # Switch to port list view if not already there
        if self.current_view != "port_list":
            self.show_port_list()

        # Focus the search entry
        if self.port_list_view:
            self.port_list_view.search_entry.focus_set()
        return "break"

    def _on_escape(self, event=None):
        """Handle Escape key to close dialogs or clear search focus."""
        # Check for open dialogs and close them
        for widget in self.root.winfo_children():
            if isinstance(widget, ctk.CTkToplevel):
                widget.destroy()
                return "break"

        # If in port list view, clear search and unfocus
        if self.current_view == "port_list" and self.port_list_view:
            # Clear search if it has content
            if self.port_list_view.search_var.get():
                self.port_list_view.search_var.set("")
            else:
                # Unfocus search entry
                self.root.focus_set()
        return "break"

    def _on_delete_release(self, event=None):
        """Handle Delete or Ctrl+D to initiate release for selected port."""
        if self.current_view == "port_list" and self.port_list_view:
            if self.port_list_view.selected_port:
                self.port_list_view._on_release_click()
        return "break"

    def _on_arrow_up(self, event=None):
        """Handle Up arrow key to navigate to previous row."""
        if self.current_view == "port_list" and self.port_list_view:
            self._navigate_port_list_row(-1)
        return "break"

    def _on_arrow_down(self, event=None):
        """Handle Down arrow key to navigate to next row."""
        if self.current_view == "port_list" and self.port_list_view:
            self._navigate_port_list_row(1)
        return "break"

    def _navigate_port_list_row(self, direction: int):
        """Navigate to adjacent row in port list.

        Args:
            direction: -1 for up, 1 for down
        """
        plv = self.port_list_view
        if not plv or not plv.filtered_ports:
            return
        if plv._tree_is_shown():
            return  # the Treeview table moves its own selection with Up and Down

        # Determine current index
        current_idx = plv.last_selected_index if plv.last_selected_index is not None else -1

        # Calculate new index
        new_idx = current_idx + direction

        # Clamp to valid range
        if new_idx < 0:
            new_idx = 0
        elif new_idx >= len(plv.filtered_ports):
            new_idx = len(plv.filtered_ports) - 1

        # Select the new row (simulating a click without modifiers)
        if new_idx in plv.row_frames:
            port = plv.filtered_ports[new_idx]
            row_frame = plv.row_frames[new_idx]

            # Clear previous selection
            plv._clear_selection_highlighting()
            plv.selected_indices = {new_idx}
            plv.last_selected_index = new_idx
            row_frame.configure(fg_color="#2196F3")

            # Update state
            plv._update_selected_ports_list()
            plv._update_selection_count()
            plv.selected_port = port
            plv.selected_row_frame = row_frame
            plv.release_btn.configure(state="normal")
            plv.more_btn.configure(state="normal")

            # Send command to CLI panel
            if plv.on_command:
                from .utils.platform import get_kill_command
                cmd = get_kill_command(port.get("pid", 0))
                plv.on_command(cmd)

            # Keep the selected row on screen while moving with the arrow keys
            plv.scroll_row_into_view(row_frame)

    def _on_enter_activate(self, event=None):
        """Handle Enter key to activate/show details for selected row."""
        if self.current_view == "port_list" and self.port_list_view:
            plv = self.port_list_view
            if plv.selected_port:
                # Show connection details for the selected port
                class DummyEvent:
                    pass
                plv._show_connection_details(DummyEvent(), plv.selected_port)
        return "break"

    def _show_shortcuts_help(self, event=None):
        """Show keyboard shortcuts help dialog."""
        from .components.dialogs import KeyboardShortcutsDialog
        KeyboardShortcutsDialog(self.root)
        return "break"

    def run(self):
        """Start the application main loop."""
        self.root.mainloop()
