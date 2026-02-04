"""
Port List View - Displays detailed list of all active ports.
"""

import customtkinter as ctk
from typing import TYPE_CHECKING, Callable, Optional, List, Dict, Any

if TYPE_CHECKING:
    from ..services.port_scanner import PortScanner
    from ..services.classifier import PortClassifier


class PortListView(ctk.CTkFrame):
    """Port list view showing all active ports with search and filter."""

    def __init__(
        self,
        parent,
        port_scanner: "PortScanner",
        classifier: "PortClassifier",
        on_command: Optional[Callable[[str], None]] = None,
        **kwargs
    ):
        """Initialize the port list view."""
        super().__init__(parent, **kwargs)

        self.port_scanner = port_scanner
        self.classifier = classifier
        self.on_command = on_command

        self.ports: List[Dict[str, Any]] = []
        self.filtered_ports: List[Dict[str, Any]] = []
        self.selected_port: Optional[Dict[str, Any]] = None
        self.selected_row_frame: Optional[ctk.CTkFrame] = None
        self.row_frames: Dict[int, ctk.CTkFrame] = {}  # Map port index to frame

        # Sorting state
        self.sort_column: Optional[str] = None  # Current sort column
        self.sort_ascending: bool = True  # Sort direction
        self.header_labels: Dict[str, ctk.CTkLabel] = {}  # Map column name to label

        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        """Set up the port list UI."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Search and filter frame
        self.filter_frame = ctk.CTkFrame(self)
        self.filter_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        self.filter_frame.grid_columnconfigure(0, weight=1)

        # Search entry
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", self._on_search_change)
        self.search_entry = ctk.CTkEntry(
            self.filter_frame,
            placeholder_text="Search by port or process name...",
            textvariable=self.search_var,
            width=300,
        )
        self.search_entry.grid(row=0, column=0, padx=5, pady=5, sticky="w")

        # Protocol filter
        self.protocol_var = ctk.StringVar(value="All")
        self.protocol_menu = ctk.CTkOptionMenu(
            self.filter_frame,
            values=["All", "TCP", "UDP"],
            variable=self.protocol_var,
            command=self._on_filter_change,
        )
        self.protocol_menu.grid(row=0, column=1, padx=5, pady=5)

        # Clear filters button
        self.clear_btn = ctk.CTkButton(
            self.filter_frame,
            text="Clear Filters",
            command=self._clear_filters,
            width=100,
        )
        self.clear_btn.grid(row=0, column=2, padx=5, pady=5)

        # Result count
        self.count_label = ctk.CTkLabel(
            self.filter_frame,
            text="0 ports found",
            font=ctk.CTkFont(size=12),
        )
        self.count_label.grid(row=0, column=3, padx=10, pady=5)

        # Table headers
        self.headers_frame = ctk.CTkFrame(self)
        self.headers_frame.grid(row=1, column=0, sticky="ew", padx=10)
        self._create_headers()

        # Scrollable port list
        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=5)
        self.list_frame.grid_columnconfigure(0, weight=1)

        # Empty state label
        self.empty_label = ctk.CTkLabel(
            self.list_frame,
            text="No ports found",
            font=ctk.CTkFont(size=14),
        )

        # Loading indicator (hidden by default)
        self.loading_label = ctk.CTkLabel(
            self,
            text="Scanning ports...",
            font=ctk.CTkFont(size=14),
        )

        # Action buttons frame
        self.action_frame = ctk.CTkFrame(self)
        self.action_frame.grid(row=3, column=0, sticky="ew", padx=10, pady=10)

        self.release_btn = ctk.CTkButton(
            self.action_frame,
            text="Release Port",
            command=self._on_release_click,
            state="disabled",
        )
        self.release_btn.grid(row=0, column=0, padx=5, pady=5)

    def _create_headers(self):
        """Create table column headers with click sorting."""
        headers = ["Port", "Protocol", "Process", "PID", "Status"]
        weights = [1, 1, 2, 1, 1]
        # Map header names to port dict keys
        self.header_to_key = {
            "Port": "port",
            "Protocol": "protocol",
            "Process": "process",
            "PID": "pid",
            "Status": "_risk",  # Special key for sorting by risk level
        }

        for i, (header, weight) in enumerate(zip(headers, weights)):
            self.headers_frame.grid_columnconfigure(i, weight=weight)
            label = ctk.CTkLabel(
                self.headers_frame,
                text=header,
                font=ctk.CTkFont(weight="bold"),
                cursor="hand2",  # Change cursor on hover
            )
            label.grid(row=0, column=i, padx=10, pady=5, sticky="w")

            # Store reference to label for updating sort indicator
            self.header_labels[header] = label

            # Bind click event for sorting
            label.bind("<Button-1>", lambda e, col=header: self._on_header_click(col))

    def _on_header_click(self, column: str):
        """Handle header click for sorting."""
        if self.sort_column == column:
            # Toggle sort direction
            self.sort_ascending = not self.sort_ascending
        else:
            # New column, default to ascending
            self.sort_column = column
            self.sort_ascending = True

        # Update header display with sort indicator
        self._update_header_indicators()

        # Apply sorting to filtered_ports
        self._sort_ports()

        # Update the display
        self._update_list()

    def _update_header_indicators(self):
        """Update header labels to show sort direction."""
        base_headers = ["Port", "Protocol", "Process", "PID", "Status"]

        for header in base_headers:
            label = self.header_labels.get(header)
            if label:
                if header == self.sort_column:
                    # Show arrow for sorted column
                    arrow = " \u25b2" if self.sort_ascending else " \u25bc"  # Up/Down arrow
                    label.configure(text=header + arrow)
                else:
                    # No arrow for unsorted columns
                    label.configure(text=header)

    def _sort_ports(self):
        """Sort the filtered_ports based on current sort settings."""
        if not self.sort_column:
            return

        key = self.header_to_key.get(self.sort_column)
        if not key:
            return

        def get_sort_value(port):
            if key == "_risk":
                # Sort by risk level: safe < caution < critical
                risk = self.classifier.classify(port)
                risk_order = {"safe": 0, "caution": 1, "critical": 2}
                return risk_order.get(risk, 0)
            elif key == "port" or key == "pid":
                # Numeric sorting
                return port.get(key, 0)
            else:
                # String sorting (case-insensitive)
                return str(port.get(key, "")).lower()

        self.filtered_ports.sort(key=get_sort_value, reverse=not self.sort_ascending)

    def refresh(self):
        """Refresh the port list."""
        self._show_loading()
        self._hide_error()

        # Scan with error handling
        self.ports, error = self.port_scanner.scan_with_error()

        if error:
            self._show_error(error.message)
        else:
            self._hide_error()

        self._apply_filters()
        self._hide_loading()

    def _show_loading(self):
        """Show loading indicator."""
        self.loading_label.grid(row=5, column=0, pady=10)

    def _hide_loading(self):
        """Hide loading indicator."""
        self.loading_label.grid_forget()

    def _show_error(self, message: str):
        """Show error message in the port list view."""
        if not hasattr(self, 'error_frame'):
            self.error_frame = ctk.CTkFrame(self, fg_color="#FFEBEE")
            self.error_label = ctk.CTkLabel(
                self.error_frame,
                text="",
                font=ctk.CTkFont(size=12),
                text_color="#F44336",
                wraplength=400,
            )
            self.error_label.grid(row=0, column=0, padx=10, pady=5)

            self.retry_btn = ctk.CTkButton(
                self.error_frame,
                text="Retry",
                command=self.refresh,
                width=80,
                height=28,
                fg_color="#2196F3",
            )
            self.retry_btn.grid(row=0, column=1, padx=10, pady=5)

        self.error_label.configure(text=message)
        self.error_frame.grid(row=4, column=0, sticky="ew", padx=10, pady=10)

    def _hide_error(self):
        """Hide error message."""
        if hasattr(self, 'error_frame'):
            self.error_frame.grid_forget()

    def _apply_filters(self):
        """Apply search and filter to ports list."""
        search_text = self.search_var.get().lower()
        protocol = self.protocol_var.get()

        self.filtered_ports = []
        for port in self.ports:
            # Protocol filter
            if protocol != "All" and port.get("protocol", "").upper() != protocol:
                continue

            # Search filter
            if search_text:
                port_str = str(port.get("port", ""))
                process = port.get("process", "").lower()
                if search_text not in port_str and search_text not in process:
                    continue

            self.filtered_ports.append(port)

        # Apply current sorting if any
        self._sort_ports()

        self._update_list()
        self.count_label.configure(text=f"{len(self.filtered_ports)} ports found")

    def _update_list(self):
        """Update the port list display."""
        # Clear existing rows
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        # Reset row tracking
        self.row_frames = {}
        self.selected_row_frame = None

        if not self.filtered_ports:
            self.empty_label = ctk.CTkLabel(
                self.list_frame,
                text="No ports found",
                font=ctk.CTkFont(size=14),
            )
            self.empty_label.grid(row=0, column=0, pady=20)
            return

        # Create rows
        for i, port in enumerate(self.filtered_ports):
            self._create_row(i, port)

    def _create_row(self, index: int, port: Dict[str, Any]):
        """Create a port row."""
        from ..components.dialogs import Tooltip

        risk = self.classifier.classify(port)
        recommendation = self.classifier.get_recommendation(port)
        colors = {
            "safe": "#4CAF50",
            "caution": "#FF9800",
            "critical": "#F44336",
        }

        row_frame = ctk.CTkFrame(self.list_frame)
        row_frame.grid(row=index, column=0, sticky="ew", pady=2)
        row_frame.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)

        # Store reference to row frame for selection highlighting
        self.row_frames[index] = row_frame

        # Bind click event to the frame
        click_handler = lambda e, p=port, rf=row_frame: self._on_row_click(p, rf)
        row_frame.bind("<Button-1>", click_handler)

        # Port number with tooltip showing description
        port_num = port.get("port", "")
        port_label = ctk.CTkLabel(row_frame, text=str(port_num))
        port_label.grid(row=0, column=0, padx=10, pady=5, sticky="w")
        port_label.bind("<Button-1>", click_handler)

        # Add tooltip showing port description if available
        port_description = self.classifier.get_description(port_num)
        if port_description:
            Tooltip(port_label, f"Port {port_num}: {port_description}")

        # Protocol
        protocol_label = ctk.CTkLabel(row_frame, text=port.get("protocol", ""))
        protocol_label.grid(row=0, column=1, padx=10, pady=5, sticky="w")
        protocol_label.bind("<Button-1>", click_handler)

        # Process name
        process_label = ctk.CTkLabel(row_frame, text=port.get("process", ""))
        process_label.grid(row=0, column=2, padx=10, pady=5, sticky="w")
        process_label.bind("<Button-1>", click_handler)

        # PID
        pid_label = ctk.CTkLabel(row_frame, text=str(port.get("pid", "")))
        pid_label.grid(row=0, column=3, padx=10, pady=5, sticky="w")
        pid_label.bind("<Button-1>", click_handler)

        # Status indicator with tooltip showing recommendation
        status_label = ctk.CTkLabel(
            row_frame,
            text=risk.capitalize(),
            text_color=colors.get(risk, "#FFFFFF"),
        )
        status_label.grid(row=0, column=4, padx=10, pady=5, sticky="w")
        status_label.bind("<Button-1>", click_handler)

        # Add tooltip with recommendation text
        tooltip_text = recommendation.get("text", "")
        if port_description:
            tooltip_text = f"{port_description}\n{tooltip_text}"
        Tooltip(status_label, tooltip_text)

    def _on_row_click(self, port: Dict[str, Any], row_frame: ctk.CTkFrame):
        """Handle row click."""
        self.selected_port = port
        self.release_btn.configure(state="normal")

        # Visual highlight: reset previous selection
        if self.selected_row_frame is not None:
            # Reset to default background color (transparent)
            self.selected_row_frame.configure(fg_color="transparent")

        # Highlight the new selected row
        # Use a distinct highlight color that works in both light and dark mode
        highlight_color = "#2196F3"  # Blue primary color from design system
        row_frame.configure(fg_color=highlight_color)
        self.selected_row_frame = row_frame

        if self.on_command:
            from ..utils.platform import get_kill_command
            cmd = get_kill_command(port.get("pid", 0))
            self.on_command(cmd)

    def _on_release_click(self):
        """Handle release button click."""
        if not self.selected_port:
            return

        # Show confirmation dialog before port release
        from ..components.dialogs import ConfirmationDialog

        process_name = self.selected_port.get("process", "Unknown")
        port_num = self.selected_port.get("port", "?")
        pid = self.selected_port.get("pid", "?")

        # Create and display confirmation dialog
        self.confirmation_dialog = ConfirmationDialog(
            self.winfo_toplevel(),
            title="Confirm Port Release",
            message=f"Are you sure you want to release port {port_num}?",
            process_name=f"{process_name} (PID: {pid})",
            on_confirm=self._do_release,
            on_cancel=self._on_dialog_cancel,
        )

    def _do_release(self):
        """Execute the port release after confirmation."""
        if not self.selected_port:
            return

        from ..services.port_releaser import PortReleaser
        from ..components.dialogs import ErrorDialog, SuccessDialog, WarningDialog

        pid = self.selected_port.get("pid", 0)
        port_num = self.selected_port.get("port", "")
        process_name = self.selected_port.get("process", "")

        # Create releaser and attempt primary method
        releaser = PortReleaser()
        success, message, commands_tried = releaser.release(pid, process_name)

        # Send the primary command (first one tried) to CLI panel
        if commands_tried and self.on_command:
            # Send the first (primary) command to CLI panel
            self.on_command(commands_tried[0])

            # If multiple commands were tried, send them all for history
            for cmd in commands_tried[1:]:
                self.on_command(cmd)

        if success:
            # Post-release verification: confirm the process is actually terminated
            verified = releaser.verify_release(pid)

            if verified:
                # Show success dialog
                SuccessDialog(
                    self.winfo_toplevel(),
                    title="Port Released",
                    message=f"Port {port_num} has been released successfully.",
                    details=f"Process '{process_name}' (PID: {pid}) was terminated and verified.",
                )
            else:
                # Show warning - command succeeded but process may still be running
                WarningDialog(
                    self.winfo_toplevel(),
                    title="Release Unverified",
                    message=f"Port {port_num} release command executed, but verification failed.",
                    warning_details=f"Process '{process_name}' (PID: {pid}) may still be running. Try refreshing the port list.",
                )

            # Refresh the list to show updated ports
            self.refresh()
            # Clear selection since port may be gone
            self.selected_port = None
            self.release_btn.configure(state="disabled")
        else:
            # Build detailed error message with context and suggestions
            error_message = f"Failed to release port {port_num} ({process_name}, PID: {pid})."

            # Build detailed explanation with commands tried and suggestions
            details_parts = []

            # Add the actual error
            if message:
                details_parts.append(f"Error: {message}")

            # Add commands that were tried
            if commands_tried:
                details_parts.append(f"Commands tried: {len(commands_tried)}")

            # Add suggestions based on the error message
            suggestions = self._get_failure_suggestions(message, port_num, process_name)
            if suggestions:
                details_parts.append(f"Suggestion: {suggestions}")

            error_details = "\n".join(details_parts)

            # Show error dialog
            ErrorDialog(
                self.winfo_toplevel(),
                title="Release Failed",
                message=error_message,
                error_details=error_details,
                on_retry=self._do_release,
            )

    def _get_failure_suggestions(self, error_message: str, port_num: int, process_name: str) -> str:
        """Get suggestions for resolving release failures.

        Args:
            error_message: The error message from the release attempt
            port_num: The port number that failed to release
            process_name: The process name

        Returns:
            Suggestion string for the user
        """
        error_lower = error_message.lower() if error_message else ""

        if "access" in error_lower or "permission" in error_lower or "denied" in error_lower:
            return "Try running the application as Administrator."
        elif "not found" in error_lower or "no such" in error_lower:
            return "The process may have already terminated. Try refreshing the port list."
        elif "timeout" in error_lower:
            return "The process is not responding. Try force kill option."
        elif "system" in error_lower or port_num < 1024:
            return "This is a system-level port. Releasing it may require elevated privileges."
        elif "protected" in error_lower:
            return "This process is protected. It may be a critical system service."
        else:
            return "Try refreshing the list or running as Administrator."

    def _on_dialog_cancel(self):
        """Handle dialog cancel."""
        # Dialog is already destroyed by the dialog itself
        pass

    def _on_search_change(self, *args):
        """Handle search text change."""
        self._apply_filters()

    def _on_filter_change(self, *args):
        """Handle filter change."""
        self._apply_filters()

    def _clear_filters(self):
        """Clear all filters."""
        self.search_var.set("")
        self.protocol_var.set("All")
        self._apply_filters()
