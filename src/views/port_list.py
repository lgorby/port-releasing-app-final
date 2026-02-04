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
        """Create table column headers."""
        headers = ["Port", "Protocol", "Process", "PID", "Status"]
        weights = [1, 1, 2, 1, 1]

        for i, (header, weight) in enumerate(zip(headers, weights)):
            self.headers_frame.grid_columnconfigure(i, weight=weight)
            label = ctk.CTkLabel(
                self.headers_frame,
                text=header,
                font=ctk.CTkFont(weight="bold"),
            )
            label.grid(row=0, column=i, padx=10, pady=5, sticky="w")

    def refresh(self):
        """Refresh the port list."""
        self.ports = self.port_scanner.scan()
        self._apply_filters()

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

        self._update_list()
        self.count_label.configure(text=f"{len(self.filtered_ports)} ports found")

    def _update_list(self):
        """Update the port list display."""
        # Clear existing rows
        for widget in self.list_frame.winfo_children():
            widget.destroy()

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
        risk = self.classifier.classify(port)
        colors = {
            "safe": "#4CAF50",
            "caution": "#FF9800",
            "critical": "#F44336",
        }

        row_frame = ctk.CTkFrame(self.list_frame)
        row_frame.grid(row=index, column=0, sticky="ew", pady=2)
        row_frame.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)
        row_frame.bind("<Button-1>", lambda e, p=port: self._on_row_click(p))

        # Port number
        ctk.CTkLabel(row_frame, text=str(port.get("port", ""))).grid(
            row=0, column=0, padx=10, pady=5, sticky="w"
        )

        # Protocol
        ctk.CTkLabel(row_frame, text=port.get("protocol", "")).grid(
            row=0, column=1, padx=10, pady=5, sticky="w"
        )

        # Process name
        ctk.CTkLabel(row_frame, text=port.get("process", "")).grid(
            row=0, column=2, padx=10, pady=5, sticky="w"
        )

        # PID
        ctk.CTkLabel(row_frame, text=str(port.get("pid", ""))).grid(
            row=0, column=3, padx=10, pady=5, sticky="w"
        )

        # Status indicator
        status_label = ctk.CTkLabel(
            row_frame,
            text=risk.capitalize(),
            text_color=colors.get(risk, "#FFFFFF"),
        )
        status_label.grid(row=0, column=4, padx=10, pady=5, sticky="w")

    def _on_row_click(self, port: Dict[str, Any]):
        """Handle row click."""
        self.selected_port = port
        self.release_btn.configure(state="normal")

        if self.on_command:
            from ..utils.platform import get_kill_command
            cmd = get_kill_command(port.get("pid", 0))
            self.on_command(cmd)

    def _on_release_click(self):
        """Handle release button click."""
        if not self.selected_port:
            return

        # TODO: Show confirmation dialog and release port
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
