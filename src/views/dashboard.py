"""
Dashboard View - Displays port statistics and summary information.
"""

import customtkinter as ctk
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from ..services.port_scanner import PortScanner
    from ..services.classifier import PortClassifier


class DashboardView(ctk.CTkFrame):
    """Dashboard view showing port statistics and risk level groupings."""

    def __init__(
        self,
        parent,
        port_scanner: "PortScanner",
        classifier: "PortClassifier",
        **kwargs
    ):
        """Initialize the dashboard view."""
        super().__init__(parent, **kwargs)

        self.parent = parent
        self.port_scanner = port_scanner
        self.classifier = classifier
        self.error_dialog: Optional["ErrorDialog"] = None

        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        """Set up the dashboard UI."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Title
        title = ctk.CTkLabel(
            self,
            text="Port Manager Dashboard",
            font=ctk.CTkFont(size=24, weight="bold"),
        )
        title.grid(row=0, column=0, pady=20)

        # Statistics cards frame
        self.cards_frame = ctk.CTkFrame(self)
        self.cards_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        self.cards_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Create statistic cards
        self._create_stat_cards()

        # Loading indicator (hidden by default)
        self.loading_label = ctk.CTkLabel(
            self,
            text="Scanning ports...",
            font=ctk.CTkFont(size=14),
        )

    def _create_stat_cards(self):
        """Create the statistics cards."""
        # Total ports card
        self.total_card = self._create_card(
            self.cards_frame, "Total Ports", "0", "#2196F3", 0
        )

        # Safe ports card
        self.safe_card = self._create_card(
            self.cards_frame, "Safe", "0", "#4CAF50", 1
        )

        # Caution ports card
        self.caution_card = self._create_card(
            self.cards_frame, "Caution", "0", "#FF9800", 2
        )

        # Critical ports card
        self.critical_card = self._create_card(
            self.cards_frame, "Critical", "0", "#F44336", 3
        )

    def _create_card(self, parent, title: str, value: str, color: str, column: int):
        """Create a statistics card."""
        card = ctk.CTkFrame(parent, corner_radius=10)
        card.grid(row=0, column=column, padx=10, pady=10, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)

        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=14),
        )
        title_label.grid(row=0, column=0, pady=(15, 5))

        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=ctk.CTkFont(size=36, weight="bold"),
            text_color=color,
        )
        value_label.grid(row=1, column=0, pady=(5, 15))

        return {"frame": card, "value_label": value_label}

    def refresh(self):
        """Refresh the dashboard data."""
        self._show_loading()
        self._hide_error()

        # Scan ports with error handling
        ports, error = self.port_scanner.scan_with_error()

        # Handle any errors that occurred
        if error:
            self._show_error(error.message)
        else:
            self._hide_error()

        # Classify ports
        stats = {"safe": 0, "caution": 0, "critical": 0}
        for port in ports:
            risk = self.classifier.classify(port)
            stats[risk] += 1

        # Update cards
        total = len(ports)
        self.total_card["value_label"].configure(text=str(total))
        self.safe_card["value_label"].configure(text=str(stats["safe"]))
        self.caution_card["value_label"].configure(text=str(stats["caution"]))
        self.critical_card["value_label"].configure(text=str(stats["critical"]))

        self._hide_loading()

    def _show_loading(self):
        """Show loading indicator."""
        self.loading_label.grid(row=2, column=0, pady=10)

    def _hide_loading(self):
        """Hide loading indicator."""
        self.loading_label.grid_forget()

    def _show_error(self, message: str):
        """Show error message in the dashboard."""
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
        self.error_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=10)

    def _hide_error(self):
        """Hide error message."""
        if hasattr(self, 'error_frame'):
            self.error_frame.grid_forget()

    def show_error_dialog(self, message: str, details: str = ""):
        """Show an error dialog with retry option."""
        from ..components.dialogs import ErrorDialog

        # Get the root window
        root = self.winfo_toplevel()

        self.error_dialog = ErrorDialog(
            root,
            title="Scan Error",
            message=message,
            error_details=details,
            on_retry=self.refresh,
        )
