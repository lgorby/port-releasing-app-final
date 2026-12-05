"""
Dashboard View - Displays port statistics and summary information.
"""

import customtkinter as ctk
from typing import TYPE_CHECKING, Optional, Callable, List, Dict, Any, Tuple
from collections import Counter

if TYPE_CHECKING:
    from ..services.port_scanner import PortScanner
    from ..services.classifier import PortClassifier
    from ..services.anomaly_detector import AnomalyDetector
    from ..services.security_score import SecurityScore
    from ..services.vulnerability_db import VulnerabilityDatabase


USAGE_TOP_N = 6  # The usage list shows this many programs


def split_top_programs(ranked: List[Tuple[str, int]], limit: int = USAGE_TOP_N) -> Tuple[List[Tuple[str, int]], int]:
    """Split a list of (program, count) pairs, already sorted, into the shown part and the number left out."""
    return ranked[:limit], max(0, len(ranked) - limit)


def critical_summary_title(count: int) -> str:
    """The summary line for critical ports: "1 Critical port" or "50 Critical ports"."""
    return f"{count} Critical port{'' if count == 1 else 's'}"


class DashboardView(ctk.CTkFrame):
    """Dashboard view showing port statistics and risk level groupings."""

    def __init__(
        self,
        parent,
        port_scanner: "PortScanner",
        classifier: "PortClassifier",
        anomaly_detector: "AnomalyDetector" = None,
        security_score: "SecurityScore" = None,
        vulnerability_db=None,
        on_process_click: Optional[Callable[[str], None]] = None,
        on_risk_card_click: Optional[Callable[[str], None]] = None,
        on_resolve_click: Optional[Callable[[int, int], None]] = None,
        **kwargs
    ):
        """Initialize the dashboard view.

        Args:
            parent: Parent widget
            port_scanner: PortScanner service instance
            classifier: PortClassifier service instance
            anomaly_detector: AnomalyDetector service instance
            security_score: SecurityScore service instance for security scoring
            vulnerability_db: VulnerabilityDatabase service instance (optional)
            on_process_click: Callback when a process is clicked in statistics
                              Receives the process name as argument
            on_risk_card_click: Callback when a risk level card is clicked
                               Receives risk level ("safe", "caution", "critical")
            on_resolve_click: Callback when resolve is clicked on an alert
                             Receives (port_num, pid) to navigate and pre-select
        """
        super().__init__(parent, **kwargs)

        self.parent = parent
        self.port_scanner = port_scanner
        self.classifier = classifier
        self.anomaly_detector = anomaly_detector
        self.security_score_service = security_score
        self.vulnerability_db = vulnerability_db
        self.on_process_click = on_process_click
        self.on_risk_card_click = on_risk_card_click
        self.on_resolve_click = on_resolve_click
        self.error_dialog: Optional["ErrorDialog"] = None
        self.ports: List[Dict[str, Any]] = []  # Store ports for statistics
        self.dismissed_alerts: set = set()  # Track dismissed alerts by port+pid
        self.critical_count: int = 0  # Set by refresh(); drives the first "Needs a look" item
        self.score_tooltip_visible: bool = False  # Track tooltip visibility
        self.improve_dialog_open: bool = False  # Track if Improve Score dialog is open
        self._tooltip_show_id: Optional[str] = None  # ID for scheduled tooltip show
        self._tooltip_hide_id: Optional[str] = None  # ID for scheduled tooltip hide

        # Column width tracking for resizable columns
        self.column_widths = [80, 60, 80, 190]  # Initial widths matching minsize values
        self.resize_active = False
        self.resize_column = None
        self.resize_start_x = 0

        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        """Set up the dashboard UI."""
        self.grid_columnconfigure(0, weight=1)  # Left column
        self.grid_columnconfigure(1, weight=1)  # Right column
        self.grid_rowconfigure(0, weight=0)  # Title and security score row
        self.grid_rowconfigure(1, weight=0)  # Cards row
        self.grid_rowconfigure(2, weight=1)  # Alerts/Port Usage container (expands)
        
        # Header frame (title only)
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        self.header_frame.grid_columnconfigure(0, weight=1)

        # Title
        title = ctk.CTkLabel(
            self.header_frame,
            text="Port Manager Dashboard",
            font=ctk.CTkFont(size=24, weight="bold"),
            anchor="w",
        )
        title.grid(row=0, column=0, sticky="w")

        # Statistics cards frame
        self.cards_frame = ctk.CTkFrame(self)
        self.cards_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        self.cards_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        self.cards_frame.grid_columnconfigure(4, weight=0)

        # Create statistic cards
        self._create_stat_cards()

        # Security Score Widget (positioned to the right of cards)
        self._create_security_score_widget()

        # Container for side-by-side layout of alerts and port usage
        self.content_container = ctk.CTkFrame(self, fg_color="transparent")
        self.content_container.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=20, pady=10)
        self.content_container.grid_columnconfigure(0, weight=7)   # Left column for alerts (reduced ~35%)
        self.content_container.grid_columnconfigure(1, weight=13)  # Right column for port usage (expanded ~65%)
        self.content_container.grid_rowconfigure(0, weight=1)

        # Suspicious ports alerts section
        self._create_alerts_section()

        # Port Usage Statistics section
        self._create_statistics_section()

        # Loading indicator (hidden by default)
        self.loading_label = ctk.CTkLabel(
            self,
            text="Scanning ports...",
            font=ctk.CTkFont(size=14),
        )

    def _create_alerts_section(self):
        """Create the suspicious ports alerts section."""
        # Container frame for alerts (will be positioned in content container)
        self.alerts_frame = ctk.CTkFrame(self.content_container, fg_color="#4A1A4E")
        self.alerts_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5))

        # Alerts header
        self.alerts_header_frame = ctk.CTkFrame(self.alerts_frame, fg_color="transparent")
        self.alerts_header_frame.pack(fill="x", padx=10, pady=(10, 5))

        self.alerts_title = ctk.CTkLabel(
            self.alerts_header_frame,
            text="Needs a look",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#E1BEE7",  # Light purple
        )
        self.alerts_title.pack(side="left")

        # Dismiss all button
        self.dismiss_all_btn = ctk.CTkButton(
            self.alerts_header_frame,
            text="Dismiss All",
            command=self._dismiss_all_alerts,
            width=100,
            height=28,
            fg_color="#7B1FA2",
            hover_color="#9C27B0",
        )
        self.dismiss_all_btn.pack(side="right", padx=5)

        # Scrollable frame for alert items
        self.alerts_list_frame = ctk.CTkScrollableFrame(
            self.alerts_frame,
            height=150,
            fg_color="transparent",
        )
        self.alerts_list_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.alerts_list_frame.grid_columnconfigure(0, weight=1)

    def _create_statistics_section(self):
        """Create the port usage statistics section."""
        # Container frame for the statistics section (positioned in content container)
        self.stats_frame = ctk.CTkFrame(self.content_container)
        self.stats_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
        self.stats_frame.grid_columnconfigure(0, weight=1)
        self.stats_frame.grid_rowconfigure(1, weight=1)

        # Section title
        stats_title = ctk.CTkLabel(
            self.stats_frame,
            text="Where the ports are used",
            font=ctk.CTkFont(size=18, weight="bold"),
        )
        stats_title.grid(row=0, column=0, pady=(15, 10), sticky="w", padx=15)

        # Scrollable frame for process list
        self.process_list_frame = ctk.CTkScrollableFrame(
            self.stats_frame,
            height=250,
        )
        self.process_list_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        # Configure the same columns as the header and data rows for proper alignment
        self.process_list_frame.grid_columnconfigure(0, weight=5, minsize=80)  # Process name
        self.process_list_frame.grid_columnconfigure(1, weight=2, minsize=60)   # Ports
        self.process_list_frame.grid_columnconfigure(2, weight=3, minsize=80)   # Instances
        self.process_list_frame.grid_columnconfigure(3, weight=3, minsize=190)  # Bar

        # Placeholder for empty state
        self.stats_empty_label = ctk.CTkLabel(
            self.process_list_frame,
            text="No port data available",
            font=ctk.CTkFont(size=12),
        )
        self.stats_empty_label.grid(row=0, column=0, pady=20)

    def _create_stat_cards(self):
        """Create the statistics cards."""
        # Total ports card (clickable - navigates to port list with no filters)
        self.total_card = self._create_card(
            self.cards_frame, "Ports in use", "0", "#2196F3", 0, clickable=True, risk_level="all"
        )

        # Safe ports card (clickable)
        self.safe_card = self._create_card(
            self.cards_frame, "Safe to release", "0", "#4CAF50", 1, clickable=True, risk_level="safe"
        )

        # Caution ports card (clickable)
        self.caution_card = self._create_card(
            self.cards_frame, "Caution", "0", "#FF9800", 2, clickable=True, risk_level="caution"
        )

        # Critical ports card (clickable)
        self.critical_card = self._create_card(
            self.cards_frame, "Critical", "0", "#F44336", 3, clickable=True, risk_level="critical"
        )

    def _create_card(self, parent, title: str, value: str, color: str, column: int, clickable: bool = False, risk_level: Optional[str] = None):
        """Create a statistics card.

        Args:
            parent: Parent frame
            title: Card title
            value: Card value
            color: Text color for value
            column: Grid column position
            clickable: Whether the card should be clickable
            risk_level: Risk level if clickable ("safe", "caution", "critical")
        """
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

        # Make card clickable if specified
        if clickable and risk_level:
            card.configure(cursor="hand2")

            # Add click handler to card and its children
            def on_card_click(event, rl=risk_level):
                if self.on_risk_card_click:
                    self.on_risk_card_click(rl)

            card.bind("<Button-1>", on_card_click)
            title_label.bind("<Button-1>", on_card_click)
            value_label.bind("<Button-1>", on_card_click)

            # Add hover effects
            original_fg = card.cget("fg_color")

            def on_enter(event):
                card.configure(fg_color="#404040")  # Slightly lighter on hover

            def on_leave(event):
                card.configure(fg_color=original_fg)

            card.bind("<Enter>", on_enter)
            card.bind("<Leave>", on_leave)
            title_label.bind("<Enter>", on_enter)
            title_label.bind("<Leave>", on_leave)
            value_label.bind("<Enter>", on_enter)
            value_label.bind("<Leave>", on_leave)

        return {"frame": card, "value_label": value_label}

    def _create_security_score_widget(self):
        """Create the prominent security score display widget."""
        # Security score container frame
        self.score_frame = ctk.CTkFrame(
            self.cards_frame,
            corner_radius=15,
            fg_color="#2E7D32",  # Default green (good score)
        )
        self.score_frame.grid(row=0, column=4, sticky="ew", padx=(20, 0))

        # Inner container for content
        score_inner = ctk.CTkFrame(self.score_frame, fg_color="transparent")
        score_inner.pack(padx=15, pady=10)

        # Score value display (large, prominent)
        self.score_value_label = ctk.CTkLabel(
            score_inner,
            text="--",
            font=ctk.CTkFont(size=36, weight="bold"),
            text_color="white",
        )
        self.score_value_label.pack()

        # Grade label (A, B, C, D, F)
        self.score_grade_label = ctk.CTkLabel(
            score_inner,
            text="Grade: --",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="white",
        )
        self.score_grade_label.pack()

        # Bottom row: "Security Score" label + "?" tooltip button
        score_bottom = ctk.CTkFrame(score_inner, fg_color="transparent")
        score_bottom.pack()

        self.score_title_label = ctk.CTkLabel(
            score_bottom,
            text="Security Score",
            font=ctk.CTkFont(size=11),
            text_color="#E8F5E9",  # Light green for subtitle
        )
        self.score_title_label.pack(side="left")

        # "?" button to show tooltip breakdown
        self.score_info_btn = ctk.CTkLabel(
            score_bottom,
            text="?",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#E8F5E9",
            width=18,
            cursor="hand2",
        )
        self.score_info_btn.pack(side="left", padx=(4, 0))
        self.score_info_btn.bind("<Enter>", self._show_score_tooltip)
        self.score_info_btn.bind("<Leave>", self._schedule_hide_tooltip)

        # Bind click events to show the Improve Score dialog
        self.score_frame.bind("<Button-1>", self._show_improve_score_dialog)
        self.score_value_label.bind("<Button-1>", self._show_improve_score_dialog)
        self.score_grade_label.bind("<Button-1>", self._show_improve_score_dialog)
        self.score_title_label.bind("<Button-1>", self._show_improve_score_dialog)
        self.score_frame.configure(cursor="hand2")

        # Tooltip frame (hidden by default)
        self.score_tooltip: Optional[ctk.CTkToplevel] = None

    def _show_score_tooltip(self, event):
        """Schedule tooltip to appear after a delay on hover over the ? button."""
        # Don't show if the Improve Score dialog is open
        if self.improve_dialog_open:
            return

        # Cancel any pending hide
        if hasattr(self, '_tooltip_hide_id') and self._tooltip_hide_id:
            self.after_cancel(self._tooltip_hide_id)
            self._tooltip_hide_id = None

        # Don't show if already visible
        if self.score_tooltip_visible:
            return

        # Schedule the tooltip to appear after 350ms delay
        if hasattr(self, '_tooltip_show_id') and self._tooltip_show_id:
            self.after_cancel(self._tooltip_show_id)
        self._tooltip_show_id = self.after(350, self._display_score_tooltip)

    def _display_score_tooltip(self):
        """Actually display the score breakdown tooltip."""
        # Cancel any pending hide first
        if hasattr(self, '_tooltip_hide_id') and self._tooltip_hide_id:
            self.after_cancel(self._tooltip_hide_id)
            self._tooltip_hide_id = None

        # Get the breakdown from the security score service
        if not self.security_score_service:
            return

        breakdown = self.security_score_service.get_last_breakdown()
        if not breakdown:
            return

        self.score_tooltip_visible = True

        # Create tooltip window
        self.score_tooltip = ctk.CTkToplevel(self.winfo_toplevel())
        self.score_tooltip.withdraw()  # Hide initially to prevent flicker
        self.score_tooltip.overrideredirect(True)  # No window decorations
        self.score_tooltip.attributes("-topmost", True)

        # Tooltip content frame
        tooltip_frame = ctk.CTkFrame(
            self.score_tooltip,
            corner_radius=10,
            fg_color="#2C3E50",
            border_width=2,
            border_color="#34495E",
        )
        tooltip_frame.pack(fill="both", expand=True)

        # Tooltip title
        title_label = ctk.CTkLabel(
            tooltip_frame,
            text=f"Security Score: {breakdown.total_score}/100",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="white",
        )
        title_label.pack(padx=15, pady=(10, 5), anchor="w")

        # Grade with description
        grade_descriptions = self.security_score_service.get_grade_descriptions()
        grade_desc = grade_descriptions.get(breakdown.grade, "")
        grade_label = ctk.CTkLabel(
            tooltip_frame,
            text=f"Grade {breakdown.grade}: {grade_desc}",
            font=ctk.CTkFont(size=11),
            text_color="#BDC3C7",
            wraplength=280,
            justify="left",
        )
        grade_label.pack(padx=15, pady=(0, 10), anchor="w")

        # Divider
        divider = ctk.CTkFrame(tooltip_frame, height=1, fg_color="#34495E")
        divider.pack(fill="x", padx=10, pady=5)

        # Score breakdown section
        breakdown_title = ctk.CTkLabel(
            tooltip_frame,
            text="Score Breakdown:",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#ECF0F1",
        )
        breakdown_title.pack(padx=15, pady=(5, 5), anchor="w")

        # Base score
        base_label = ctk.CTkLabel(
            tooltip_frame,
            text=f"  Base Score: {breakdown.base_score}",
            font=ctk.CTkFont(size=11),
            text_color="#2ECC71",  # Green
        )
        base_label.pack(padx=15, pady=1, anchor="w")

        # Deductions
        deductions = []
        if breakdown.suspicious_ports_deduction > 0:
            deductions.append((f"Suspicious Ports ({breakdown.suspicious_count})", breakdown.suspicious_ports_deduction, "#E74C3C"))
        if breakdown.critical_ports_deduction > 0:
            deductions.append((f"Critical Ports ({breakdown.critical_count})", breakdown.critical_ports_deduction, "#E67E22"))
        if breakdown.caution_ports_deduction > 0:
            deductions.append((f"Caution Ports ({breakdown.caution_count})", breakdown.caution_ports_deduction, "#F39C12"))
        if breakdown.anomaly_deduction > 0:
            deductions.append((f"Anomalies ({breakdown.anomaly_count})", breakdown.anomaly_deduction, "#9B59B6"))
        if breakdown.conflict_deduction > 0:
            deductions.append((f"Port Conflicts ({breakdown.conflict_count})", breakdown.conflict_deduction, "#E91E63"))
        if breakdown.high_port_count_deduction > 0:
            deductions.append((f"High Port Count ({breakdown.total_ports})", breakdown.high_port_count_deduction, "#95A5A6"))

        for name, value, color in deductions:
            deduction_label = ctk.CTkLabel(
                tooltip_frame,
                text=f"  - {name}: -{value}",
                font=ctk.CTkFont(size=11),
                text_color=color,
            )
            deduction_label.pack(padx=15, pady=1, anchor="w")

        if not deductions:
            no_issues_label = ctk.CTkLabel(
                tooltip_frame,
                text="  No issues detected!",
                font=ctk.CTkFont(size=11),
                text_color="#2ECC71",
            )
            no_issues_label.pack(padx=15, pady=1, anchor="w")

        # Total ports
        total_label = ctk.CTkLabel(
            tooltip_frame,
            text=f"\nTotal Ports Monitored: {breakdown.total_ports}",
            font=ctk.CTkFont(size=11),
            text_color="#BDC3C7",
        )
        total_label.pack(padx=15, pady=(5, 10), anchor="w")

        # Position tooltip near the score widget
        self.score_tooltip.update_idletasks()
        score_x = self.score_frame.winfo_rootx()
        score_y = self.score_frame.winfo_rooty()
        score_height = self.score_frame.winfo_height()

        tooltip_width = tooltip_frame.winfo_reqwidth()
        tooltip_height = tooltip_frame.winfo_reqheight()

        # Position below and to the left of the score widget
        x = score_x - tooltip_width + self.score_frame.winfo_width()
        y = score_y + score_height + 5

        self.score_tooltip.geometry(f"+{x}+{y}")
        self.score_tooltip.deiconify()  # Show the tooltip

        # Bind tooltip events to keep it visible when hovering over it
        self.score_tooltip.bind("<Enter>", self._cancel_hide_tooltip)
        self.score_tooltip.bind("<Leave>", self._schedule_hide_tooltip)

    def _schedule_hide_tooltip(self, event):
        """Schedule tooltip to be hidden after a delay when mouse leaves."""
        # Cancel any pending show operation
        if hasattr(self, '_tooltip_show_id') and self._tooltip_show_id:
            self.after_cancel(self._tooltip_show_id)
            self._tooltip_show_id = None

        # Schedule the tooltip to hide after .2 seconds
        if hasattr(self, '_tooltip_hide_id') and self._tooltip_hide_id:
            self.after_cancel(self._tooltip_hide_id)
        self._tooltip_hide_id = self.after(200, self._hide_score_tooltip)

    def _cancel_hide_tooltip(self, event):
        """Cancel the scheduled tooltip hide."""
        if hasattr(self, '_tooltip_hide_id') and self._tooltip_hide_id:
            self.after_cancel(self._tooltip_hide_id)
            self._tooltip_hide_id = None

    def _hide_score_tooltip(self):
        """Hide the score breakdown tooltip."""
        if self.score_tooltip:
            try:
                self.score_tooltip.destroy()
            except Exception:
                pass
            self.score_tooltip = None
        self.score_tooltip_visible = False
        if hasattr(self, '_tooltip_hide_id'):
            self._tooltip_hide_id = None

    def _show_improve_score_dialog(self, event=None):
        """Show the Improve Score dialog when the score widget is clicked."""
        if self.improve_dialog_open:
            return

        self._hide_score_tooltip()

        if not self.security_score_service:
            return

        breakdown = self.security_score_service.get_last_breakdown()
        if not breakdown:
            return

        from ..components.dialogs import ImproveScoreDialog

        self.improve_dialog_open = True
        dialog = ImproveScoreDialog(
            self.winfo_toplevel(),
            breakdown=breakdown,
            security_score_service=self.security_score_service,
            on_fix_click=self._on_improve_score_fix,
            on_close=self._on_improve_dialog_close,
        )

    def _on_improve_dialog_close(self):
        """Reset flag when the Improve Score dialog is closed."""
        self.improve_dialog_open = False

    def _on_improve_score_fix(self, category_key: str):
        """Handle fix button from the Improve Score dialog.

        Args:
            category_key: Category identifier like "suspicious", "critical", etc.
        """
        if category_key == "conflict":
            if self.on_risk_card_click:
                self.on_risk_card_click("conflicts")
        elif category_key in ("suspicious", "high_port_count"):
            if self.on_risk_card_click:
                self.on_risk_card_click("all")
        elif category_key == "critical":
            if self.on_risk_card_click:
                self.on_risk_card_click("critical")
        elif category_key == "caution":
            if self.on_risk_card_click:
                self.on_risk_card_click("caution")
        elif category_key == "anomaly":
            self._dismiss_all_anomalies()

    def _dismiss_all_anomalies(self):
        """Dismiss all anomaly alerts and refresh."""
        if self.anomaly_detector:
            for anomaly in self.anomaly_detector.get_anomalies():
                anomaly_type = anomaly.get("type", "unknown")
                if anomaly_type == "new_process":
                    alert_key = ("anomaly", anomaly.get("process"), anomaly.get("pid"))
                elif anomaly_type == "port_spike":
                    alert_key = ("anomaly", "spike", anomaly.get("current_count"))
                else:
                    alert_key = ("anomaly", anomaly_type, str(anomaly))
                self.dismissed_alerts.add(alert_key)
        self._refresh_alerts()

    def _update_security_score(self, ports: List[Dict[str, Any]], anomalies: List[Dict[str, Any]] = None):
        """Update the security score display.

        Args:
            ports: List of port dictionaries from the scanner
            anomalies: List of anomaly dictionaries from anomaly detector
        """
        if not self.security_score_service:
            return

        if anomalies is None:
            anomalies = []

        # Calculate the score
        breakdown = self.security_score_service.calculate(
            ports,
            anomalies,
            self.classifier
        )

        # Update the score display
        self.score_value_label.configure(text=str(breakdown.total_score))
        self.score_grade_label.configure(text=f"Grade: {breakdown.grade}")

        # Update colors based on status
        if breakdown.status == "good":
            fg_color = "#2E7D32"  # Green
            subtitle_color = "#E8F5E9"
        elif breakdown.status == "caution":
            fg_color = "#E65100"  # Orange
            subtitle_color = "#FFF3E0"
        else:  # poor
            fg_color = "#C62828"  # Red
            subtitle_color = "#FFEBEE"

        self.score_frame.configure(fg_color=fg_color)
        self.score_title_label.configure(text_color=subtitle_color)


    def _update_statistics(self, ports: List[Dict[str, Any]]):
        """Update the port usage statistics display.

        Args:
            ports: List of port dictionaries from the scanner
        """
        # Clear existing process rows
        for widget in self.process_list_frame.winfo_children():
            widget.destroy()

        if not ports:
            self.stats_empty_label = ctk.CTkLabel(
                self.process_list_frame,
                text="No port data available",
                font=ctk.CTkFont(size=12),
            )
            self.stats_empty_label.grid(row=0, column=0, pady=20)
            return

        # Count ports per process
        process_counts = Counter()
        process_pids = {}  # Track PIDs for each process

        for port in ports:
            process_name = port.get("process", "Unknown")
            pid = port.get("pid", 0)
            process_counts[process_name] += 1
            # Track unique PIDs per process
            if process_name not in process_pids:
                process_pids[process_name] = set()
            process_pids[process_name].add(pid)

        # Sort by port count (descending)
        sorted_processes = process_counts.most_common()
        total_ports = len(ports)

        # Create header row using dedicated method
        self._create_process_table_header(self.process_list_frame)

        # Create rows for the top programs; the rest are counted in one line below them
        max_count = sorted_processes[0][1] if sorted_processes else 1
        shown, left_out = split_top_programs(sorted_processes)

        for i, (process_name, count) in enumerate(shown):
            self._create_process_row(
                i + 1,  # Start at row 1 (after header)
                process_name,
                count,
                len(process_pids.get(process_name, set())),
                max_count,
                total_ports,
            )

        if left_out:
            ctk.CTkLabel(
                self.process_list_frame,
                text=f"and {left_out} more program{'' if left_out == 1 else 's'}",
                font=ctk.CTkFont(size=12),
                text_color="#8B93A1",
                anchor="w",
            ).grid(row=len(shown) + 1, column=0, columnspan=4, sticky="w", padx=5, pady=(8, 0))

    def _create_process_row(
        self,
        row_index: int,
        process_name: str,
        port_count: int,
        instance_count: int,
        max_count: int,
        total_ports: int,
    ):
        """Create a row for a process in the statistics section.

        Args:
            row_index: Grid row index
            process_name: Name of the process
            port_count: Number of ports used by this process
            instance_count: Number of unique PIDs for this process
            max_count: Maximum port count (for bar scaling)
            total_ports: Total number of ports (for percentage)
        """
        # Determine if this is a top process (for highlighting)
        is_top = row_index <= 3
        text_color = "#2196F3" if is_top else None

        # Column 0: Process name (clickable)
        name_label = ctk.CTkLabel(
            self.process_list_frame,
            text=process_name,
            font=ctk.CTkFont(size=12, weight="bold" if is_top else "normal"),
            text_color=text_color,
            cursor="hand2",
            anchor="w",
        )
        name_label.grid(row=row_index, column=0, sticky="w", padx=5, pady=2)

        # Bind click event for navigation
        if self.on_process_click:
            name_label.bind(
                "<Button-1>",
                lambda e, pn=process_name: self.on_process_click(pn)
            )
            # Add hover effect
            name_label.bind("<Enter>", lambda e: name_label.configure(
                font=ctk.CTkFont(size=12, weight="bold", underline=True)
            ))
            name_label.bind("<Leave>", lambda e: name_label.configure(
                font=ctk.CTkFont(size=12, weight="bold" if is_top else "normal", underline=False)
            ))

        # Column 1: Port count
        count_label = ctk.CTkLabel(
            self.process_list_frame,
            text=str(port_count),
            font=ctk.CTkFont(size=12),
            text_color=text_color,
            anchor="center",
        )
        count_label.grid(row=row_index, column=1, sticky="ew", padx=5, pady=2)

        # Column 2: Instance count (number of PIDs)
        instance_label = ctk.CTkLabel(
            self.process_list_frame,
            text=str(instance_count),
            font=ctk.CTkFont(size=12),
            anchor="center",
        )
        instance_label.grid(row=row_index, column=2, sticky="ew", padx=5, pady=2)

        # Column 3: Visual bar showing relative usage
        bar_container = ctk.CTkFrame(self.process_list_frame, fg_color="transparent", height=16)
        bar_container.grid(row=row_index, column=3, sticky="ew", padx=5, pady=2)
        bar_container.grid_propagate(False)

        # Calculate bar width (percentage of max)
        percentage = (port_count / max_count) * 100 if max_count > 0 else 0
        bar_color = "#2196F3" if is_top else "#64B5F6"

        bar = ctk.CTkProgressBar(bar_container, height=12)
        bar.pack(fill="x", pady=2)
        bar.set(percentage / 100)
        bar.configure(progress_color=bar_color)

    def _create_process_table_header(self, parent_frame):
        """Create the header row for the process table with resizable columns.

        Args:
            parent_frame: The frame to add the header to
        """
        headers = ["Process", "Ports", "Instances", "Usage"]
        header_config = [
            ("w", "ew"),      # Column 0: Process - left align, expanded
            ("center", "ew"), # Column 1: Ports - center align, expanded
            ("center", "ew"), # Column 2: Instances - center align, expanded
            ("w", "ew"),     # Column 3: Usage - left align, expanded
        ]

        # Grid headers directly into parent frame
        for col, (text, (anchor, sticky)) in enumerate(zip(headers, header_config)):
            label = ctk.CTkLabel(
                parent_frame,
                text=text,
                font=ctk.CTkFont(size=12, weight="bold"),
                anchor=anchor,
            )
            label.grid(row=0, column=col, sticky=sticky, padx=5, pady=(0, 5))

            # Add resize handle on right edge (except after last column)
            if col < len(headers) - 1:
                # Create a thin frame on the right edge for resize dragging
                resize_handle = ctk.CTkFrame(
                    parent_frame,
                    width=3,
                    height=20,
                    fg_color="#666666",
                    corner_radius=0
                )
                resize_handle.grid(row=0, column=col, sticky="e", padx=0, pady=0)
                resize_handle.grid_propagate(False)

                # Bind mouse events for column resizing
                resize_handle.bind("<Enter>", lambda e, c=col: self._on_resize_enter(e, c))
                resize_handle.bind("<Leave>", lambda e, c=col: self._on_resize_leave(e, c))
                resize_handle.bind("<Button-1>", lambda e, c=col: self._on_divider_press(e, c))
                resize_handle.bind("<B1-Motion>", lambda e, c=col: self._on_divider_drag(e, c))
                resize_handle.bind("<ButtonRelease-1>", lambda e, c=col: self._on_divider_release(e, c))

        return None

    def _on_resize_enter(self, event, column):
        """Change cursor when hovering over resize handle."""
        event.widget.configure(cursor="sb_h_double_arrow")

    def _on_resize_leave(self, event, column):
        """Reset cursor when leaving resize handle."""
        event.widget.configure(cursor="")

    def _on_divider_press(self, event, column):
        """Start column resize operation."""
        self.resize_active = True
        self.resize_column = column
        self.resize_start_x = event.x_root

    def _on_divider_drag(self, event, column):
        """Handle column resize dragging."""
        if not self.resize_active:
            return

        # Calculate the change in position
        delta = event.x_root - self.resize_start_x

        # Update the width of the current column
        if delta != 0:
            self.column_widths[column] = max(40, self.column_widths[column] + delta)
            self.resize_start_x = event.x_root

            # Apply the new width to the grid column
            self.process_list_frame.grid_columnconfigure(column, minsize=self.column_widths[column])

    def _on_divider_release(self, event, column):
        """Finish column resize operation."""
        self.resize_active = False
        self.resize_column = None

    def refresh(self):
        """Refresh the dashboard data."""
        self._show_loading()
        self._hide_error()

        # Scan ports with error handling
        self.ports, error = self.port_scanner.scan_with_error()

        # Handle any errors that occurred
        if error:
            self._show_error(error.message)
        else:
            self._hide_error()

        # Classify ports
        stats = {"safe": 0, "caution": 0, "critical": 0}
        suspicious_ports = []
        conflict_ports = []
        vulnerable_ports = []
        for port in self.ports:
            risk = self.classifier.classify(port)
            stats[risk] += 1

            # Check for suspicious ports
            if self.classifier.is_suspicious(port):
                suspicious_ports.append(port)

            # Check for port conflicts
            if self.classifier.has_conflict(port) or self.classifier.has_socket_issue(port):
                conflict_ports.append(port)

            # Check for vulnerabilities
            if self.vulnerability_db:
                vuln_info = self.vulnerability_db.get_vulnerability_summary(port)
                if vuln_info:
                    port["_vulnerability_info"] = vuln_info
                    vulnerable_ports.append(port)

        # Update cards
        total = len(self.ports)
        self.critical_count = stats["critical"]
        self.total_card["value_label"].configure(text=str(total))
        self.safe_card["value_label"].configure(text=str(stats["safe"]))
        self.caution_card["value_label"].configure(text=str(stats["caution"]))
        self.critical_card["value_label"].configure(text=str(stats["critical"]))

        # Run anomaly detection
        anomalies = []
        if self.anomaly_detector:
            anomalies = self.anomaly_detector.analyze(self.ports)

        # Update alerts for suspicious, conflicting ports, vulnerabilities, and anomalies
        self._update_alerts(suspicious_ports, conflict_ports, anomalies, vulnerable_ports)

        # Update security score
        self._update_security_score(self.ports, anomalies)

        # Update port usage statistics
        self._update_statistics(self.ports)

        self._hide_loading()

    def _update_alerts(self, suspicious_ports: List[Dict[str, Any]], conflict_ports: List[Dict[str, Any]] = None, anomalies: List[Dict[str, Any]] = None, vulnerable_ports: List[Dict[str, Any]] = None):
        """Update the alerts section with suspicious, conflicting ports, vulnerabilities, and anomalies.

        Args:
            suspicious_ports: List of port dictionaries that are suspicious
            conflict_ports: List of port dictionaries with conflicts
            anomalies: List of anomaly dictionaries from anomaly detector
            vulnerable_ports: List of port dictionaries with known vulnerabilities
        """
        if conflict_ports is None:
            conflict_ports = []
        if anomalies is None:
            anomalies = []
        if vulnerable_ports is None:
            vulnerable_ports = []

        # Clear existing alert items
        for widget in self.alerts_list_frame.winfo_children():
            widget.destroy()

        # Filter out dismissed alerts
        visible_suspicious = []
        for port in suspicious_ports:
            alert_key = ("suspicious", port.get("port"), port.get("pid"))
            if alert_key not in self.dismissed_alerts:
                visible_suspicious.append(port)

        visible_conflicts = []
        for port in conflict_ports:
            alert_key = ("conflict", port.get("port"), port.get("pid"))
            if alert_key not in self.dismissed_alerts:
                visible_conflicts.append(port)

        visible_vulnerabilities = []
        for port in vulnerable_ports:
            vuln_info = port.get("_vulnerability_info", {})
            cve_id = vuln_info.get("most_severe", {}).get("cve_id", "")
            alert_key = ("vulnerability", port.get("port"), cve_id)
            if alert_key not in self.dismissed_alerts:
                visible_vulnerabilities.append(port)

        visible_anomalies = []
        for anomaly in anomalies:
            # Create unique key for anomaly
            anomaly_type = anomaly.get("type", "unknown")
            if anomaly_type == "new_process":
                alert_key = ("anomaly", anomaly.get("process"), anomaly.get("pid"))
            elif anomaly_type == "port_spike":
                alert_key = ("anomaly", "spike", anomaly.get("current_count"))
            else:
                alert_key = ("anomaly", anomaly_type, str(anomaly))

            if alert_key not in self.dismissed_alerts:
                visible_anomalies.append(anomaly)

        total_alerts = len(visible_suspicious) + len(visible_conflicts) + len(visible_anomalies) + len(visible_vulnerabilities)

        # Hide alerts section if no alerts and no critical ports to summarise
        show_critical_summary = self.critical_count > 0
        if total_alerts == 0 and not show_critical_summary:
            self.alerts_frame.grid_forget()
            # Content container still visible, just alerts section hidden
            return

        # Show alerts section
        self.alerts_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5))

        # Update header with count
        alert_parts = []
        if visible_vulnerabilities:
            alert_parts.append(f"{len(visible_vulnerabilities)} vulnerabilit{'ies' if len(visible_vulnerabilities) != 1 else 'y'}")
        if visible_suspicious:
            alert_parts.append(f"{len(visible_suspicious)} suspicious")
        if visible_conflicts:
            alert_parts.append(f"{len(visible_conflicts)} conflict{'s' if len(visible_conflicts) != 1 else ''}")
        if visible_anomalies:
            alert_parts.append(f"{len(visible_anomalies)} anomal{'ies' if len(visible_anomalies) != 1 else 'y'}")

        title_text = "Needs a look"
        if alert_parts:
            title_text += f" ({', '.join(alert_parts)})"
        self.alerts_title.configure(text=title_text)

        # Create alert items - critical summary first, then vulnerabilities (most critical), anomalies, suspicious, conflicts
        row_index = 0
        if show_critical_summary:
            self._create_critical_summary_item(row_index)
            row_index += 1
        for port in visible_vulnerabilities:
            self._create_vulnerability_alert_item(row_index, port)
            row_index += 1

        for anomaly in visible_anomalies:
            self._create_anomaly_alert_item(row_index, anomaly)
            row_index += 1

        for port in visible_suspicious:
            self._create_alert_item(row_index, port, alert_type="suspicious")
            row_index += 1

        for port in visible_conflicts:
            self._create_alert_item(row_index, port, alert_type="conflict")
            row_index += 1

    def _make_alert_clickable(self, widgets: list, process_name: str, hover_color: str, original_bg: str):
        """Make alert widgets clickable to navigate to the port list filtered by process.

        Args:
            widgets: List of widgets to bind click and hover events to
            process_name: Process name to filter by in port list
            hover_color: Background color on hover
            original_bg: Original background color to restore on leave
        """
        if not self.on_process_click or not process_name or process_name == "Unknown":
            return

        # Find the item_frame (first CTkFrame in the list, which is the alert card)
        item_frame = widgets[0] if widgets else None

        def on_click(event, pn=process_name):
            self.on_process_click(pn)

        # Use a set to track whether the mouse is over any of the clickable widgets,
        # so moving between child widgets doesn't flicker the hover state.
        hover_refs = [0]  # Use list for mutability in closures

        def on_enter(event):
            hover_refs[0] += 1
            if item_frame and hover_refs[0] == 1:
                item_frame.configure(fg_color=hover_color)

        def on_leave(event):
            hover_refs[0] -= 1
            if item_frame and hover_refs[0] <= 0:
                hover_refs[0] = 0
                item_frame.configure(fg_color=original_bg)

        for widget in widgets:
            widget.configure(cursor="hand2")
            widget.bind("<Button-1>", on_click)
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)

    def _create_critical_summary_item(self, index: int):
        """Create the one-line summary of critical ports, with a button that opens them in the list."""
        item_frame = ctk.CTkFrame(self.alerts_list_frame, fg_color="#3F1A1A", corner_radius=8)
        item_frame.grid(row=index, column=0, sticky="ew", pady=3)
        item_frame.grid_columnconfigure(0, weight=1)

        text_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        text_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        ctk.CTkLabel(
            text_frame,
            text=critical_summary_title(self.critical_count),
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#FF8A80",
            anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(
            text_frame,
            text="Review before releasing anything.",
            font=ctk.CTkFont(size=11),
            text_color="#F4B6B0",
            anchor="w",
        ).pack(anchor="w")

        if self.on_risk_card_click:
            view_btn = ctk.CTkButton(
                item_frame,
                text="View in list",
                command=lambda: self.on_risk_card_click("critical"),
                width=100,
                height=26,
                font=ctk.CTkFont(size=11),
            )
            view_btn.grid(row=0, column=1, padx=10, pady=10)

    def _create_alert_item(self, index: int, port: Dict[str, Any], alert_type: str = "suspicious"):
        """Create an individual alert item.

        Args:
            index: Row index
            port: Port dictionary
            alert_type: Type of alert - "suspicious" or "conflict"
        """
        port_num = port.get("port", 0)
        process = port.get("process", "Unknown")
        pid = port.get("pid", 0)

        # Extra info for conflicts
        conflict_info = None
        explanation = ""
        suggestion = ""
        severity = ""

        # Different colors for different alert types
        if alert_type == "conflict":
            conflict_info = self.classifier.get_conflict_info(port)
            reason = conflict_info.get("message", "Port conflict detected") if conflict_info else "Port conflict"
            severity = conflict_info.get("severity", "low") if conflict_info else "low"
            explanation = conflict_info.get("explanation", "") if conflict_info else ""
            suggestion = conflict_info.get("suggestion", "") if conflict_info else ""

            # Color scheme based on severity
            if severity == "high":
                bg_color = "#880E4F"  # Dark pink for high severity
                hover_color = "#AD1457"
            elif severity == "medium":
                bg_color = "#4A148C"  # Deep purple for medium
                hover_color = "#6A1B9A"
            else:
                bg_color = "#1A237E"  # Dark blue for low severity
                hover_color = "#283593"
            text_color = "#FCE4EC"
            reason_color = "#F48FB1"
            icon = "!"
        else:
            bg_color = "#6A1B9A"  # Purple for suspicious
            text_color = "#F3E5F5"
            reason_color = "#CE93D8"
            hover_color = "#8E24AA"
            reason = self.classifier.get_suspicious_reason(port_num) or "Suspicious port"
            icon = "⚠️"

        # Alert item frame
        item_frame = ctk.CTkFrame(self.alerts_list_frame, fg_color=bg_color, corner_radius=8)
        item_frame.grid(row=index, column=0, sticky="ew", pady=3)
        item_frame.grid_columnconfigure(1, weight=1)

        # Warning icon
        icon_label = ctk.CTkLabel(
            item_frame,
            text=icon,
            font=ctk.CTkFont(size=20),
            width=30,
        )
        icon_label.grid(row=0, column=0, padx=(10, 5), pady=10)

        # Alert content frame
        content_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        content_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        content_frame.grid_columnconfigure(0, weight=1)

        # Track labels that need dynamic wraplength
        wrap_labels = []

        # Port and process info with severity badge for conflicts
        title_text = f"Port {port_num} - {process} (PID: {pid})"
        if alert_type == "conflict":
            severity_labels = {"high": "ACTION NEEDED", "medium": "MONITOR", "low": "INFO"}
            severity_tag = severity_labels.get(severity, "INFO")
            title_text = f"[{severity_tag}] {title_text}"

        title_label = ctk.CTkLabel(
            content_frame,
            text=title_text,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=text_color,
            anchor="w",
            wraplength=1,
        )
        title_label.grid(row=0, column=0, sticky="ew")
        wrap_labels.append(title_label)

        # Reason
        if reason:
            reason_label = ctk.CTkLabel(
                content_frame,
                text=reason,
                font=ctk.CTkFont(size=11),
                text_color=reason_color,
                anchor="w",
                wraplength=1,
            )
            reason_label.grid(row=1, column=0, sticky="ew")
            wrap_labels.append(reason_label)

        # Explanation (for conflicts - helps user understand what this means)
        row_idx = 2
        if explanation:
            explanation_label = ctk.CTkLabel(
                content_frame,
                text=explanation,
                font=ctk.CTkFont(size=10),
                text_color="#B0BEC5",
                anchor="w",
                wraplength=1,
                justify="left",
            )
            explanation_label.grid(row=row_idx, column=0, sticky="ew", pady=(2, 0))
            wrap_labels.append(explanation_label)
            row_idx += 1

        # Suggestion (for conflicts - tells user what to do)
        if suggestion:
            suggestion_label = ctk.CTkLabel(
                content_frame,
                text=f"Suggestion: {suggestion}",
                font=ctk.CTkFont(size=10, slant="italic"),
                text_color="#80CBC4",
                anchor="w",
                wraplength=1,
                justify="left",
            )
            suggestion_label.grid(row=row_idx, column=0, sticky="ew", pady=(2, 0))
            wrap_labels.append(suggestion_label)
            row_idx += 1

        # Score improvement hint
        if self.security_score_service:
            improvement = self.security_score_service.estimate_improvement(alert_type)
            if improvement > 0:
                hint_label = ctk.CTkLabel(
                    content_frame,
                    text=f"Resolving this could improve your score by +{improvement} points",
                    font=ctk.CTkFont(size=9),
                    text_color="#4CAF50",
                    anchor="w",
                    wraplength=1,
                )
                hint_label.grid(row=row_idx, column=0, sticky="ew", pady=(3, 0))
                wrap_labels.append(hint_label)

        # Dynamically adjust wraplength when the content frame resizes
        def _update_wraplength(event, labels=wrap_labels):
            new_width = event.width - 10  # Small margin
            if new_width > 20:
                for lbl in labels:
                    try:
                        lbl.configure(wraplength=new_width)
                    except Exception:
                        pass

        content_frame.bind("<Configure>", _update_wraplength)

        # Buttons frame
        btn_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        btn_frame.grid(row=0, column=2, padx=5, pady=10)

        # Resolve/View button
        resolve_text = "Show details"
        if self.on_resolve_click:
            resolve_btn = ctk.CTkButton(
                btn_frame,
                text=resolve_text,
                command=lambda pn=port_num, p=pid: self.on_resolve_click(pn, p),
                width=60,
                height=24,
                font=ctk.CTkFont(size=10),
                fg_color="transparent",
                border_width=1,
                text_color=text_color,
                border_color=text_color,
                hover_color=hover_color,
            )
            resolve_btn.grid(row=0, column=0, padx=2)

        # Dismiss button
        dismiss_btn = ctk.CTkButton(
            btn_frame,
            text="✕",
            command=lambda p=port, t=alert_type: self._dismiss_alert(p, t),
            width=30,
            height=24,
            fg_color="transparent",
            hover_color=hover_color,
            text_color=text_color,
        )
        dismiss_btn.grid(row=0, column=1, padx=2)

        # Make alert clickable to navigate to port list filtered by process
        self._make_alert_clickable(
            [item_frame, icon_label, content_frame] + wrap_labels,
            process, hover_color, bg_color,
        )

    def _create_vulnerability_alert_item(self, index: int, port: Dict[str, Any]):
        """Create an alert item for a vulnerability.

        Args:
            index: Row index
            port: Port dictionary with _vulnerability_info attached
        """
        from ..components.dialogs import VulnerabilityDetailsDialog

        port_num = port.get("port", 0)
        process = port.get("process", "Unknown")
        pid = port.get("pid", 0)
        vuln_info = port.get("_vulnerability_info", {})

        most_severe = vuln_info.get("most_severe", {})
        cve_id = most_severe.get("cve_id", "Unknown CVE")
        severity = vuln_info.get("highest_severity", "unknown")
        cvss = most_severe.get("cvss_score", 0)
        description = most_severe.get("description", "")[:80] + "..." if len(most_severe.get("description", "")) > 80 else most_severe.get("description", "")
        remediation = most_severe.get("remediation", "")
        count = vuln_info.get("count", 1)

        # Colors for vulnerability alerts (deep red theme)
        severity_colors = {
            "critical": ("#B71C1C", "#FFEBEE", "#FFCDD2", "#D32F2F"),  # bg, text, detail, hover
            "high": ("#C62828", "#FFEBEE", "#FFCDD2", "#E53935"),
            "medium": ("#E65100", "#FFF3E0", "#FFE0B2", "#F57C00"),
            "low": ("#F9A825", "#FFFDE7", "#FFF9C4", "#FBC02D"),
        }
        bg_color, text_color, detail_color, hover_color = severity_colors.get(
            severity, ("#B71C1C", "#FFEBEE", "#FFCDD2", "#D32F2F")
        )

        # Alert item frame
        item_frame = ctk.CTkFrame(self.alerts_list_frame, fg_color=bg_color, corner_radius=8)
        item_frame.grid(row=index, column=0, sticky="ew", pady=3)
        item_frame.grid_columnconfigure(1, weight=1)

        # Warning icon
        icon_label = ctk.CTkLabel(
            item_frame,
            text="!!!",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=text_color,
            width=30,
        )
        icon_label.grid(row=0, column=0, padx=(10, 5), pady=10)

        # Alert content frame
        content_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        content_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        content_frame.grid_columnconfigure(0, weight=1)

        # Track labels that need dynamic wraplength
        wrap_labels = []

        # Title with CVE ID and severity
        title_text = f"[VULNERABILITY] {cve_id} - {severity.upper()} (CVSS: {cvss})"
        title_label = ctk.CTkLabel(
            content_frame,
            text=title_text,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=text_color,
            anchor="w",
            wraplength=1,
        )
        title_label.grid(row=0, column=0, sticky="ew")
        wrap_labels.append(title_label)

        # Port/Process info
        port_info_label = ctk.CTkLabel(
            content_frame,
            text=f"Port {port_num} - {process} (PID: {pid})",
            font=ctk.CTkFont(size=11),
            text_color=detail_color,
            anchor="w",
            wraplength=1,
        )
        port_info_label.grid(row=1, column=0, sticky="ew")
        wrap_labels.append(port_info_label)

        # Description
        if description:
            desc_label = ctk.CTkLabel(
                content_frame,
                text=description,
                font=ctk.CTkFont(size=10),
                text_color=detail_color,
                anchor="w",
                wraplength=1,
            )
            desc_label.grid(row=2, column=0, sticky="ew", pady=(2, 0))
            wrap_labels.append(desc_label)

        # Remediation hint
        vuln_row_idx = 3
        if remediation:
            rem_label = ctk.CTkLabel(
                content_frame,
                text=f"Fix: {remediation}",
                font=ctk.CTkFont(size=10),
                text_color=text_color,
                anchor="w",
                wraplength=1,
            )
            rem_label.grid(row=vuln_row_idx, column=0, sticky="ew", pady=(2, 0))
            wrap_labels.append(rem_label)
            vuln_row_idx += 1

        # Score improvement hint
        if self.security_score_service:
            improvement = self.security_score_service.estimate_improvement("suspicious")
            if improvement > 0:
                hint_label = ctk.CTkLabel(
                    content_frame,
                    text=f"Resolving this could improve your score by +{improvement} points",
                    font=ctk.CTkFont(size=9),
                    text_color="#4CAF50",
                    anchor="w",
                    wraplength=1,
                )
                hint_label.grid(row=vuln_row_idx, column=0, sticky="ew", pady=(3, 0))
                wrap_labels.append(hint_label)

        # Dynamically adjust wraplength when the content frame resizes
        def _update_wraplength(event, labels=wrap_labels):
            new_width = event.width - 10
            if new_width > 20:
                for lbl in labels:
                    try:
                        lbl.configure(wraplength=new_width)
                    except Exception:
                        pass

        content_frame.bind("<Configure>", _update_wraplength)

        # Buttons frame
        btn_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        btn_frame.grid(row=0, column=2, padx=5, pady=10)

        # Details button
        details_btn = ctk.CTkButton(
            btn_frame,
            text="Details",
            command=lambda p=port, vi=vuln_info: self._show_vulnerability_details(p, vi),
            width=60,
            height=24,
            font=ctk.CTkFont(size=10),
            fg_color="transparent",
            border_width=1,
            text_color=text_color,
            border_color=text_color,
            hover_color=hover_color,
        )
        details_btn.grid(row=0, column=0, padx=2)

        # Resolve button
        if self.on_resolve_click:
            resolve_btn = ctk.CTkButton(
                btn_frame,
                text="Show details",
                command=lambda pn=port_num, p=pid: self.on_resolve_click(pn, p),
                width=60,
                height=24,
                font=ctk.CTkFont(size=10),
                fg_color="transparent",
                border_width=1,
                text_color=text_color,
                border_color=text_color,
                hover_color=hover_color,
            )
            resolve_btn.grid(row=0, column=1, padx=2)

        # Dismiss button
        dismiss_btn = ctk.CTkButton(
            btn_frame,
            text="✕",
            command=lambda p=port, vi=vuln_info: self._dismiss_vulnerability_alert(p, vi),
            width=30,
            height=24,
            fg_color="transparent",
            hover_color=hover_color,
            text_color=text_color,
        )
        dismiss_btn.grid(row=0, column=2, padx=2)

        # Make alert clickable to navigate to port list filtered by process
        self._make_alert_clickable(
            [item_frame, icon_label, content_frame] + wrap_labels,
            process, hover_color, bg_color,
        )

    def _show_vulnerability_details(self, port: Dict[str, Any], vulnerability_info: Dict[str, Any]):
        """Show vulnerability details dialog.

        Args:
            port: Port dictionary
            vulnerability_info: Vulnerability summary dictionary
        """
        from ..components.dialogs import VulnerabilityDetailsDialog

        port_num = port.get("port", 0)
        process_name = port.get("process", "Unknown")

        VulnerabilityDetailsDialog(
            self.winfo_toplevel(),
            port_num=port_num,
            process_name=process_name,
            vulnerability_info=vulnerability_info,
        )

    def _dismiss_vulnerability_alert(self, port: Dict[str, Any], vuln_info: Dict[str, Any]):
        """Dismiss a vulnerability alert.

        Args:
            port: Port dictionary to dismiss
            vuln_info: Vulnerability info dictionary
        """
        cve_id = vuln_info.get("most_severe", {}).get("cve_id", "")
        alert_key = ("vulnerability", port.get("port"), cve_id)
        self.dismissed_alerts.add(alert_key)

        # Re-update alerts to reflect dismissal
        self._refresh_alerts()

    def _refresh_alerts(self):
        """Refresh the alerts section with current data."""
        suspicious_ports = [p for p in self.ports if self.classifier.is_suspicious(p)]
        conflict_ports = [p for p in self.ports if self.classifier.has_conflict(p) or self.classifier.has_socket_issue(p)]
        anomalies = self.anomaly_detector.get_anomalies() if self.anomaly_detector else []

        # Re-check vulnerabilities
        vulnerable_ports = []
        if self.vulnerability_db:
            for port in self.ports:
                vuln_info = self.vulnerability_db.get_vulnerability_summary(port)
                if vuln_info:
                    port["_vulnerability_info"] = vuln_info
                    vulnerable_ports.append(port)

        self._update_alerts(suspicious_ports, conflict_ports, anomalies, vulnerable_ports)

    def _create_anomaly_alert_item(self, index: int, anomaly: Dict[str, Any]):
        """Create an alert item for an anomaly.

        Args:
            index: Row index
            anomaly: Anomaly dictionary from AnomalyDetector
        """
        anomaly_type = anomaly.get("type", "unknown")
        message = anomaly.get("message", "Anomaly detected")
        suggestion = anomaly.get("suggestion", "")
        severity = anomaly.get("severity", "warning")

        # Colors for anomaly alerts (orange/amber theme)
        bg_color = "#E65100"  # Deep orange for anomalies
        text_color = "#FFF3E0"
        reason_color = "#FFCC80"
        hover_color = "#F57C00"
        icon = "!"

        # Alert item frame
        item_frame = ctk.CTkFrame(self.alerts_list_frame, fg_color=bg_color, corner_radius=8)
        item_frame.grid(row=index, column=0, sticky="ew", pady=3)
        item_frame.grid_columnconfigure(1, weight=1)

        # Warning icon
        icon_label = ctk.CTkLabel(
            item_frame,
            text=icon,
            font=ctk.CTkFont(size=20),
            width=30,
        )
        icon_label.grid(row=0, column=0, padx=(10, 5), pady=10)

        # Alert content frame
        content_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        content_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        content_frame.grid_columnconfigure(0, weight=1)

        # Track labels that need dynamic wraplength
        wrap_labels = []

        # Title based on anomaly type
        if anomaly_type == "new_process":
            process = anomaly.get("process", "Unknown")
            title_text = f"[ANOMALY] New process: {process}"
        elif anomaly_type == "port_spike":
            title_text = f"[ANOMALY] Unusual port activity detected"
        else:
            title_text = f"[ANOMALY] {anomaly_type}"

        title_label = ctk.CTkLabel(
            content_frame,
            text=title_text,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=text_color,
            anchor="w",
            wraplength=1,
        )
        title_label.grid(row=0, column=0, sticky="ew")
        wrap_labels.append(title_label)

        # Message
        anomaly_row_idx = 1
        if message:
            message_label = ctk.CTkLabel(
                content_frame,
                text=message,
                font=ctk.CTkFont(size=11),
                text_color=reason_color,
                anchor="w",
                wraplength=1,
            )
            message_label.grid(row=anomaly_row_idx, column=0, sticky="ew")
            wrap_labels.append(message_label)
            anomaly_row_idx += 1

        # Score improvement hint
        if self.security_score_service:
            improvement = self.security_score_service.estimate_improvement("anomaly")
            if improvement > 0:
                hint_label = ctk.CTkLabel(
                    content_frame,
                    text=f"Resolving this could improve your score by +{improvement} points",
                    font=ctk.CTkFont(size=9),
                    text_color="#4CAF50",
                    anchor="w",
                    wraplength=1,
                )
                hint_label.grid(row=anomaly_row_idx, column=0, sticky="ew", pady=(3, 0))
                wrap_labels.append(hint_label)

        # Dynamically adjust wraplength when the content frame resizes
        def _update_wraplength(event, labels=wrap_labels):
            new_width = event.width - 10
            if new_width > 20:
                for lbl in labels:
                    try:
                        lbl.configure(wraplength=new_width)
                    except Exception:
                        pass

        content_frame.bind("<Configure>", _update_wraplength)

        # Buttons frame
        anomaly_port = anomaly.get("port")
        anomaly_pid = anomaly.get("pid")
        btn_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        btn_frame.grid(row=0, column=2, padx=5, pady=10)

        # Resolve button (only if anomaly has port+pid data)
        if anomaly_port and anomaly_pid and self.on_resolve_click:
            resolve_btn = ctk.CTkButton(
                btn_frame,
                text="Show details",
                command=lambda pn=anomaly_port, p=anomaly_pid: self.on_resolve_click(pn, p),
                width=60,
                height=24,
                font=ctk.CTkFont(size=10),
                fg_color="transparent",
                border_width=1,
                text_color=text_color,
                border_color=text_color,
                hover_color=hover_color,
            )
            resolve_btn.grid(row=0, column=0, padx=2)

        # Dismiss button
        dismiss_btn = ctk.CTkButton(
            btn_frame,
            text="✕",
            command=lambda a=anomaly: self._dismiss_anomaly_alert(a),
            width=30,
            height=24,
            fg_color="transparent",
            hover_color=hover_color,
            text_color=text_color,
        )
        dismiss_btn.grid(row=0, column=1, padx=2)

        # Make alert clickable to navigate to port list filtered by process (if available)
        anomaly_process = anomaly.get("process", "")
        if anomaly_process:
            self._make_alert_clickable(
                [item_frame, icon_label, content_frame] + wrap_labels,
                anomaly_process, hover_color, bg_color,
            )

    def _dismiss_anomaly_alert(self, anomaly: Dict[str, Any]):
        """Dismiss an anomaly alert.

        Args:
            anomaly: Anomaly dictionary to dismiss
        """
        anomaly_type = anomaly.get("type", "unknown")
        if anomaly_type == "new_process":
            alert_key = ("anomaly", anomaly.get("process"), anomaly.get("pid"))
        elif anomaly_type == "port_spike":
            alert_key = ("anomaly", "spike", anomaly.get("current_count"))
        else:
            alert_key = ("anomaly", anomaly_type, str(anomaly))

        self.dismissed_alerts.add(alert_key)

        # Re-update alerts to reflect dismissal
        suspicious_ports = [p for p in self.ports if self.classifier.is_suspicious(p)]
        conflict_ports = [p for p in self.ports if self.classifier.has_conflict(p) or self.classifier.has_socket_issue(p)]
        anomalies = self.anomaly_detector.get_anomalies() if self.anomaly_detector else []
        self._update_alerts(suspicious_ports, conflict_ports, anomalies)

    def _dismiss_alert(self, port: Dict[str, Any], alert_type: str = "suspicious"):
        """Dismiss a single alert.

        Args:
            port: Port dictionary to dismiss
            alert_type: Type of alert - "suspicious" or "conflict"
        """
        alert_key = (alert_type, port.get("port"), port.get("pid"))
        self.dismissed_alerts.add(alert_key)

        # Re-update alerts to reflect dismissal
        suspicious_ports = [p for p in self.ports if self.classifier.is_suspicious(p)]
        conflict_ports = [p for p in self.ports if self.classifier.has_conflict(p) or self.classifier.has_socket_issue(p)]
        anomalies = self.anomaly_detector.get_anomalies() if self.anomaly_detector else []
        self._update_alerts(suspicious_ports, conflict_ports, anomalies)

    def _dismiss_all_alerts(self):
        """Dismiss all current alerts."""
        for port in self.ports:
            if self.classifier.is_suspicious(port):
                alert_key = ("suspicious", port.get("port"), port.get("pid"))
                self.dismissed_alerts.add(alert_key)
            if self.classifier.has_conflict(port) or self.classifier.has_socket_issue(port):
                alert_key = ("conflict", port.get("port"), port.get("pid"))
                self.dismissed_alerts.add(alert_key)

        # Dismiss anomaly alerts
        if self.anomaly_detector:
            for anomaly in self.anomaly_detector.get_anomalies():
                anomaly_type = anomaly.get("type", "unknown")
                if anomaly_type == "new_process":
                    alert_key = ("anomaly", anomaly.get("process"), anomaly.get("pid"))
                elif anomaly_type == "port_spike":
                    alert_key = ("anomaly", "spike", anomaly.get("current_count"))
                else:
                    alert_key = ("anomaly", anomaly_type, str(anomaly))
                self.dismissed_alerts.add(alert_key)

        # Hide alerts section
        self.alerts_frame.grid_forget()

    def _show_loading(self):
        """Show loading indicator."""
        self.loading_label.grid(row=3, column=0, columnspan=2, pady=10)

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
        self.error_frame.grid(row=4, column=0, columnspan=2, sticky="ew", padx=20, pady=10)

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
