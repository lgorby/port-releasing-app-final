"""
Dashboard View - Displays port statistics and summary information.
"""

import customtkinter as ctk
from typing import TYPE_CHECKING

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

        self.port_scanner = port_scanner
        self.classifier = classifier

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

        # Scan ports
        ports = self.port_scanner.scan()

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
