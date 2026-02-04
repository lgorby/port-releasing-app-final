"""
Dashboard View - Displays port statistics and summary information.
"""

import customtkinter as ctk
from typing import TYPE_CHECKING, Optional, Callable, List, Dict, Any
from collections import Counter

if TYPE_CHECKING:
    from ..services.port_scanner import PortScanner
    from ..services.classifier import PortClassifier
    from ..services.anomaly_detector import AnomalyDetector
    from ..services.security_score import SecurityScore
    from ..services.vulnerability_db import VulnerabilityDatabase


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
        """
        super().__init__(parent, **kwargs)

        self.parent = parent
        self.port_scanner = port_scanner
        self.classifier = classifier
        self.anomaly_detector = anomaly_detector
        self.security_score_service = security_score
        self.vulnerability_db = vulnerability_db
        self.on_process_click = on_process_click
        self.error_dialog: Optional["ErrorDialog"] = None
        self.ports: List[Dict[str, Any]] = []  # Store ports for statistics
        self.dismissed_alerts: set = set()  # Track dismissed alerts by port+pid
        self.score_tooltip_visible: bool = False  # Track tooltip visibility

        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        """Set up the dashboard UI."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0)  # Title and security score row
        self.grid_rowconfigure(1, weight=0)  # Cards row
        self.grid_rowconfigure(2, weight=0)  # Alerts section
        self.grid_rowconfigure(3, weight=1)  # Statistics section expands

        # Header frame (title + security score)
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        self.header_frame.grid_columnconfigure(0, weight=1)
        self.header_frame.grid_columnconfigure(1, weight=0)

        # Title
        title = ctk.CTkLabel(
            self.header_frame,
            text="Port Manager Dashboard",
            font=ctk.CTkFont(size=24, weight="bold"),
            anchor="w",
        )
        title.grid(row=0, column=0, sticky="w")

        # Security Score Widget (prominent display)
        self._create_security_score_widget()

        # Statistics cards frame
        self.cards_frame = ctk.CTkFrame(self)
        self.cards_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        self.cards_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Create statistic cards
        self._create_stat_cards()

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

    def _create_security_score_widget(self):
        """Create the prominent security score display widget."""
        # Security score container frame
        self.score_frame = ctk.CTkFrame(
            self.header_frame,
            corner_radius=15,
            fg_color="#2E7D32",  # Default green (good score)
        )
        self.score_frame.grid(row=0, column=1, sticky="e", padx=(20, 0))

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

        # Security Score title
        self.score_title_label = ctk.CTkLabel(
            score_inner,
            text="Security Score",
            font=ctk.CTkFont(size=11),
            text_color="#E8F5E9",  # Light green for subtitle
        )
        self.score_title_label.pack()

        # Help icon for tooltip (shows score explanation on hover/click)
        self.score_help_btn = ctk.CTkButton(
            self.score_frame,
            text="?",
            width=24,
            height=24,
            corner_radius=12,
            fg_color="transparent",
            hover_color="#4CAF50",
            text_color="white",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._toggle_score_tooltip,
        )
        self.score_help_btn.place(relx=1.0, rely=0, x=-8, y=8, anchor="ne")

        # Bind hover events for tooltip
        self.score_frame.bind("<Enter>", self._show_score_tooltip)
        self.score_frame.bind("<Leave>", self._schedule_hide_tooltip)
        self.score_value_label.bind("<Enter>", self._show_score_tooltip)
        self.score_grade_label.bind("<Enter>", self._show_score_tooltip)

        # Tooltip frame (hidden by default)
        self.score_tooltip: Optional[ctk.CTkToplevel] = None

    def _toggle_score_tooltip(self):
        """Toggle the score breakdown tooltip visibility."""
        if self.score_tooltip_visible:
            self._hide_score_tooltip()
        else:
            self._show_score_tooltip(None)

    def _show_score_tooltip(self, event):
        """Show the score breakdown tooltip."""
        if self.score_tooltip_visible:
            return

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
        """Schedule tooltip to be hidden after a short delay."""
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

    def _create_alerts_section(self):
        """Create the suspicious ports alerts section."""
        # Container frame for alerts (hidden when no alerts)
        self.alerts_frame = ctk.CTkFrame(self, fg_color="#4A1A4E")  # Dark purple background
        # Not gridded initially - will be shown when there are alerts

        # Alerts header
        self.alerts_header_frame = ctk.CTkFrame(self.alerts_frame, fg_color="transparent")
        self.alerts_header_frame.pack(fill="x", padx=10, pady=(10, 5))

        self.alerts_title = ctk.CTkLabel(
            self.alerts_header_frame,
            text="⚠️ Security Alerts",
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
        # Container frame for the statistics section
        self.stats_frame = ctk.CTkFrame(self)
        self.stats_frame.grid(row=3, column=0, sticky="nsew", padx=20, pady=10)
        self.stats_frame.grid_columnconfigure(0, weight=1)
        self.stats_frame.grid_rowconfigure(1, weight=1)

        # Section title
        stats_title = ctk.CTkLabel(
            self.stats_frame,
            text="Port Usage by Process",
            font=ctk.CTkFont(size=18, weight="bold"),
        )
        stats_title.grid(row=0, column=0, pady=(15, 10), sticky="w", padx=15)

        # Scrollable frame for process list
        self.process_list_frame = ctk.CTkScrollableFrame(
            self.stats_frame,
            height=250,
        )
        self.process_list_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.process_list_frame.grid_columnconfigure(0, weight=1)

        # Placeholder for empty state
        self.stats_empty_label = ctk.CTkLabel(
            self.process_list_frame,
            text="No port data available",
            font=ctk.CTkFont(size=12),
        )
        self.stats_empty_label.grid(row=0, column=0, pady=20)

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

        # Create header row
        header_frame = ctk.CTkFrame(self.process_list_frame, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 5))
        header_frame.grid_columnconfigure(0, weight=3)  # Process name
        header_frame.grid_columnconfigure(1, weight=1)  # Ports
        header_frame.grid_columnconfigure(2, weight=1)  # Instances
        header_frame.grid_columnconfigure(3, weight=2)  # Bar

        for col, text in enumerate(["Process", "Ports", "Instances", "Usage"]):
            ctk.CTkLabel(
                header_frame,
                text=text,
                font=ctk.CTkFont(size=12, weight="bold"),
                anchor="w",
            ).grid(row=0, column=col, sticky="w", padx=5)

        # Create rows for each process (show top 10)
        max_display = 10
        max_count = sorted_processes[0][1] if sorted_processes else 1

        for i, (process_name, count) in enumerate(sorted_processes[:max_display]):
            self._create_process_row(
                i + 1,  # Start at row 1 (after header)
                process_name,
                count,
                len(process_pids.get(process_name, set())),
                max_count,
                total_ports,
            )

        # Show "and X more..." if there are more processes
        remaining = len(sorted_processes) - max_display
        if remaining > 0:
            more_label = ctk.CTkLabel(
                self.process_list_frame,
                text=f"... and {remaining} more processes",
                font=ctk.CTkFont(size=11),
            )
            more_label.grid(row=max_display + 1, column=0, pady=5, sticky="w", padx=10)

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
        row_frame = ctk.CTkFrame(self.process_list_frame, fg_color="transparent")
        row_frame.grid(row=row_index, column=0, sticky="ew", pady=2)
        row_frame.grid_columnconfigure(0, weight=3)  # Process name
        row_frame.grid_columnconfigure(1, weight=1)  # Ports
        row_frame.grid_columnconfigure(2, weight=1)  # Instances
        row_frame.grid_columnconfigure(3, weight=2)  # Bar

        # Determine if this is a top process (for highlighting)
        is_top = row_index <= 3
        text_color = "#2196F3" if is_top else None

        # Process name (clickable)
        name_label = ctk.CTkLabel(
            row_frame,
            text=process_name,
            font=ctk.CTkFont(size=12, weight="bold" if is_top else "normal"),
            text_color=text_color,
            cursor="hand2",
            anchor="w",
        )
        name_label.grid(row=0, column=0, sticky="w", padx=5)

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

        # Port count
        count_label = ctk.CTkLabel(
            row_frame,
            text=str(port_count),
            font=ctk.CTkFont(size=12),
            text_color=text_color,
            anchor="w",
        )
        count_label.grid(row=0, column=1, sticky="w", padx=5)

        # Instance count (number of PIDs)
        instance_label = ctk.CTkLabel(
            row_frame,
            text=str(instance_count),
            font=ctk.CTkFont(size=12),
            anchor="w",
        )
        instance_label.grid(row=0, column=2, sticky="w", padx=5)

        # Visual bar showing relative usage
        bar_container = ctk.CTkFrame(row_frame, fg_color="transparent", height=16)
        bar_container.grid(row=0, column=3, sticky="ew", padx=5)
        bar_container.grid_propagate(False)

        # Calculate bar width (percentage of max)
        percentage = (port_count / max_count) * 100 if max_count > 0 else 0
        bar_color = "#2196F3" if is_top else "#64B5F6"

        bar = ctk.CTkProgressBar(bar_container, height=12)
        bar.pack(fill="x", pady=2)
        bar.set(percentage / 100)
        bar.configure(progress_color=bar_color)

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

        # Hide alerts section if no alerts
        if total_alerts == 0:
            self.alerts_frame.grid_forget()
            return

        # Show alerts section
        self.alerts_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=10)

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

        self.alerts_title.configure(
            text=f"⚠️ Security Alerts ({', '.join(alert_parts)})"
        )

        # Create alert items - vulnerabilities first (most critical), then anomalies, suspicious, conflicts
        row_index = 0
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

        # Different colors for different alert types
        if alert_type == "conflict":
            bg_color = "#880E4F"  # Dark pink for conflicts
            text_color = "#FCE4EC"
            reason_color = "#F48FB1"
            hover_color = "#AD1457"
            conflict_info = self.classifier.get_conflict_info(port)
            reason = conflict_info.get("message", "Port conflict detected") if conflict_info else "Port conflict"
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
        content_frame.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        content_frame.grid_columnconfigure(0, weight=1)

        # Port and process info
        title_text = f"Port {port_num} - {process} (PID: {pid})"
        if alert_type == "conflict":
            title_text = f"[CONFLICT] {title_text}"

        title_label = ctk.CTkLabel(
            content_frame,
            text=title_text,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=text_color,
            anchor="w",
        )
        title_label.grid(row=0, column=0, sticky="w")

        # Reason
        if reason:
            reason_label = ctk.CTkLabel(
                content_frame,
                text=reason,
                font=ctk.CTkFont(size=11),
                text_color=reason_color,
                anchor="w",
                wraplength=600,
            )
            reason_label.grid(row=1, column=0, sticky="w")

        # Dismiss button
        dismiss_btn = ctk.CTkButton(
            item_frame,
            text="✕",
            command=lambda p=port, t=alert_type: self._dismiss_alert(p, t),
            width=30,
            height=30,
            fg_color="transparent",
            hover_color=hover_color,
            text_color=text_color,
        )
        dismiss_btn.grid(row=0, column=2, padx=10, pady=10)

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
        content_frame.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        content_frame.grid_columnconfigure(0, weight=1)

        # Title with CVE ID and severity
        title_text = f"[VULNERABILITY] {cve_id} - {severity.upper()} (CVSS: {cvss})"
        title_label = ctk.CTkLabel(
            content_frame,
            text=title_text,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=text_color,
            anchor="w",
        )
        title_label.grid(row=0, column=0, sticky="w")

        # Port/Process info
        port_info_label = ctk.CTkLabel(
            content_frame,
            text=f"Port {port_num} - {process} (PID: {pid})",
            font=ctk.CTkFont(size=11),
            text_color=detail_color,
            anchor="w",
        )
        port_info_label.grid(row=1, column=0, sticky="w")

        # Description
        if description:
            desc_label = ctk.CTkLabel(
                content_frame,
                text=description,
                font=ctk.CTkFont(size=10),
                text_color=detail_color,
                anchor="w",
                wraplength=500,
            )
            desc_label.grid(row=2, column=0, sticky="w", pady=(2, 0))

        # Remediation hint
        if remediation:
            rem_label = ctk.CTkLabel(
                content_frame,
                text=f"Fix: {remediation[:60]}..." if len(remediation) > 60 else f"Fix: {remediation}",
                font=ctk.CTkFont(size=10),
                text_color=text_color,
                anchor="w",
            )
            rem_label.grid(row=3, column=0, sticky="w", pady=(2, 0))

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
        dismiss_btn.grid(row=0, column=1, padx=2)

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
        content_frame.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        content_frame.grid_columnconfigure(0, weight=1)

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
        )
        title_label.grid(row=0, column=0, sticky="w")

        # Message
        if message:
            message_label = ctk.CTkLabel(
                content_frame,
                text=message,
                font=ctk.CTkFont(size=11),
                text_color=reason_color,
                anchor="w",
                wraplength=600,
            )
            message_label.grid(row=1, column=0, sticky="w")

        # Dismiss button
        dismiss_btn = ctk.CTkButton(
            item_frame,
            text="✕",
            command=lambda a=anomaly: self._dismiss_anomaly_alert(a),
            width=30,
            height=30,
            fg_color="transparent",
            hover_color=hover_color,
            text_color=text_color,
        )
        dismiss_btn.grid(row=0, column=2, padx=10, pady=10)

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
        self.loading_label.grid(row=4, column=0, pady=10)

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
        self.error_frame.grid(row=5, column=0, sticky="ew", padx=20, pady=10)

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
