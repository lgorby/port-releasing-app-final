"""
Port List View - Displays detailed list of all active ports.
"""

import time

import customtkinter as ctk
from typing import TYPE_CHECKING, Callable, Optional, List, Dict, Any

from ..components.themed_menu import make_menu
from ..services.port_rows import build_row
from ..services.port_scanner import interfaces_from_ports
from ..services.owner_resolver import (
    OWNER_FILTERS,
    OWNER_SERVICE,
    matches_owner_filter,
    owner_column_text,
    owner_detail_lines,
    owner_tooltip_text,
)
from ..services.filter_rules import SECONDARY_FILTER_DEFAULTS, count_set_secondary_filters
from ..services.dynamic_ports import get_dynamic_ranges, is_dynamic_port
from .port_tree import PortTree
from ..services.port_insight import insight_lines
from ..services.release_groups import group_targets_by_pid, indices_of_ports
from ..services.release_wording import (
    RISK_SENTENCES,
    batch_confirm_lines,
    release_button_text,
    release_confirm_lines,
    release_many_button_text,
)

# The flat view is a native table (port_tree.py). The grouped view still uses the old grid until step 1d.
# Step 1c switched this on; step 1d removes this flag.
USE_TREEVIEW = True

if TYPE_CHECKING:
    from ..services.port_scanner import PortScanner
    from ..services.classifier import PortClassifier
    from ..services.vulnerability_db import VulnerabilityDatabase
    from ..services.custom_categories import CustomCategoriesService
    from ..services.favorites import FavoritesService


class PortListView(ctk.CTkFrame):
    """Port list view showing all active ports with search and filter."""

    # Column configuration for consistent alignment (with star column for favorites)
    COLUMN_CONFIG = {
        "headers": ["", "Port", "Type", "Process", "Owner", "PID", "Age", "Connections", "Safe to release?"],
        "weights": [0, 1, 1, 3, 3, 1, 1, 1, 1],  # Process and Owner columns get more weight for long names
        # Sum is 575 px: at 1280 px the table has about 650 px beside the side panel, and the cells add about 80 px of
        # padding, so a larger sum cuts off "Safe to release?".
        "minwidths": [30, 50, 45, 90, 80, 45, 45, 75, 115],  # First column for star icon
    }

    # One-line hover help for the column headers (keys are the header names above)
    HEADER_HELP = {
        "Port": "The number the program uses to talk over the network.",
        "Type": "TCP or UDP: the kind of connection. You can usually ignore this.",
        "Process": "The program using this port.",
        "Owner": "What really holds the port: an app, a Windows service, or device software.",
        "PID": "Windows' number for this running program. Task Manager shows it too.",
        "Age": "How long the program has been running.",
        "Connections": "How many open connections this program has on the port.",
        "Safe to release?": "Safe, Caution or Critical. The reason is in the side panel.",
    }

    # Rough width of one character in pixels, used to shorten long text so it fits its column
    PIXELS_PER_CHAR = 7

    # Column config for grouped view (without Process column as it's in the group header)
    GROUPED_COLUMN_CONFIG = {
        "headers": ["", "", "Port", "Type", "PID", "Age", "Connections", "Safe to release?"],
        "weights": [0, 0, 1, 1, 1, 1, 1, 1],  # First two columns for star and expand indicator
        "minwidths": [30, 30, 70, 80, 70, 70, 100, 130],
    }

    def __init__(
        self,
        parent,
        port_scanner: "PortScanner",
        classifier: "PortClassifier",
        vulnerability_db: "VulnerabilityDatabase" = None,
        custom_categories: "CustomCategoriesService" = None,
        favorites_service: "FavoritesService" = None,
        on_command: Optional[Callable[[str], None]] = None,
        on_port_released: Optional[Callable[[], None]] = None,
        **kwargs
    ):
        """Initialize the port list view."""
        super().__init__(parent, **kwargs)

        self.port_scanner = port_scanner
        self.classifier = classifier
        self.vulnerability_db = vulnerability_db
        self.custom_categories = custom_categories
        self.favorites_service = favorites_service
        self.on_command = on_command
        self.on_port_released = on_port_released

        self.ports: List[Dict[str, Any]] = []
        self.filtered_ports: List[Dict[str, Any]] = []
        self.selected_row_frame: Optional[ctk.CTkFrame] = None
        self.row_frames: Dict[int, ctk.CTkFrame] = {}  # Map port index to frame
        self.port_tree: Optional[PortTree] = None  # The Treeview table (USE_TREEVIEW); made in _setup_ui

        # Multi-selection support
        self.selected_indices: set = set()  # Set of selected row indices
        # Must come after selected_indices: the panel update reads it
        self.selected_port = None  # Property: refreshes the side panel
        self.last_selected_index: Optional[int] = None  # For shift-click range selection
        self.selected_ports_list: List[Dict[str, Any]] = []  # List of selected port dicts

        # Sorting state
        self.sort_column: Optional[str] = None  # Current sort column
        self.sort_ascending: bool = True  # Sort direction
        self.header_labels: Dict[str, ctk.CTkLabel] = {}  # Map column name to label

        # Grouped view state
        self.is_grouped_view: bool = False  # Toggle between flat and grouped view
        self.process_groups: Dict[str, Dict[str, Any]] = {}  # Process name -> group data
        self.expanded_groups: set = set()  # Set of expanded process names
        self.group_frames: Dict[str, ctk.CTkFrame] = {}  # Process name -> group header frame

        # Resizable search bar state
        self.search_bar_width: int = 200  # Current width of search bar
        self.min_search_bar_width: int = 120  # Minimum width
        self.max_search_bar_width: int = 600  # Maximum width
        self.is_resizing: bool = False  # Whether user is dragging the resize handle
        self.resize_start_x: int = 0  # X coordinate when drag starts

        # Resizable column state (matching dashboard pattern)
        self.column_widths: Dict[int, int] = {}  # Col index -> width, will be initialized from minwidths
        self.min_column_width: int = 40  # Minimum width for any column
        self.resize_active: bool = False  # Whether user is dragging a column resize handle
        self.resize_column: Optional[int] = None  # Index of column being resized
        self.resize_start_x: int = 0  # X coordinate when column resize drag starts

        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        """Set up the port list UI."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Search and filter frame (three rows: search, always-visible filters, hidden secondary filters)
        self.filter_frame = ctk.CTkFrame(self)
        self.filter_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=10)

        # ========== COLUMN CONFIG (Structured form-like grid) ==========
        # Row 0: [Search (spans all columns)]
        # Row 1: [Owner | Risk | View | Manage | Filters button | Expand | empty | Spacer | Count]
        # Row 2 (hidden until Filters is clicked): [Protocol | Interface | Time | Category | Favorites | Reset]

        # Row 0 - Search bar spans all columns
        self.filter_frame.grid_columnconfigure(0, weight=1)   # Search (expands)
        # Row 1 & 2 - Separated label and dropdown columns
        self.filter_frame.grid_columnconfigure(1, weight=0)   # Owner
        self.filter_frame.grid_columnconfigure(2, weight=0)   # Risk
        self.filter_frame.grid_columnconfigure(3, weight=0)   # View label
        self.filter_frame.grid_columnconfigure(4, weight=0)   # View dropdown
        self.filter_frame.grid_columnconfigure(5, weight=0)   # Manage
        self.filter_frame.grid_columnconfigure(6, weight=0)   # Filters button
        self.filter_frame.grid_columnconfigure(7, weight=0)   # Expand All
        self.filter_frame.grid_columnconfigure(8, weight=0)   # (empty)
        self.filter_frame.grid_columnconfigure(9, weight=1)   # Spacer (expands)
        self.filter_frame.grid_columnconfigure(10, weight=0)  # Count / Reset

        # ========== ROW 0: PROMINENT SEARCH BAR ==========

        # Search entry container frame for resizing
        self.search_container = ctk.CTkFrame(self.filter_frame, fg_color="transparent")
        self.search_container.grid(row=0, column=0, columnspan=11, padx=5, pady=5, sticky="ew")
        self.search_container.grid_columnconfigure(0, weight=1)  # Search entry expands
        self.search_container.grid_columnconfigure(1, weight=0)  # Handle doesn't expand

        # Search entry
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", self._on_search_change)
        self.search_entry = ctk.CTkEntry(
            self.search_container,
            placeholder_text="Search",
            textvariable=self.search_var,
            width=self.search_bar_width,
            height=32,
        )
        self.search_entry.grid(row=0, column=0, padx=(0, 2), pady=0, sticky="ew")

        # Resize handle for search bar
        self.search_resize_handle = ctk.CTkLabel(
            self.search_container,
            text="⋮⋮",
            width=12,
            text_color="#888888",
        )
        self.search_resize_handle.grid(row=0, column=1, padx=0, pady=0, sticky="w")

        # Bind mouse events for resizing
        self.search_resize_handle.bind("<Button-1>", self._on_resize_start)
        self.search_resize_handle.bind("<B1-Motion>", self._on_resize_motion)
        self.search_resize_handle.bind("<ButtonRelease-1>", self._on_resize_end)
        self.search_resize_handle.bind("<Enter>", self._on_search_resize_enter)
        self.search_resize_handle.bind("<Leave>", self._on_search_resize_leave)

        # ========== ROW 1: ALWAYS VISIBLE (Owner, Risk, View, Manage, Filters button, Count) ==========

        # Owner filter (Row 1, Column 1): apps, Windows services, device software, external drives
        owner_filter_frame = ctk.CTkFrame(self.filter_frame, fg_color="transparent")
        owner_filter_frame.grid(row=1, column=1, padx=(5, 5), pady=5, sticky="w")
        ctk.CTkLabel(
            owner_filter_frame,
            text="Owner:",
            font=ctk.CTkFont(size=10),
        ).grid(row=0, column=0, padx=(0, 2), sticky="e")
        self.owner_filter_var = ctk.StringVar(value=OWNER_FILTERS[0])
        self.owner_filter_menu = ctk.CTkOptionMenu(
            owner_filter_frame,
            values=OWNER_FILTERS,
            variable=self.owner_filter_var,
            command=self._on_filter_change,
            width=170,
        )
        self.owner_filter_menu.grid(row=0, column=1, sticky="w")

        # Risk filter (Row 1, Column 2)
        risk_filter_frame = ctk.CTkFrame(self.filter_frame, fg_color="transparent")
        risk_filter_frame.grid(row=1, column=2, padx=(0, 5), pady=5, sticky="w")
        ctk.CTkLabel(
            risk_filter_frame,
            text="Risk:",
            font=ctk.CTkFont(size=10),
        ).grid(row=0, column=0, padx=(0, 2), sticky="e")
        self.risk_level_var = ctk.StringVar(value="All Risks")
        self.risk_level_menu = ctk.CTkOptionMenu(
            risk_filter_frame,
            values=["All Risks", "Safe", "Caution", "Critical", "Conflicts"],
            variable=self.risk_level_var,
            command=self._on_filter_change,
            width=100,
        )
        self.risk_level_menu.grid(row=0, column=1, sticky="w")

        # View label (Row 1, Column 3) and dropdown (Row 1, Column 4)
        view_mode_label = ctk.CTkLabel(
            self.filter_frame,
            text="View:",
            font=ctk.CTkFont(size=10),
        )
        view_mode_label.grid(row=1, column=3, padx=(5, 2), pady=5, sticky="e")

        self.view_mode_var = ctk.StringVar(value="Flat")
        self.view_mode_menu = ctk.CTkOptionMenu(
            self.filter_frame,
            values=["Flat", "Grouped"],
            variable=self.view_mode_var,
            command=self._on_view_mode_change,
            width=85,
        )
        self.view_mode_menu.grid(row=1, column=4, padx=(0, 5), pady=5, sticky="w")

        # Manage categories button - Row 1, Column 5
        self.manage_categories_btn = ctk.CTkButton(
            self.filter_frame,
            text="⚙",
            command=self._on_manage_categories,
            width=35,
            height=28,
        )
        self.manage_categories_btn.grid(row=1, column=5, padx=5, pady=5)

        # Filters button - Row 1, Column 6: opens or closes the secondary filter row
        self.more_filters_open = False
        self.more_filters_btn = ctk.CTkButton(
            self.filter_frame,
            text="Filters",
            command=self._toggle_more_filters,
            width=130,
            height=28,
        )
        self.more_filters_btn.grid(row=1, column=6, padx=5, pady=5)

        # Expand/Collapse All button - Row 1, Column 7 (grouped mode only)
        self.expand_collapse_btn = ctk.CTkButton(
            self.filter_frame,
            text="Expand All",
            command=self._toggle_expand_all,
            width=90,
        )
        self.expand_collapse_btn.grid(row=1, column=7, padx=5, pady=5, sticky="w")
        self.expand_collapse_btn.grid_remove()  # Initially hidden, shown only in grouped mode

        # Spacer - Row 1, Column 9 (expands to fill space)
        spacer_row1 = ctk.CTkFrame(self.filter_frame, fg_color="transparent", height=1)
        spacer_row1.grid(row=1, column=9, sticky="nsew")

        # Result count - Row 1, Column 10
        self.count_label = ctk.CTkLabel(
            self.filter_frame,
            text="0 ports found",
            font=ctk.CTkFont(size=12),
        )
        self.count_label.grid(row=1, column=10, padx=10, pady=5, sticky="e")

        # ========== ROW 2: SECONDARY FILTERS (hidden until "Filters" is clicked) ==========

        self.more_filters_frame = ctk.CTkFrame(self.filter_frame, fg_color="transparent")
        self.more_filters_frame.grid(row=2, column=0, columnspan=11, padx=5, pady=(0, 5), sticky="ew")
        self.more_filters_frame.grid_remove()  # Hidden until the Filters button is clicked

        # Protocol (Column 0 label, Column 1 dropdown)
        ctk.CTkLabel(
            self.more_filters_frame,
            text="Protocol:",
            font=ctk.CTkFont(size=10),
        ).grid(row=0, column=0, padx=(5, 2), pady=5, sticky="e")
        self.protocol_var = ctk.StringVar(value=SECONDARY_FILTER_DEFAULTS["protocol"])
        self.protocol_menu = ctk.CTkOptionMenu(
            self.more_filters_frame,
            values=["All", "TCP", "UDP"],
            variable=self.protocol_var,
            command=self._on_filter_change,
            width=80,
        )
        self.protocol_menu.grid(row=0, column=1, padx=(0, 5), pady=5, sticky="w")

        # Interface (Column 2 label, Column 3 dropdown)
        ctk.CTkLabel(
            self.more_filters_frame,
            text="Interface:",
            font=ctk.CTkFont(size=10),
        ).grid(row=0, column=2, padx=(5, 2), pady=5, sticky="e")
        self.interface_var = ctk.StringVar(value=SECONDARY_FILTER_DEFAULTS["interface"])
        self.interface_menu = ctk.CTkOptionMenu(
            self.more_filters_frame,
            values=["All", "Localhost", "External"],
            variable=self.interface_var,
            command=self._on_filter_change,
            width=120,
        )
        self.interface_menu.grid(row=0, column=3, padx=(0, 5), pady=5, sticky="w")

        # Time (Column 4 label, Column 5 dropdown)
        ctk.CTkLabel(
            self.more_filters_frame,
            text="Time:",
            font=ctk.CTkFont(size=10),
        ).grid(row=0, column=4, padx=(5, 2), pady=5, sticky="e")
        self.time_filter_var = ctk.StringVar(value=SECONDARY_FILTER_DEFAULTS["time"])
        self.time_filter_menu = ctk.CTkOptionMenu(
            self.more_filters_frame,
            values=["All time", "Last 5 minutes", "Last 15 minutes", "Last hour", "Last 24 hours"],
            variable=self.time_filter_var,
            command=self._on_filter_change,
            width=120,
        )
        self.time_filter_menu.grid(row=0, column=5, padx=(0, 5), pady=5, sticky="w")

        # Category (Column 6 label, Column 7 dropdown)
        ctk.CTkLabel(
            self.more_filters_frame,
            text="Category:",
            font=ctk.CTkFont(size=10),
        ).grid(row=0, column=6, padx=(5, 2), pady=5, sticky="e")
        self.category_var = ctk.StringVar(value=SECONDARY_FILTER_DEFAULTS["category"])
        self.category_menu = ctk.CTkOptionMenu(
            self.more_filters_frame,
            values=self._get_category_options(),
            variable=self.category_var,
            command=self._on_filter_change,
            width=130,
        )
        self.category_menu.grid(row=0, column=7, padx=(0, 5), pady=5, sticky="w")

        # Favorites (Column 8 label, Column 9 dropdown)
        ctk.CTkLabel(
            self.more_filters_frame,
            text="Favorites:",
            font=ctk.CTkFont(size=10),
        ).grid(row=0, column=8, padx=(5, 2), pady=5, sticky="e")
        self.favorites_filter_var = ctk.StringVar(value=SECONDARY_FILTER_DEFAULTS["favorites"])
        self.favorites_filter_menu = ctk.CTkOptionMenu(
            self.more_filters_frame,
            values=["All Ports", "Favorites Only", "Non-Favorites"],
            variable=self.favorites_filter_var,
            command=self._on_filter_change,
            width=120,
        )
        self.favorites_filter_menu.grid(row=0, column=9, padx=(0, 5), pady=5, sticky="w")

        # Reset button (Column 10): sets only the hidden filters back to their defaults
        self.reset_more_filters_btn = ctk.CTkButton(
            self.more_filters_frame,
            text="Reset",
            command=self._reset_more_filters,
            width=70,
        )
        self.reset_more_filters_btn.grid(row=0, column=10, padx=5, pady=5, sticky="e")

        # Table headers
        self.headers_frame = ctk.CTkFrame(self)
        self.headers_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=10)
        self._create_headers()

        # Scrollable port list
        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=5)
        self.list_frame.grid_columnconfigure(0, weight=1)

        # Treeview table (step 1c): same place as the list; shown only for the flat view when USE_TREEVIEW is on
        if USE_TREEVIEW:
            self.port_tree = PortTree(self, mode=ctk.get_appearance_mode().lower())
            self.port_tree.grid(row=2, column=0, sticky="nsew", padx=10, pady=5)
            self.port_tree.grid_remove()
            # Re-colour the table when the user toggles light and dark (CustomTkinter calls this back)
            ctk.AppearanceModeTracker.add(self._on_appearance_change, self)
            self.port_tree.tree.bind("<<TreeviewSelect>>", self._on_tree_select)
            self.port_tree.tree.bind("<Button-1>", self._on_tree_click)
            self.port_tree.tree.bind("<Button-3>", self._on_tree_right_click)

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

        # Result line under the list: says what the last release did (replaces the success popup).
        # Created before the side panel, because the panel's first update clears it.
        self.result_label = ctk.CTkLabel(self, text="", anchor="w", justify="left", wraplength=700)
        self.result_label.grid(row=3, column=0, sticky="ew", padx=12, pady=(0, 8))

        # Side panel: who holds the selected port, and the actions
        self._build_detail_panel()

        # Bind Ctrl+A to select all rows - bind to the list_frame and main widget
        # Use winfo_toplevel to get the root window's tk widget for binding
        self.winfo_toplevel().bind("<Control-a>", self._on_select_all)
        self.winfo_toplevel().bind("<Control-A>", self._on_select_all)

        # Bind Ctrl+Shift+P to select all ports for the current process
        self.winfo_toplevel().bind("<Control-Shift-p>", self._on_select_process)
        self.winfo_toplevel().bind("<Control-Shift-P>", self._on_select_process)

    @property
    def selected_port(self) -> Optional[Dict[str, Any]]:
        """The port the side panel and the action buttons work on."""
        return self._selected_port

    @selected_port.setter
    def selected_port(self, port: Optional[Dict[str, Any]]):
        self._selected_port = port
        self._update_detail_panel()

    def _build_detail_panel(self):
        """Side panel beside the list: who holds the selected port, then the actions."""
        self.grid_columnconfigure(1, weight=0, minsize=300)
        self.detail_frame = ctk.CTkFrame(self, width=300)
        self.detail_frame.grid(row=2, column=1, sticky="nsew", padx=(0, 10), pady=5)
        self.detail_frame.grid_propagate(False)

        self.detail_title = ctk.CTkLabel(
            self.detail_frame,
            text="",
            font=ctk.CTkFont(size=15, weight="bold"),
            anchor="w",
            justify="left",
            wraplength=270,
        )
        self.detail_title.pack(fill="x", padx=14, pady=(14, 0))

        self.detail_body = ctk.CTkLabel(
            self.detail_frame,
            text="",
            anchor="nw",
            justify="left",
            wraplength=270,
        )
        self.detail_body.pack(fill="x", padx=14, pady=10)

        # Inline confirm card: shown only after "Release Port" is clicked (not packed until then)
        self.confirm_frame = ctk.CTkFrame(self.detail_frame, fg_color=("gray85", "gray20"))
        self.confirm_text = ctk.CTkLabel(
            self.confirm_frame,
            text="",
            anchor="w",
            justify="left",
            wraplength=250,
        )
        self.confirm_text.pack(fill="x", padx=10, pady=(10, 6))
        confirm_row = ctk.CTkFrame(self.confirm_frame, fg_color="transparent")
        confirm_row.pack(fill="x", padx=10, pady=(0, 10))
        ctk.CTkButton(confirm_row, text="Cancel", width=100, command=self._hide_release_confirm).pack(side="left")
        self.confirm_release_btn = ctk.CTkButton(
            confirm_row, text="Release", width=120, command=self._confirm_release,
        )
        self.confirm_release_btn.pack(side="right")

        self.release_btn = ctk.CTkButton(
            self.detail_frame,
            text="Release Port",
            command=self._on_release_click,
            state="disabled",
        )
        self.release_btn.pack(fill="x", padx=14, pady=(0, 6))

        # "More" opens a small menu. Force Kill is only offered for Critical ports; it is never a visible red button.
        # The menu items are set in _show_more_menu, because they depend on the selected port.
        self.more_btn = ctk.CTkButton(
            self.detail_frame,
            text="More...",
            command=self._show_more_menu,
            state="disabled",
            fg_color="transparent",
            border_width=1,
        )
        self.more_btn.pack(fill="x", padx=14, pady=(0, 14))
        self._update_detail_panel()

    def _show_more_menu(self):
        """Open the More menu under its button."""
        if not self.selected_port:
            return
        # Built on each open so it follows the current light or dark mode
        more_menu = make_menu(self)
        # Force Kill is only offered for Critical ports; other ports get a note instead
        if self._risk_level(self.selected_port) == "critical":
            more_menu.add_command(label="Force kill this port...", command=self._on_force_kill_click)
        else:
            more_menu.add_command(label="No extra actions for this port", state="disabled")
        x = self.more_btn.winfo_rootx()
        y = self.more_btn.winfo_rooty() + self.more_btn.winfo_height()
        try:
            more_menu.tk_popup(x, y)
        finally:
            more_menu.grab_release()

    def _insight_lines_for(self, port: Dict[str, Any], level: Optional[str]) -> List[str]:
        """The plain notes for one port (table entry, program note, group note). Logic lives in port_insight."""
        protocol = port.get("protocol") or ""
        number = port.get("port")
        dynamic = isinstance(number, int) and is_dynamic_port(number, protocol, get_dynamic_ranges())
        owner = port.get("owner")
        return insight_lines(number, protocol, port.get("process") or "", level, dynamic,
                             owner_kind=owner.kind if owner else None)

    def _update_detail_panel(self):
        """Fill the side panel from the selected port. Runs on every selection change."""
        if getattr(self, "detail_title", None) is None:
            return  # Panel not built yet
        # A new selection (or a refresh) invalidates an open release card: it must not act on another port
        self._hide_release_confirm()
        self.result_label.configure(text="")  # The last result belongs to the last action, not the new selection
        port = self._selected_port
        count = len(self.selected_ports_list)
        self.release_btn.configure(text=f"Release {count} ports" if count > 1 else "Release Port")
        if not port:
            self.detail_title.configure(text="No port selected")
            self.detail_body.configure(
                text="Click a row to see who holds the port and whether it is safe to release."
            )
            return

        owner = port.get("owner")
        level = self._risk_level(port)

        lines = [f"Port {port.get('port', '?')} ({port.get('protocol', '')}), PID {port.get('pid', '?')}"]
        lines += owner_detail_lines(owner) if owner else ["Owner: unknown"]
        lines.append(f"Risk: {RISK_SENTENCES.get(level, 'Risk not known')}")
        if owner and owner.safety:
            lines += ["", owner.safety]
        lines += [""] + self._insight_lines_for(port, level)
        others = len(self.selected_indices) - 1
        if others > 0:
            lines += ["", f"{others} more port(s) selected"]

        self.detail_title.configure(text=port.get("process") or "Unknown program")
        self.detail_body.configure(text="\n".join(lines))

    def _create_headers(self):
        """Create table column headers with click sorting and resizable columns using DRY pattern."""
        # Clear existing headers
        for widget in self.headers_frame.winfo_children():
            widget.destroy()
        self.header_labels = {}

        # Use appropriate config based on view mode
        if self.is_grouped_view:
            # In grouped view, show a simpler header (groups have their own headers)
            config = self.GROUPED_COLUMN_CONFIG
            headers = config["headers"]
            weights = config["weights"]
            minwidths = config["minwidths"]
        else:
            config = self.COLUMN_CONFIG
            headers = config["headers"]
            weights = config["weights"]
            minwidths = config["minwidths"]

        # Initialize column widths if not already done
        if not self.column_widths:
            self.column_widths = {i: width for i, width in enumerate(minwidths)}

        # Map header names to port dict keys
        self.header_to_key = {
            "Port": "port",
            "Type": "protocol",
            "Process": "process",
            "Owner": "_owner",  # Special key for sorting by owner text
            "PID": "pid",
            "Age": "process_create_time",  # Sort by process start time
            "Connections": "connection_count",  # Sort by connection count
            "Safe to release?": "_risk",  # Special key for sorting by risk level
        }

        for i, (header, weight, minwidth) in enumerate(zip(headers, weights, minwidths)):
            # Get the dynamic width for this column
            col_width = self.column_widths.get(i, minwidth)

            self.headers_frame.grid_columnconfigure(i, weight=0, minsize=col_width)

            # Skip empty headers (used for indent column in grouped view)
            if not header:
                label = ctk.CTkLabel(
                    self.headers_frame,
                    text="",
                    width=col_width,
                )
                label.grid(row=0, column=i, padx=5, pady=5, sticky="ew")
            else:
                # Normal header with text
                label = ctk.CTkLabel(
                    self.headers_frame,
                    text=header,
                    font=ctk.CTkFont(weight="bold"),
                    cursor="hand2",
                    width=col_width,
                    anchor="w",
                )
                label.grid(row=0, column=i, padx=5, pady=5, sticky="ew")

                # Store reference to label for updating sort indicator
                self.header_labels[header] = label
                if header in self.HEADER_HELP:
                    from ..components.dialogs import Tooltip
                    Tooltip(label, self.HEADER_HELP[header])

                # Bind click event for sorting
                label.bind("<Button-1>", lambda e, col=header: self._on_header_click(col))

            # Add resize handle on right edge (except after last column) - using DRY pattern from dashboard
            if i < len(headers) - 1:
                resize_handle = ctk.CTkFrame(
                    self.headers_frame,
                    width=3,
                    height=20,
                    fg_color="#666666",
                    corner_radius=0,
                )
                resize_handle.grid(row=0, column=i, sticky="e", padx=0, pady=0)
                resize_handle.grid_propagate(False)

                # Bind mouse events for column resizing (same pattern as dashboard)
                resize_handle.bind("<Enter>", lambda e, c=i: self._on_resize_enter(e, c))
                resize_handle.bind("<Leave>", lambda e, c=i: self._on_resize_leave(e, c))
                resize_handle.bind("<Button-1>", lambda e, c=i: self._on_divider_press(e, c))
                resize_handle.bind("<B1-Motion>", lambda e, c=i: self._on_divider_drag(e, c))
                resize_handle.bind("<ButtonRelease-1>", lambda e, c=i: self._on_divider_release(e, c))

        # Restore sort indicators if any
        self._update_header_indicators()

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
        base_headers = self.COLUMN_CONFIG["headers"]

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

    def _on_resize_enter(self, event, column):
        """Change cursor when hovering over resize handle - DRY pattern from dashboard."""
        event.widget.configure(cursor="sb_h_double_arrow")

    def _on_resize_leave(self, event, column):
        """Reset cursor when leaving resize handle - DRY pattern from dashboard."""
        event.widget.configure(cursor="")

    def _on_divider_press(self, event, column):
        """Start column resize operation - DRY pattern from dashboard."""
        self.resize_active = True
        self.resize_column = column
        self.resize_start_x = event.x_root

    def _on_divider_drag(self, event, column):
        """Handle column resize dragging - DRY pattern from dashboard."""
        if not self.resize_active:
            return

        # Calculate the change in position
        delta = event.x_root - self.resize_start_x

        # Update the width of the current column
        if delta != 0:
            self.column_widths[column] = max(self.min_column_width, self.column_widths[column] + delta)
            self.resize_start_x = event.x_root

            # Apply the new width to the grid columns
            self.headers_frame.grid_columnconfigure(column, minsize=self.column_widths[column])

            # Update all row frames to match
            for row_frame in self.row_frames.values():
                row_frame.grid_columnconfigure(column, minsize=self.column_widths[column])

    def _on_divider_release(self, event, column):
        """Finish column resize operation - DRY pattern from dashboard."""
        self.resize_active = False
        self.resize_column = None

    def _sort_ports(self):
        """Sort the filtered_ports based on current sort settings.

        Favorites are always sorted to the top, followed by regular sort order.
        """
        # Get favorite ports for sorting
        favorite_ports = set()
        if self.favorites_service:
            favorite_ports = self.favorites_service.get_favorite_port_numbers()

        key = self.header_to_key.get(self.sort_column) if self.sort_column else None

        def get_sort_value(port):
            # Primary sort: favorites first (0 for favorites, 1 for non-favorites)
            port_num = port.get("port", 0)
            is_fav = 0 if port_num in favorite_ports else 1

            # Secondary sort: by column if specified
            if key == "_risk":
                # Sort by risk level: safe < caution < critical
                risk = self.classifier.classify(port)
                risk_order = {"safe": 0, "caution": 1, "critical": 2}
                secondary = risk_order.get(risk, 0)
            elif key == "_owner":
                secondary = owner_column_text(port.get("owner")).lower()
            elif key == "process_create_time":
                # Sort by age: older processes first (ascending = oldest first)
                # Use negative create_time so ascending = longest running first
                secondary = -(port.get(key, 0) or 0)
            elif key in ("port", "pid", "connection_count"):
                # Numeric sorting
                secondary = port.get(key, 0)
            elif key:
                # String sorting (case-insensitive)
                secondary = str(port.get(key, "")).lower()
            else:
                # Default: sort by port number
                secondary = port_num

            return (is_fav, secondary)

        reverse = not self.sort_ascending if self.sort_column else False
        self.filtered_ports.sort(key=get_sort_value, reverse=reverse)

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

        # Update interface dropdown with available interfaces
        self._update_interface_options()

        self._apply_filters()
        self._hide_loading()

    def _update_interface_options(self):
        """Update the network interface dropdown with available interfaces."""
        interfaces = interfaces_from_ports(self.ports)  # the ports from this refresh: no second scan

        # Build options list: All, Localhost, External, then specific IPs
        options = ["All", "Localhost", "External"]

        # Add specific IP addresses that are found
        for ip in interfaces:
            if ip not in ("127.0.0.1", "::1", "0.0.0.0", "::"):
                # Only add external IPs as specific options
                if ip not in options:
                    options.append(ip)

        # Update the dropdown
        self.interface_menu.configure(values=options)

        # Reset to "All" if current selection is no longer valid
        current = self.interface_var.get()
        if current not in options:
            self.interface_var.set(SECONDARY_FILTER_DEFAULTS["interface"])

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
        import time

        self._update_more_filters_button()
        search_text = self.search_var.get().lower()
        protocol = self.protocol_var.get()
        interface = self.interface_var.get()
        time_filter = self.time_filter_var.get()
        category_filter = self.category_var.get()
        favorites_filter = self.favorites_filter_var.get()
        risk_filter = self.risk_level_var.get()
        owner_filter = self.owner_filter_var.get()

        # Get favorite port numbers for filtering
        favorite_ports = set()
        if self.favorites_service:
            favorite_ports = self.favorites_service.get_favorite_port_numbers()

        # Calculate time cutoff for time-based filter
        current_time = time.time()
        time_cutoff = None
        time_filter_seconds = {
            "Last 5 minutes": 5 * 60,
            "Last 15 minutes": 15 * 60,
            "Last hour": 60 * 60,
            "Last 24 hours": 24 * 60 * 60,
        }
        if time_filter in time_filter_seconds:
            time_cutoff = current_time - time_filter_seconds[time_filter]

        # Get the selected category object for filtering
        selected_category = None
        if category_filter != SECONDARY_FILTER_DEFAULTS["category"] and self.custom_categories:
            for cat in self.custom_categories.get_all_categories():
                if cat.name == category_filter:
                    selected_category = cat
                    break

        self.filtered_ports = []
        for port in self.ports:
            port_num = port.get("port", 0)

            # Favorites filter
            if favorites_filter == "Favorites Only":
                if port_num not in favorite_ports:
                    continue
            elif favorites_filter == "Non-Favorites":
                if port_num in favorite_ports:
                    continue

            # Protocol filter
            if protocol != SECONDARY_FILTER_DEFAULTS["protocol"] and port.get("protocol", "").upper() != protocol:
                continue

            # Network interface filter
            if interface != SECONDARY_FILTER_DEFAULTS["interface"]:
                ip = port.get("ip", "")
                if interface == "Localhost":
                    # Show only localhost addresses (127.0.0.1, ::1)
                    if not self._is_localhost_ip(ip):
                        continue
                elif interface == "External":
                    # Show only external/public interface addresses
                    if self._is_localhost_ip(ip) and ip not in ("0.0.0.0", "::"):
                        continue
                else:
                    # Specific IP address filter
                    if ip != interface:
                        continue

            # Time-based filter
            if time_cutoff is not None:
                first_seen = port.get("first_seen", 0)
                if first_seen < time_cutoff:
                    continue

            # Custom category filter
            if selected_category is not None:
                if not selected_category.matches(port):
                    continue

            # Risk level filter
            if risk_filter == "Conflicts":
                # Show only ports with conflicts or TIME_WAIT issues
                has_conflict = self.classifier.has_conflict(port)
                has_socket_issue = self.classifier.has_socket_issue(port)
                if not has_conflict and not has_socket_issue:
                    continue
            elif risk_filter != "All Risks":
                try:
                    port_risk = self.classifier.classify(port)
                    if port_risk:
                        port_risk = port_risk.capitalize()
                        if port_risk != risk_filter:
                            continue
                except Exception:
                    # If classification fails, skip this port
                    continue

            # Owner filter (apps, Windows services, device software, external drives)
            if not matches_owner_filter(port.get("owner"), owner_filter):
                continue

            # Search filter (searches port number, process name, process path, owner and maker)
            if search_text:
                port_str = str(port.get("port", ""))
                process = port.get("process", "").lower()
                # Normalize path for search (handle both forward and backslashes)
                process_path = port.get("process_path", "").lower().replace("\\", "/")
                search_normalized = search_text.replace("\\", "/")
                owner = port.get("owner")
                owner_text = f"{owner_column_text(owner)} {owner.maker}".lower() if owner else ""

                if (search_normalized not in port_str and
                    search_normalized not in process and
                    search_normalized not in process_path and
                    search_normalized not in owner_text):
                    continue

            self.filtered_ports.append(port)

        # Apply current sorting if any
        self._sort_ports()

        self._update_list()
        self.count_label.configure(text=f"{len(self.filtered_ports)} ports found")

    def _is_localhost_ip(self, ip: str) -> bool:
        """Check if an IP address is a localhost address."""
        return ip in ("127.0.0.1", "::1", "localhost")

    def _update_list(self):
        """Update the port list display."""
        # The Treeview shows the flat view only, and only when there are ports (no ports: the old empty label)
        tree_mode = self.port_tree is not None and not self.is_grouped_view and bool(self.filtered_ports)

        # Save currently selected ports by their unique identifiers (port, pid, protocol), before the table changes.
        # When the Treeview is on screen, its selection is the truth; otherwise the old row numbers are.
        # (The row numbers may already point at other ports after a rescan.)
        was_tree = self._tree_is_shown()
        selected_port_keys = set()
        if was_tree:
            selected_port_keys = {self._port_key(port) for port in self.port_tree.selected_ports()}
        else:
            for idx in self.selected_indices:
                if 0 <= idx < len(self.filtered_ports):
                    port = self.filtered_ports[idx]
                    key = (port.get("port"), port.get("pid"), port.get("protocol"))
                    selected_port_keys.add(key)
        self._show_tree(tree_mode)

        # Clear existing rows
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        # Reset row tracking
        self.row_frames = {}
        self.group_frames = {}
        self.selected_row_frame = None
        self.selected_indices = set()

        if not self.filtered_ports:
            if self.port_tree is not None:  # no rows: the table is empty and nothing is selected
                self.port_tree.fill([])
                self._sync_selection()
            self.empty_label = ctk.CTkLabel(
                self.list_frame,
                text="No ports found",
                font=ctk.CTkFont(size=14),
            )
            self.empty_label.grid(row=0, column=0, pady=20)
            self._update_selection_count()
            return

        if self.is_grouped_view:
            # Build and display grouped view
            self._build_process_groups()
            self._update_grouped_list(selected_port_keys)
        elif tree_mode:
            self._update_tree_list(selected_port_keys)
        else:
            # Display flat view
            self._update_flat_list(selected_port_keys)

        # Update selected ports list and count
        self._update_selected_ports_list()

        # Update button states based on restored selection
        if self.selected_indices:
            self.release_btn.configure(state="normal")
            self.more_btn.configure(state="normal")
            if self.selected_ports_list:
                self.selected_port = self.selected_ports_list[0]
                first_selected_idx = min(self.selected_indices)
                self.selected_row_frame = self.row_frames.get(first_selected_idx)
        else:
            self.release_btn.configure(state="disabled")
            self.more_btn.configure(state="disabled")
            self.selected_port = None

        self._update_selection_count()

    def _update_flat_list(self, selected_port_keys: set):
        """Update the list in flat (non-grouped) view mode.

        Args:
            selected_port_keys: Set of (port, pid, protocol) tuples to restore selection
        """
        # Create rows and restore selection
        for i, port in enumerate(self.filtered_ports):
            self._create_row(i, port)

            # Restore selection if this port was previously selected
            key = (port.get("port"), port.get("pid"), port.get("protocol"))
            if key in selected_port_keys:
                self.selected_indices.add(i)
                if i in self.row_frames:
                    self.row_frames[i].configure(fg_color="#2196F3")
                if self.last_selected_index is None:
                    self.last_selected_index = i

    def _update_grouped_list(self, selected_port_keys: set):
        """Update the list in grouped view mode.

        Args:
            selected_port_keys: Set of (port, pid, protocol) tuples to restore selection
        """
        row_index = 0
        port_index = 0  # Tracks index in filtered_ports for selection

        for process_name, group in self.process_groups.items():
            # Create group header row
            self._create_group_header(row_index, process_name, group)
            row_index += 1

            # Create child port rows if group is expanded
            if process_name in self.expanded_groups:
                for port in group["ports"]:
                    # Find the actual index in filtered_ports
                    actual_index = self.filtered_ports.index(port) if port in self.filtered_ports else port_index
                    self._create_grouped_port_row(row_index, actual_index, port)

                    # Restore selection if this port was previously selected
                    key = (port.get("port"), port.get("pid"), port.get("protocol"))
                    if key in selected_port_keys:
                        self.selected_indices.add(actual_index)
                        if actual_index in self.row_frames:
                            self.row_frames[actual_index].configure(fg_color="#2196F3")
                        if self.last_selected_index is None:
                            self.last_selected_index = actual_index

                    row_index += 1
                    port_index += 1
            else:
                port_index += len(group["ports"])

    def _create_group_header(self, row_index: int, process_name: str, group: Dict[str, Any]):
        """Create a process group header row.

        Args:
            row_index: Grid row index for this header
            process_name: Name of the process
            group: Group data dictionary with port_count, aggregate_risk, etc.
        """
        from ..components.dialogs import Tooltip

        is_expanded = process_name in self.expanded_groups
        port_count = group["port_count"]
        pid_count = group["pid_count"]
        aggregate_risk = group["aggregate_risk"]
        total_connections = group["total_connections"]

        # Risk level colors
        colors = {
            "safe": "#4CAF50",
            "caution": "#FF9800",
            "critical": "#F44336",
        }
        risk_color = colors.get(aggregate_risk, "#FFFFFF")

        # Create group header frame with distinct background
        group_frame = ctk.CTkFrame(self.list_frame, fg_color=("#E3F2FD", "#1A3A5C"))
        group_frame.grid(row=row_index, column=0, sticky="ew", pady=2)
        group_frame.grid_columnconfigure(1, weight=1)  # Process name column expands

        self.group_frames[process_name] = group_frame

        # Expand/collapse indicator
        expand_icon = "▼" if is_expanded else "▶"
        expand_label = ctk.CTkLabel(
            group_frame,
            text=expand_icon,
            font=ctk.CTkFont(size=12),
            width=30,
            cursor="hand2",
        )
        expand_label.grid(row=0, column=0, padx=5, pady=8)
        expand_label.bind("<Button-1>", lambda e, pn=process_name: self._toggle_group_expand(pn))

        # Process name with port count and service names
        name_text = f"{process_name} ({port_count} port{'s' if port_count != 1 else ''})"
        service_names_in_group = sorted(group.get("service_names_set", set()))
        if service_names_in_group:
            if len(service_names_in_group) <= 3:
                name_text += f" - {', '.join(service_names_in_group)}"
            else:
                shown = ", ".join(service_names_in_group[:3])
                name_text += f" - {shown}, +{len(service_names_in_group) - 3} more"
        # Owner of the group's programs (services are listed above, so only other owners are shown)
        group_owner = group["ports"][0].get("owner") if group.get("ports") else None
        if group_owner and group_owner.kind != OWNER_SERVICE:
            name_text += f" - {owner_column_text(group_owner)}"
        if pid_count > 1:
            name_text += f" | {pid_count} instances"
        process_label = ctk.CTkLabel(
            group_frame,
            text=name_text,
            font=ctk.CTkFont(weight="bold"),
            anchor="w",
            cursor="hand2",
        )
        process_label.grid(row=0, column=1, padx=5, pady=8, sticky="ew")
        process_label.bind("<Button-1>", lambda e, pn=process_name: self._toggle_group_expand(pn))
        process_label.bind("<Double-Button-1>", lambda e, pn=process_name: self._select_group(pn, e))

        # Tooltip showing more details
        group_tooltip = f"Click to expand/collapse\nDouble-click to select all {port_count} ports\n\nTotal connections: {total_connections}"
        if service_names_in_group:
            group_tooltip += "\n\nServices:\n" + "\n".join(f"  - {s}" for s in service_names_in_group)
        if group_owner and group_owner.kind != OWNER_SERVICE:
            group_tooltip += "\n\n" + owner_tooltip_text(group_owner)
        Tooltip(process_label, group_tooltip)

        # Total connections
        conn_label = ctk.CTkLabel(
            group_frame,
            text=f"{total_connections} conn",
            font=ctk.CTkFont(size=11),
            width=60,
        )
        conn_label.grid(row=0, column=2, padx=5, pady=8)

        # Aggregate risk indicator
        risk_levels = group["risk_levels"]
        risk_text = []
        if risk_levels["critical"] > 0:
            risk_text.append(f"🔴{risk_levels['critical']}")
        if risk_levels["caution"] > 0:
            risk_text.append(f"🟡{risk_levels['caution']}")
        if risk_levels["safe"] > 0:
            risk_text.append(f"🟢{risk_levels['safe']}")

        risk_label = ctk.CTkLabel(
            group_frame,
            text=" ".join(risk_text) if risk_text else "●",
            text_color=risk_color,
            font=ctk.CTkFont(size=11),
            width=100,
        )
        risk_label.grid(row=0, column=3, padx=5, pady=8)
        Tooltip(risk_label, f"Risk breakdown:\nCritical: {risk_levels['critical']}\nCaution: {risk_levels['caution']}\nSafe: {risk_levels['safe']}")

        # Select all button for group
        select_btn = ctk.CTkButton(
            group_frame,
            text="Select All",
            command=lambda pn=process_name: self._select_group(pn),
            width=70,
            height=24,
            font=ctk.CTkFont(size=11),
        )
        select_btn.grid(row=0, column=4, padx=5, pady=8)

        # Bind click on group header frame
        group_frame.bind("<Button-1>", lambda e, pn=process_name: self._toggle_group_expand(pn))

    def _create_grouped_port_row(self, row_index: int, port_index: int, port: Dict[str, Any]):
        """Create a port row within a process group (indented child row).

        Args:
            row_index: Grid row index for display
            port_index: Index in filtered_ports for selection tracking
            port: Port dictionary
        """
        from ..components.dialogs import Tooltip, VulnerabilityDetailsDialog

        risk = self.classifier.classify(port)
        recommendation = self.classifier.get_recommendation(port)
        is_suspicious = recommendation.get("suspicious", False)
        has_conflict = self.classifier.has_conflict(port)
        has_socket_issue = self.classifier.has_socket_issue(port)

        # Check for vulnerabilities
        has_vulnerabilities = False
        vulnerability_info = None
        if self.vulnerability_db:
            vulnerability_info = self.vulnerability_db.get_vulnerability_summary(port)
            has_vulnerabilities = vulnerability_info is not None

        colors = {
            "safe": "#4CAF50",
            "caution": "#FF9800",
            "critical": "#F44336",
            "suspicious": "#9C27B0",
            "conflict": "#E91E63",
            "vulnerable": "#B71C1C",
        }

        # Create child row frame with indentation
        row_frame = ctk.CTkFrame(self.list_frame)
        row_frame.grid(row=row_index, column=0, sticky="ew", pady=1, padx=(20, 0))  # Indent 20px

        # Configure columns for grouped view using dynamic widths
        config = self.GROUPED_COLUMN_CONFIG
        default_minwidths = config["minwidths"]
        # Use dynamic column widths if available, otherwise use default minwidths
        minwidths = [self.column_widths.get(i, default_minwidths[i]) for i in range(len(default_minwidths))]

        for col_idx, (weight, minwidth) in enumerate(zip(config["weights"], default_minwidths)):
            col_width = self.column_widths.get(col_idx, minwidth)
            row_frame.grid_columnconfigure(col_idx, weight=0, minsize=col_width)

        self.row_frames[port_index] = row_frame

        # Click handlers
        click_handler = lambda e, idx=port_index, p=port, rf=row_frame: self._on_row_click(e, idx, p, rf)
        right_click_handler = lambda e, idx=port_index, p=port, rf=row_frame: self._on_row_right_click(e, idx, p, rf)
        row_frame.bind("<Button-1>", click_handler)
        row_frame.bind("<Button-3>", right_click_handler)

        # Indent placeholder (empty first column)
        indent_label = ctk.CTkLabel(row_frame, text="", width=minwidths[0])
        indent_label.grid(row=0, column=0, padx=2, pady=5)
        indent_label.bind("<Button-1>", click_handler)

        # Port number
        port_num = port.get("port", "")
        port_label = ctk.CTkLabel(row_frame, text=str(port_num), width=minwidths[1], anchor="w")
        port_label.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        port_label.bind("<Button-1>", click_handler)
        port_label.bind("<Button-3>", right_click_handler)

        port_description = self.classifier.get_description(port_num)
        if port_description:
            Tooltip(port_label, f"Port {port_num}: {port_description}")

        # Protocol
        protocol_label = ctk.CTkLabel(row_frame, text=port.get("protocol", ""), width=minwidths[2], anchor="w")
        protocol_label.grid(row=0, column=2, padx=5, pady=5, sticky="ew")
        protocol_label.bind("<Button-1>", click_handler)
        protocol_label.bind("<Button-3>", right_click_handler)

        # PID (column 3)
        pid_label = ctk.CTkLabel(row_frame, text=str(port.get("pid", "")), width=minwidths[3], anchor="w")
        pid_label.grid(row=0, column=3, padx=5, pady=5, sticky="ew")
        pid_label.bind("<Button-1>", click_handler)
        pid_label.bind("<Button-3>", right_click_handler)

        # Age (column 4)
        age_text, age_tooltip = self._format_process_age(port)
        age_label = ctk.CTkLabel(row_frame, text=age_text, width=minwidths[4], anchor="w")
        age_label.grid(row=0, column=4, padx=5, pady=5, sticky="ew")
        age_label.bind("<Button-1>", click_handler)
        age_label.bind("<Button-3>", right_click_handler)
        if age_tooltip:
            Tooltip(age_label, age_tooltip)

        # Connection count (column 5)
        connection_count = port.get("connection_count", 1)
        established_count = port.get("established_count", 0)
        conn_text = str(connection_count)
        if established_count > 0:
            conn_text = f"{connection_count} ({established_count})"

        conn_label = ctk.CTkLabel(
            row_frame,
            text=conn_text,
            width=minwidths[5],
            anchor="w",
            cursor="hand2" if connection_count > 0 else "",
            text_color=("#2196F3", "#64B5F6") if connection_count > 1 else None,
        )
        conn_label.grid(row=0, column=5, padx=5, pady=5, sticky="ew")
        conn_label.bind("<Button-1>", lambda e, p=port: self._show_connection_details(e, p))
        conn_label.bind("<Button-3>", right_click_handler)

        # Status indicator (column 6)
        # Build status text and determine color priority
        risk_text = risk.capitalize()
        status_parts = []

        if has_vulnerabilities:
            severity = vulnerability_info.get("highest_severity", "unknown")
            cve_id = vulnerability_info.get("most_severe", {}).get("cve_id", "CVE")
            status_text = f"!!! {cve_id}"
            status_color = colors.get("vulnerable", "#B71C1C")
        elif has_conflict or has_socket_issue:
            if has_conflict:
                status_parts.append("! Conflict")
            else:
                status_parts.append("~ TIME_WAIT")
            # Show risk level along with the issue
            status_parts.append(f"[{risk_text}]")
            status_text = " ".join(status_parts)
            status_color = colors.get("conflict", "#E91E63")
        elif is_suspicious:
            status_text = f"⚠ Suspicious [{risk_text}]"
            status_color = colors.get("suspicious", "#9C27B0")
        else:
            status_text = risk_text
            status_color = colors.get(risk, "#FFFFFF")

        status_label = ctk.CTkLabel(
            row_frame,
            text=status_text,
            text_color=status_color,
            width=minwidths[6],
            anchor="w",
            cursor="hand2" if has_vulnerabilities else "",
        )
        status_label.grid(row=0, column=6, padx=5, pady=5, sticky="ew")
        status_label.bind("<Button-1>", click_handler)
        status_label.bind("<Button-3>", right_click_handler)

        if has_vulnerabilities:
            status_label.bind("<Button-1>", lambda e, p=port, vi=vulnerability_info: self._show_vulnerability_details(e, p, vi))

        # Tooltip with recommendation
        tooltip_text = recommendation.get("text", "")
        if port_description:
            tooltip_text = f"{port_description}\n{tooltip_text}"
        Tooltip(status_label, tooltip_text)

    @staticmethod
    def _format_process_age(port: Dict[str, Any]) -> tuple:
        """Format process age as a human-readable string with tooltip.

        Args:
            port: Port dictionary with process_create_time field

        Returns:
            Tuple of (display_text, tooltip_text)
        """
        import time
        from datetime import datetime

        create_time = port.get("process_create_time", 0)
        if not create_time:
            return ("--", "Process start time unavailable")

        now = time.time()
        elapsed = now - create_time
        if elapsed < 0:
            elapsed = 0

        # Format the elapsed time
        minutes = int(elapsed // 60)
        hours = int(elapsed // 3600)
        days = int(elapsed // 86400)

        if days > 0:
            remaining_hours = (int(elapsed) % 86400) // 3600
            age_text = f"{days}d {remaining_hours}h"
        elif hours > 0:
            remaining_mins = (int(elapsed) % 3600) // 60
            age_text = f"{hours}h {remaining_mins}m"
        elif minutes > 0:
            age_text = f"{minutes}m"
        else:
            age_text = "< 1m"

        # Tooltip with exact start time
        start_dt = datetime.fromtimestamp(create_time)
        tooltip = f"Started: {start_dt.strftime('%Y-%m-%d %H:%M:%S')}\nRunning for: {age_text}"

        return (age_text, tooltip)

    def _create_row(self, index: int, port: Dict[str, Any]):
        """Create a port row."""
        from ..components.dialogs import Tooltip, VulnerabilityDetailsDialog

        risk = self.classifier.classify(port)
        recommendation = self.classifier.get_recommendation(port)
        is_suspicious = recommendation.get("suspicious", False)
        has_conflict = self.classifier.has_conflict(port)
        has_socket_issue = self.classifier.has_socket_issue(port)

        # Check for vulnerabilities
        has_vulnerabilities = False
        vulnerability_info = None
        if self.vulnerability_db:
            vulnerability_info = self.vulnerability_db.get_vulnerability_summary(port)
            has_vulnerabilities = vulnerability_info is not None

        # Check for custom categories
        custom_category = None
        if self.custom_categories:
            custom_category = self.custom_categories.get_primary_category(port)

        # Check if port is a favorite
        port_num = port.get("port", 0)
        is_favorite = False
        if self.favorites_service:
            is_favorite = self.favorites_service.is_favorite(port_num)

        colors = {
            "safe": "#4CAF50",
            "caution": "#FF9800",
            "critical": "#F44336",
            "suspicious": "#9C27B0",  # Purple for suspicious ports
            "conflict": "#E91E63",  # Pink for conflicts
            "vulnerable": "#B71C1C",  # Deep red for vulnerabilities
        }

        # Get column configuration for consistent alignment with headers
        weights = self.COLUMN_CONFIG["weights"]
        default_minwidths = self.COLUMN_CONFIG["minwidths"]
        # Use dynamic column widths if available, otherwise use default minwidths
        minwidths = [self.column_widths.get(i, default_minwidths[i]) for i in range(len(default_minwidths))]

        row_frame = ctk.CTkFrame(self.list_frame)
        row_frame.grid(row=index, column=0, sticky="ew", pady=2)

        # Apply same column configuration as headers for alignment using dynamic widths
        for col_idx, (weight, minwidth) in enumerate(zip(weights, minwidths)):
            # Use dynamic column width if available, otherwise use minwidth
            col_width = self.column_widths.get(col_idx, minwidth)
            row_frame.grid_columnconfigure(col_idx, weight=0, minsize=col_width)

        # Store reference to row frame for selection highlighting
        self.row_frames[index] = row_frame

        # Bind click event to the frame (pass index for multi-select)
        click_handler = lambda e, idx=index, p=port, rf=row_frame: self._on_row_click(e, idx, p, rf)
        row_frame.bind("<Button-1>", click_handler)

        # Bind right-click for context menu
        right_click_handler = lambda e, idx=index, p=port, rf=row_frame: self._on_row_right_click(e, idx, p, rf)
        row_frame.bind("<Button-3>", right_click_handler)

        # Favorite star icon (column 0)
        star_icon = "★" if is_favorite else "☆"
        star_color = ("#FFD700", "#FFC107") if is_favorite else ("#808080", "#A0A0A0")  # Gold when favorite, gray otherwise
        star_label = ctk.CTkLabel(
            row_frame,
            text=star_icon,
            width=minwidths[0],
            anchor="center",
            cursor="hand2",
            text_color=star_color,
            font=ctk.CTkFont(size=16),
        )
        star_label.grid(row=0, column=0, padx=2, pady=5, sticky="ew")
        star_label.bind("<Button-1>", lambda e, pn=port_num: self._toggle_favorite(pn))
        Tooltip(star_label, "Click to toggle favorite" if not is_favorite else "Click to remove from favorites")

        # Port number with tooltip showing description (column 1)
        port_label = ctk.CTkLabel(row_frame, text=str(port_num), width=minwidths[1], anchor="w")
        port_label.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        port_label.bind("<Button-1>", lambda e, idx=index, p=port, rf=row_frame: self._on_row_click(e, idx, p, rf))
        port_label.bind("<Button-3>", right_click_handler)

        # Add tooltip showing port description if available
        port_description = self.classifier.get_description(port_num)
        if port_description:
            Tooltip(port_label, f"Port {port_num}: {port_description}")

        # Protocol (column 2)
        protocol_label = ctk.CTkLabel(row_frame, text=port.get("protocol", ""), width=minwidths[2], anchor="w")
        protocol_label.grid(row=0, column=2, padx=5, pady=5, sticky="ew")
        protocol_label.bind("<Button-1>", lambda e, idx=index, p=port, rf=row_frame: self._on_row_click(e, idx, p, rf))
        protocol_label.bind("<Button-3>", right_click_handler)

        # Process name with tooltip showing full path (column 3)
        # Build display text: append service names for service host processes
        process_display = port.get("process", "")
        service_names = port.get("service_names", [])
        full_process_display = process_display
        if service_names:
            if len(service_names) <= 2:
                full_process_display = f"{process_display} [{', '.join(service_names)}]"
            else:
                shown = ", ".join(service_names[:2])
                full_process_display = f"{process_display} [{shown}, +{len(service_names) - 2} more]"

        # Add custom category suffix if applicable
        if custom_category:
            full_process_display = f"{full_process_display} [{custom_category.name}]"

        # Truncate to fit column width (~30 chars for 200px column)
        col3_width = self.column_widths.get(3, 200)
        max_chars = max(6, col3_width // self.PIXELS_PER_CHAR)
        truncated = full_process_display
        if len(full_process_display) > max_chars:
            truncated = full_process_display[:max_chars - 1] + "\u2026"

        process_label = ctk.CTkLabel(
            row_frame, text=truncated, width=col3_width, anchor="w",
        )
        process_label.grid(row=0, column=3, padx=5, pady=5, sticky="ew")
        process_label.bind("<Button-1>", lambda e, idx=index, p=port, rf=row_frame: self._on_row_click(e, idx, p, rf))
        process_label.bind("<Button-3>", right_click_handler)

        # Tooltip showing full process name, path, and service names
        process_path = port.get("process_path", "")
        tooltip_parts = [full_process_display]
        if process_path:
            tooltip_parts.append(f"Path: {process_path}")
        if service_names:
            tooltip_parts.append("Services: " + ", ".join(service_names))
        if custom_category:
            tooltip_parts.append(f"Category: {custom_category.name}\n{custom_category.description}")
        Tooltip(process_label, "\n".join(tooltip_parts))

        # Owner in plain words, with maker, file, drive and safety line on hover (column 4)
        owner = port.get("owner")
        col4_width = self.column_widths.get(4, minwidths[4])
        owner_text = owner_column_text(owner, max_chars=max(6, col4_width // self.PIXELS_PER_CHAR))
        owner_label = ctk.CTkLabel(row_frame, text=owner_text, width=col4_width, anchor="w")
        owner_label.grid(row=0, column=4, padx=5, pady=5, sticky="ew")
        owner_label.bind("<Button-1>", lambda e, idx=index, p=port, rf=row_frame: self._on_row_click(e, idx, p, rf))
        owner_label.bind("<Button-3>", right_click_handler)
        if owner:
            Tooltip(owner_label, owner_tooltip_text(owner))

        # PID (column 5)
        pid_label = ctk.CTkLabel(row_frame, text=str(port.get("pid", "")), width=minwidths[5], anchor="w")
        pid_label.grid(row=0, column=5, padx=5, pady=5, sticky="ew")
        pid_label.bind("<Button-1>", lambda e, idx=index, p=port, rf=row_frame: self._on_row_click(e, idx, p, rf))
        pid_label.bind("<Button-3>", right_click_handler)

        # Age / uptime (column 5)
        age_text, age_tooltip = self._format_process_age(port)
        age_label = ctk.CTkLabel(row_frame, text=age_text, width=minwidths[6], anchor="w")
        age_label.grid(row=0, column=6, padx=5, pady=5, sticky="ew")
        age_label.bind("<Button-1>", lambda e, idx=index, p=port, rf=row_frame: self._on_row_click(e, idx, p, rf))
        age_label.bind("<Button-3>", right_click_handler)
        if age_tooltip:
            Tooltip(age_label, age_tooltip)

        # Connection count with clickable expand button (column 6)
        connection_count = port.get("connection_count", 1)
        established_count = port.get("established_count", 0)

        # Create clickable connection count label
        conn_text = str(connection_count)
        if established_count > 0:
            conn_text = f"{connection_count} ({established_count})"

        conn_label = ctk.CTkLabel(
            row_frame,
            text=conn_text,
            width=minwidths[7],
            anchor="w",
            cursor="hand2" if connection_count > 0 else "",
            text_color=("#2196F3", "#64B5F6") if connection_count > 1 else None,
        )
        conn_label.grid(row=0, column=7, padx=5, pady=5, sticky="ew")
        conn_label.bind("<Button-1>", lambda e, p=port: self._show_connection_details(e, p))
        conn_label.bind("<Button-3>", right_click_handler)

        # Add tooltip for connections column
        conn_tooltip = f"Click to view {connection_count} connection(s)"
        if established_count > 0:
            conn_tooltip += f"\n({established_count} established)"
        Tooltip(conn_label, conn_tooltip)

        # Status indicator with tooltip showing recommendation (column 7)
        # Priority: Vulnerability > Conflict > Suspicious > Risk
        if has_vulnerabilities:
            severity = vulnerability_info.get("highest_severity", "unknown")
            count = vulnerability_info.get("count", 1)
            cve_id = vulnerability_info.get("most_severe", {}).get("cve_id", "CVE")
            status_text = f"!!! {cve_id}"
            status_color = colors.get("vulnerable", "#B71C1C")
        elif has_conflict or has_socket_issue:
            conflict_info = self.classifier.get_conflict_info(port)
            risk_text = risk.capitalize()
            if has_conflict:
                status_text = f"! Conflict [{risk_text}]"
            else:
                status_text = f"~ TIME_WAIT [{risk_text}]"
            status_color = colors.get("conflict", "#E91E63")
        elif is_suspicious:
            risk_text = risk.capitalize()
            status_text = f"⚠ Suspicious [{risk_text}]"
            status_color = colors.get("suspicious", "#9C27B0")
        else:
            status_text = risk.capitalize()
            status_color = colors.get(risk, "#FFFFFF")

        status_label = ctk.CTkLabel(
            row_frame,
            text=status_text,
            text_color=status_color,
            width=minwidths[8],
            anchor="w",
            cursor="hand2" if has_vulnerabilities else "",
        )
        status_label.grid(row=0, column=8, padx=5, pady=5, sticky="ew")
        status_label.bind("<Button-1>", lambda e, idx=index, p=port, rf=row_frame: self._on_row_click(e, idx, p, rf))
        status_label.bind("<Button-3>", right_click_handler)

        # Make vulnerable ports clickable to show details dialog
        if has_vulnerabilities:
            status_label.bind("<Button-1>", lambda e, p=port, vi=vulnerability_info: self._show_vulnerability_details(e, p, vi))

        # Add tooltip with recommendation text
        tooltip_text = recommendation.get("text", "")
        if port_description:
            tooltip_text = f"{port_description}\n{tooltip_text}"

        # Add conflict warning to tooltip if applicable
        if has_conflict or has_socket_issue:
            conflict_info = self.classifier.get_conflict_info(port)
            if conflict_info:
                conflict_msg = conflict_info.get("message", "")
                conflict_suggestion = conflict_info.get("suggestion", "")
                tooltip_text = f"⚠️ CONFLICT: {conflict_msg}\n\nSuggestion: {conflict_suggestion}\n\n{tooltip_text}"

        # Add suspicious reason to tooltip if applicable
        suspicious_reason = recommendation.get("suspicious_reason")
        if suspicious_reason and not suspicious_reason in tooltip_text:
            tooltip_text = f"⚠️ {suspicious_reason}\n\n{tooltip_text}"

        # Add vulnerability warning to tooltip if applicable
        if has_vulnerabilities:
            vuln_count = vulnerability_info.get("count", 0)
            highest_severity = vulnerability_info.get("highest_severity", "unknown")
            most_severe = vulnerability_info.get("most_severe", {})
            cve_id = most_severe.get("cve_id", "Unknown")
            cvss = most_severe.get("cvss_score", 0)
            vuln_desc = most_severe.get("description", "")[:100] + "..." if len(most_severe.get("description", "")) > 100 else most_severe.get("description", "")
            remediation = most_severe.get("remediation", "")
            tooltip_text = f"!!! VULNERABILITY DETECTED !!!\n\n{cve_id} ({highest_severity.upper()}, CVSS: {cvss})\n{vuln_desc}\n\nRemediation: {remediation}\n\nClick for full details.\n\n{tooltip_text}"

        Tooltip(status_label, tooltip_text)

    def _show_vulnerability_details(self, event, port: Dict[str, Any], vulnerability_info: Dict[str, Any]):
        """Show vulnerability details dialog.

        Args:
            event: Click event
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

    def _show_connection_details(self, event, port: Dict[str, Any]):
        """Show connection details dialog.

        Args:
            event: Click event
            port: Port dictionary containing connections list
        """
        from ..components.dialogs import ConnectionDetailsDialog

        port_num = port.get("port", 0)
        protocol = port.get("protocol", "TCP")
        process_name = port.get("process", "Unknown")
        connections = port.get("connections", [])

        # If no connections data, create a minimal entry from the port data
        if not connections:
            connections = [{
                "status": port.get("status", "UNKNOWN"),
                "local_address": port.get("local_address", ""),
                "pid": port.get("pid", 0),
                "process": process_name,
                "ip": port.get("ip", ""),
            }]
            if port.get("remote_address"):
                connections[0]["remote_address"] = port["remote_address"]

        # Send view command to CLI panel
        if self.on_command:
            from ..utils.platform import get_platform
            if get_platform() == "windows":
                cmd = f"netstat -ano | findstr :{port_num}"
            else:
                cmd = f"netstat -an | grep :{port_num}"
            self.on_command(cmd)

        ConnectionDetailsDialog(
            self.winfo_toplevel(),
            port_num=port_num,
            protocol=protocol,
            process_name=process_name,
            connections=connections,
        )

    def _on_row_click(self, event, index: int, port: Dict[str, Any], row_frame: ctk.CTkFrame):
        """Handle row click with multi-selection support.

        Args:
            event: Tkinter event with modifier key state
            index: Index of the clicked row in filtered_ports
            port: Port dictionary for the clicked row
            row_frame: The frame widget of the clicked row
        """
        # Check modifier keys
        ctrl_pressed = event.state & 0x4  # Control key
        shift_pressed = event.state & 0x1  # Shift key

        if ctrl_pressed:
            # Ctrl+click: Toggle individual selection
            if index in self.selected_indices:
                # Deselect this row
                self.selected_indices.discard(index)
                row_frame.configure(fg_color="transparent")
            else:
                # Add to selection
                self.selected_indices.add(index)
                row_frame.configure(fg_color="#2196F3")
            self.last_selected_index = index

        elif shift_pressed and self.last_selected_index is not None:
            # Shift+click: Range selection from last selected to current
            start = min(self.last_selected_index, index)
            end = max(self.last_selected_index, index)

            # Add all rows in range to selection
            for i in range(start, end + 1):
                self.selected_indices.add(i)
                if i in self.row_frames:
                    self.row_frames[i].configure(fg_color="#2196F3")

        else:
            # Regular click: Clear selection and select only this row
            self._clear_selection_highlighting()
            self.selected_indices = {index}
            self.last_selected_index = index
            row_frame.configure(fg_color="#2196F3")

        # Update selected_ports_list based on selected indices
        self._update_selected_ports_list()

        # Update button states based on selection
        if self.selected_indices:
            self.release_btn.configure(state="normal")
            self.more_btn.configure(state="normal")
            # For backwards compatibility, set selected_port to first selected
            self.selected_port = self.selected_ports_list[0] if self.selected_ports_list else None
            self.selected_row_frame = row_frame
        else:
            self.release_btn.configure(state="disabled")
            self.more_btn.configure(state="disabled")
            self.selected_port = None
            self.selected_row_frame = None

        # Update selection count display
        self._update_selection_count()

        # Send command for the clicked port to CLI panel
        if self.on_command:
            from ..utils.platform import get_kill_command
            cmd = get_kill_command(port.get("pid", 0))
            self.on_command(cmd)

    def _clear_selection_highlighting(self):
        """Clear visual highlighting from all selected rows."""
        if self.port_tree is not None:
            self.port_tree.clear_selection()
        for idx in self.selected_indices:
            if idx in self.row_frames:
                self.row_frames[idx].configure(fg_color="transparent")
        self.selected_indices = set()

    # --- Treeview table (flat view, USE_TREEVIEW) -----------------------------

    @staticmethod
    def _port_key(port: Dict[str, Any]) -> tuple:
        """The unique identifier of a port row: (port, pid, protocol)."""
        return (port.get("port"), port.get("pid"), port.get("protocol"))

    def _show_tree(self, show: bool):
        """Show the Treeview (flat view) or the old list and headers (grouped view, no ports, or flag off)."""
        if self.port_tree is None:
            return
        if show:
            self.headers_frame.grid_remove()
            self.list_frame.grid_remove()
            self.port_tree.grid()
        else:
            self.port_tree.grid_remove()
            self.headers_frame.grid()
            self.list_frame.grid()

    def _tree_row(self, port: Dict[str, Any]):
        """One table row: the same inputs the old row builder used, turned into cell texts."""
        risk = self.classifier.classify(port)
        suspicious = self.classifier.get_recommendation(port).get("suspicious", False)
        conflict = None
        if self.classifier.has_conflict(port):
            conflict = "conflict"
        elif self.classifier.has_socket_issue(port):
            conflict = "time_wait"
        cve_id = None
        if self.vulnerability_db:
            info = self.vulnerability_db.get_vulnerability_summary(port)
            if info is not None:
                cve_id = info.get("most_severe", {}).get("cve_id", "CVE")
        category = self.custom_categories.get_primary_category(port) if self.custom_categories else None
        is_favorite = bool(self.favorites_service and self.favorites_service.is_favorite(port.get("port", 0)))
        return build_row(
            port,
            risk=risk,
            owner_text=owner_column_text(port.get("owner")),
            is_favorite=is_favorite,
            now=time.time(),
            category_name=category.name if category else None,
            cve_id=cve_id,
            conflict=conflict,
            suspicious=suspicious,
        )

    def _update_tree_list(self, selected_port_keys: set):
        """Fill the Treeview with the filtered ports and restore the selection by (port, pid, protocol)."""
        favorites = self.favorites_service.get_favorite_port_numbers() if self.favorites_service else frozenset()
        self.port_tree.fill([self._tree_row(port) for port in self.filtered_ports], favorites=favorites)
        self.port_tree.select_where(lambda port: self._port_key(port) in selected_port_keys)
        self._sync_selection()

    def _on_appearance_change(self, *_args):
        """The app switched between light and dark: colour the Treeview to match."""
        if self.port_tree is not None:
            self.port_tree.apply_mode(ctk.get_appearance_mode().lower())

    def _tree_is_shown(self) -> bool:
        """True when the Treeview table is on screen (the flat view with ports)."""
        return self.port_tree is not None and self.port_tree.winfo_manager() == "grid"

    def _index_of_port(self, port: Dict[str, Any]) -> Optional[int]:
        """The row number of a port in filtered_ports, found by its (port, pid, protocol) key."""
        key = self._port_key(port)
        for index, candidate in enumerate(self.filtered_ports):
            if self._port_key(candidate) == key:
                return index
        return None

    def _on_tree_select(self, event=None):
        """The Treeview's selection changed (click, Ctrl or Shift click, arrow keys)."""
        self._sync_selection()
        self.port_tree.reveal()

    def _on_tree_click(self, event):
        """A click in the table. The star toggles a favourite; Connections and a status with details open them.
        Those clicks do not select the row, as before. Other cells use the Treeview's own selection."""
        cell = self.port_tree.cell_at(event.x, event.y)
        if cell is None:
            return None
        port, column = cell
        if column == "star":
            self._toggle_favorite(port.get("port", 0))
            return "break"
        if column == "connections":
            self._show_connection_details(event, port)
            return "break"
        if column == "status" and self.vulnerability_db:
            info = self.vulnerability_db.get_vulnerability_summary(port)
            if info is not None:
                self._show_vulnerability_details(event, port, info)
                return "break"
        return None

    def _on_tree_right_click(self, event):
        """Right-click on a table row: the same menu as before."""
        cell = self.port_tree.cell_at(event.x, event.y)
        if cell is None:
            return
        port, _ = cell
        index = self._index_of_port(port)
        if index is not None:
            self._on_row_right_click(event, index, port, None)

    def _sync_selection(self):
        """The one place that copies the Treeview's selection into the side panel, the count and the Release targets."""
        ports = self.port_tree.selected_ports()
        index_by_key = {self._port_key(port): index for index, port in enumerate(self.filtered_ports)}
        self.selected_indices = {index_by_key[self._port_key(port)] for port in ports
                                 if self._port_key(port) in index_by_key}
        self.selected_ports_list = list(ports)
        self.last_selected_index = max(self.selected_indices) if self.selected_indices else None
        state = "normal" if ports else "disabled"
        self.release_btn.configure(state=state)
        self.more_btn.configure(state=state)
        self.selected_port = ports[0] if ports else None  # the setter refreshes the side panel
        self._update_selection_count()

    def scroll_row_into_view(self, row_frame):
        """Scroll the grouped view's grid just enough that the given row is fully visible (until step 1d)."""
        canvas = self.list_frame._parent_canvas
        self.list_frame.update_idletasks()
        row_top = row_frame.winfo_y()
        row_bottom = row_top + row_frame.winfo_height()
        view_top = canvas.canvasy(0)
        view_height = canvas.winfo_height()
        if row_top < view_top:
            target = row_top
        elif row_bottom > view_top + view_height:
            target = row_bottom - view_height
        else:
            return
        total = max(self.list_frame.winfo_reqheight(), 1)
        canvas.yview_moveto(max(target, 0) / total)

    def _update_selected_ports_list(self):
        """Update the list of selected port dictionaries based on selected indices."""
        self.selected_ports_list = []
        for idx in sorted(self.selected_indices):
            if 0 <= idx < len(self.filtered_ports):
                self.selected_ports_list.append(self.filtered_ports[idx])

    def _update_selection_count(self):
        """Update the selection count display in the UI."""
        count = len(self.selected_indices)
        if count == 0:
            self.count_label.configure(text=f"{len(self.filtered_ports)} ports found")
        elif count == 1:
            self.count_label.configure(text=f"{len(self.filtered_ports)} ports found (1 selected)")
        else:
            self.count_label.configure(text=f"{len(self.filtered_ports)} ports found ({count} selected)")

    def _on_select_all(self, event=None):
        """Handle Ctrl+A to select all visible rows."""
        if not self.filtered_ports:
            return "break"

        if self._tree_is_shown():
            self.port_tree.select_where(lambda port: True)
            self._sync_selection()
            return "break"

        # Select all indices
        self.selected_indices = set(range(len(self.filtered_ports)))
        self.last_selected_index = len(self.filtered_ports) - 1

        # Highlight all rows
        for idx, frame in self.row_frames.items():
            frame.configure(fg_color="#2196F3")

        # Update selected ports list
        self._update_selected_ports_list()

        # Update button states
        self.release_btn.configure(state="normal")
        self.more_btn.configure(state="normal")

        # Set selected_port to first selected for backwards compatibility
        if self.selected_ports_list:
            self.selected_port = self.selected_ports_list[0]
            self.selected_row_frame = self.row_frames.get(0)

        # Update selection count display
        self._update_selection_count()

        return "break"  # Prevent default Ctrl+A behavior (select all text)

    def _toggle_favorite(self, port_num: int):
        """Toggle favorite status for a port.

        Args:
            port_num: Port number to toggle favorite status
        """
        if not self.favorites_service:
            return

        # Toggle the favorite status
        is_now_favorite = self.favorites_service.toggle_favorite(port_num)

        # Refresh the display to update star icons
        self._update_list()

        # Show brief feedback via window title
        try:
            root = self.winfo_toplevel()
            original_title = root.title()
            if is_now_favorite:
                root.title(f"★ Added port {port_num} to favorites")
            else:
                root.title(f"☆ Removed port {port_num} from favorites")
            root.after(1500, lambda: root.title(original_title))
        except Exception:
            pass

    def _on_row_right_click(self, event, index: int, port: Dict[str, Any], row_frame: Optional[ctk.CTkFrame]):
        """Handle right-click on a row to show context menu.

        Args:
            event: Tkinter event with click coordinates
            index: Index of the clicked row in filtered_ports
            port: Port dictionary for the clicked row
            row_frame: The frame widget of the clicked row (None in the Treeview table)
        """

        # First, select the row if not already selected
        if index not in self.selected_indices:
            if self._tree_is_shown():
                key = self._port_key(port)
                self.port_tree.select_where(lambda p: self._port_key(p) == key)
                self._sync_selection()
                self.port_tree.show_selection()
            else:
                # Clear previous selection and select this row
                self._clear_selection_highlighting()
                self.selected_indices = {index}
                self.last_selected_index = index
                row_frame.configure(fg_color="#2196F3")
                self._update_selected_ports_list()
                self._update_selection_count()

        # Get port info for context menu
        port_num = port.get("port", 0)
        process_name = port.get("process", "Unknown")
        pid = port.get("pid", 0)

        # Count how many ports belong to this process
        process_port_count = sum(
            1 for p in self.filtered_ports if p.get("process") == process_name
        )

        # Check how many ports of this process are already selected
        selected_process_ports = sum(
            1 for idx in self.selected_indices
            if 0 <= idx < len(self.filtered_ports) and
               self.filtered_ports[idx].get("process") == process_name
        )

        # Count selected ports for multi-selection context
        selected_count = len(self.selected_indices)

        # Create context menu
        context_menu = make_menu(self.winfo_toplevel())

        # === FAVORITES SECTION ===
        # Check if port is already a favorite
        is_favorite = False
        if self.favorites_service:
            is_favorite = self.favorites_service.is_favorite(port_num)

        if is_favorite:
            context_menu.add_command(
                label=f"★ Remove from Favorites",
                command=lambda pn=port_num: self._toggle_favorite(pn)
            )
        else:
            context_menu.add_command(
                label=f"☆ Add to Favorites",
                command=lambda pn=port_num: self._toggle_favorite(pn)
            )

        context_menu.add_separator()

        # === QUICK ACTIONS SECTION ===
        # Release Port(s) option - works with multi-selection
        if selected_count > 1:
            context_menu.add_command(
                label=f"Release {selected_count} Selected Ports",
                command=self._on_release_click
            )
        else:
            context_menu.add_command(
                label=f"Release Port {port_num}",
                command=self._on_release_click
            )

        context_menu.add_separator()

        # === COPY OPTIONS SECTION ===
        context_menu.add_command(
            label=f"Copy Port Number ({port_num})",
            command=lambda: self._copy_to_clipboard(str(port_num))
        )
        context_menu.add_command(
            label=f"Copy Process Name ({process_name})",
            command=lambda: self._copy_to_clipboard(process_name)
        )
        context_menu.add_command(
            label=f"Copy PID ({pid})",
            command=lambda: self._copy_to_clipboard(str(pid))
        )

        # Copy all selected ports if multiple selected
        if selected_count > 1:
            context_menu.add_command(
                label=f"Copy {selected_count} Selected Port Numbers",
                command=self._copy_selected_ports
            )

        context_menu.add_separator()

        # === VIEW/FILTER OPTIONS SECTION ===
        context_menu.add_command(
            label="View Connection Details",
            command=lambda p=port: self._show_connection_details(None, p)
        )

        context_menu.add_command(
            label="View Process Details",
            command=lambda: self._show_process_details(port)
        )

        context_menu.add_separator()

        context_menu.add_command(
            label=f"Filter by '{process_name}'",
            command=lambda: self._filter_by_process(process_name)
        )

        context_menu.add_separator()

        # === SELECTION OPTIONS SECTION ===
        # Add "Select all ports for this process" option
        if process_port_count > 1:
            if selected_process_ports < process_port_count:
                context_menu.add_command(
                    label=f"Select All Ports for '{process_name}' ({process_port_count})",
                    command=lambda: self._select_ports_for_process(process_name)
                )
            if selected_process_ports > 0:
                context_menu.add_command(
                    label=f"Deselect All Ports for '{process_name}'",
                    command=lambda: self._deselect_ports_for_process(process_name)
                )

        context_menu.add_command(
            label="Select All (Ctrl+A)",
            command=self._on_select_all
        )

        if self.selected_indices:
            context_menu.add_command(
                label="Clear Selection",
                command=self._clear_all_selection
            )

        # Display the context menu at cursor position
        try:
            context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            context_menu.grab_release()

    def _select_ports_for_process(self, process_name: str):
        """Select all ports belonging to a specific process.

        Args:
            process_name: Name of the process to select ports for
        """
        if self._tree_is_shown():
            self.port_tree.select_where(lambda port: port.get("process") == process_name, add=True)
            self._sync_selection()
            return

        for idx, port in enumerate(self.filtered_ports):
            if port.get("process") == process_name:
                self.selected_indices.add(idx)
                if idx in self.row_frames:
                    self.row_frames[idx].configure(fg_color="#2196F3")

        # Update state
        self._update_selected_ports_list()
        self._update_selection_count()

        # Update button states
        if self.selected_indices:
            self.release_btn.configure(state="normal")
            self.more_btn.configure(state="normal")
            if self.selected_ports_list:
                self.selected_port = self.selected_ports_list[0]

    def _deselect_ports_for_process(self, process_name: str):
        """Deselect all ports belonging to a specific process.

        Args:
            process_name: Name of the process to deselect ports for
        """
        if self._tree_is_shown():
            self.port_tree.deselect_where(lambda port: port.get("process") == process_name)
            self._sync_selection()
            return

        for idx, port in enumerate(self.filtered_ports):
            if port.get("process") == process_name:
                self.selected_indices.discard(idx)
                if idx in self.row_frames:
                    self.row_frames[idx].configure(fg_color="transparent")

        # Update state
        self._update_selected_ports_list()
        self._update_selection_count()

        # Update button states
        if not self.selected_indices:
            self.release_btn.configure(state="disabled")
            self.more_btn.configure(state="disabled")
            self.selected_port = None
        elif self.selected_ports_list:
            self.selected_port = self.selected_ports_list[0]

    def _clear_all_selection(self):
        """Clear all selected rows."""
        if self._tree_is_shown():
            self.port_tree.clear_selection()
            self._sync_selection()
            return
        self._clear_selection_highlighting()
        self.selected_indices = set()
        self.selected_ports_list = []
        self.selected_port = None
        self.selected_row_frame = None
        self.release_btn.configure(state="disabled")
        self.more_btn.configure(state="disabled")
        self._update_selection_count()

    def _on_select_process(self, event=None):
        """Handle Ctrl+Shift+P to select all ports for the currently selected process."""
        if not self.selected_port:
            return "break"

        process_name = self.selected_port.get("process", "")
        if process_name:
            self._select_ports_for_process(process_name)

        return "break"

    def _on_view_mode_change(self, value: str):
        """Handle view mode change between Flat and Grouped.

        Args:
            value: The selected view mode ('Flat' or 'Grouped')
        """
        self.is_grouped_view = (value == "Grouped")

        # Show/hide expand/collapse button
        if self.is_grouped_view:
            self.expand_collapse_btn.grid()
            self._update_expand_button_text()
        else:
            self.expand_collapse_btn.grid_remove()

        # Recreate headers for the new view mode
        self._create_headers()

        # Rebuild the list in the new view mode
        self._update_list()

    def _toggle_expand_all(self):
        """Toggle expand/collapse all process groups."""
        if not self.is_grouped_view:
            return

        # If any groups are collapsed, expand all; otherwise collapse all
        all_expanded = len(self.expanded_groups) == len(self.process_groups)

        if all_expanded:
            # Collapse all
            self.expanded_groups.clear()
        else:
            # Expand all
            self.expanded_groups = set(self.process_groups.keys())

        self._update_expand_button_text()
        self._update_list()

    def _update_expand_button_text(self):
        """Update the expand/collapse all button text."""
        all_expanded = len(self.expanded_groups) == len(self.process_groups)
        if all_expanded:
            self.expand_collapse_btn.configure(text="Collapse All")
        else:
            self.expand_collapse_btn.configure(text="Expand All")

    def _build_process_groups(self):
        """Build process groups from filtered ports.

        Groups ports by process name and calculates aggregate statistics.
        """
        self.process_groups = {}

        for port in self.filtered_ports:
            process_name = port.get("process", "Unknown")

            if process_name not in self.process_groups:
                self.process_groups[process_name] = {
                    "name": process_name,
                    "ports": [],
                    "port_count": 0,
                    "pids": set(),
                    "risk_levels": {"safe": 0, "caution": 0, "critical": 0},
                    "aggregate_risk": "safe",
                    "total_connections": 0,
                    "service_names_set": set(),
                }

            group = self.process_groups[process_name]
            group["ports"].append(port)
            group["port_count"] += 1
            group["pids"].add(port.get("pid", 0))
            group["total_connections"] += port.get("connection_count", 1)
            for svc in port.get("service_names", []):
                group["service_names_set"].add(svc)

            # Track risk levels
            risk = self.classifier.classify(port)
            if risk in group["risk_levels"]:
                group["risk_levels"][risk] += 1

        # Calculate aggregate risk for each group (highest risk wins)
        for group in self.process_groups.values():
            if group["risk_levels"]["critical"] > 0:
                group["aggregate_risk"] = "critical"
            elif group["risk_levels"]["caution"] > 0:
                group["aggregate_risk"] = "caution"
            else:
                group["aggregate_risk"] = "safe"

            # Convert pids set to count
            group["pid_count"] = len(group["pids"])

        # Sort groups by port count (descending) then by name
        self.process_groups = dict(
            sorted(
                self.process_groups.items(),
                key=lambda x: (-x[1]["port_count"], x[0].lower())
            )
        )

    def _toggle_group_expand(self, process_name: str):
        """Toggle expand/collapse for a specific process group.

        Args:
            process_name: Name of the process group to toggle
        """
        if process_name in self.expanded_groups:
            self.expanded_groups.discard(process_name)
        else:
            self.expanded_groups.add(process_name)

        self._update_expand_button_text()
        self._update_list()

    def _select_group(self, process_name: str, event=None):
        """Select all ports in a process group.

        Args:
            process_name: Name of the process group
            event: Tkinter event (optional)
        """
        # Get all port indices for this process
        indices_to_select = []
        for idx, port in enumerate(self.filtered_ports):
            if port.get("process") == process_name:
                indices_to_select.append(idx)

        # Check modifier keys
        ctrl_pressed = event and (event.state & 0x4)

        if ctrl_pressed:
            # Add to existing selection
            for idx in indices_to_select:
                self.selected_indices.add(idx)
        else:
            # Replace selection
            self._clear_selection_highlighting()
            self.selected_indices = set(indices_to_select)

        # Highlight rows
        for idx in indices_to_select:
            if idx in self.row_frames:
                self.row_frames[idx].configure(fg_color="#2196F3")

        # Update state
        self._update_selected_ports_list()
        self._update_selection_count()

        # Update button states
        if self.selected_indices:
            self.release_btn.configure(state="normal")
            self.more_btn.configure(state="normal")
            if self.selected_ports_list:
                self.selected_port = self.selected_ports_list[0]

    def _release_targets(self) -> List[Dict[str, Any]]:
        """The ports the release card and the release act on: every selected port."""
        if len(self.selected_ports_list) > 1:
            return list(self.selected_ports_list)
        return [self.selected_port] if self.selected_port else []

    def _risk_level(self, port: Dict[str, Any]) -> Optional[str]:
        """The classifier's risk level for a port, or None if it cannot be worked out."""
        try:
            return self.classifier.classify(port)
        except Exception:
            return None

    def _on_release_click(self):
        """Release button: ask inline in the side panel, not in a popup. Covers one port or all selected."""
        targets = self._release_targets()
        if not targets:
            return
        levels = [self._risk_level(port) for port in targets]

        self._confirm_ports = targets  # The card is for these ports only
        if len(targets) == 1:
            lines = release_confirm_lines(targets[0], levels[0])
            button = release_button_text(levels[0])
        else:
            lines = batch_confirm_lines(targets, levels)
            button = release_many_button_text(levels, len(targets))
        self.confirm_text.configure(text="\n".join(lines))
        self.confirm_release_btn.configure(text=button)
        self.confirm_frame.pack(fill="x", padx=14, pady=(0, 8), before=self.release_btn)

    def _hide_release_confirm(self):
        """Hide the inline confirm card (cancel, selection change, or Force Kill)."""
        self._confirm_ports = None
        self.confirm_frame.pack_forget()

    def _confirm_release(self):
        """The user confirmed in the side panel: release the ports the card was opened for."""
        targets = self._release_targets()
        confirmed = self._confirm_ports or []
        same = len(confirmed) == len(targets) and all(a is b for a, b in zip(confirmed, targets))
        self._hide_release_confirm()
        if not same:
            return  # Selection moved on: never release a different port
        self._do_release()

    def _show_result(self, text: str):
        """Show the result of the last successful release under the list (replaces the success popup)."""
        self.result_label.configure(text=text, text_color="#6FD39A")

    def _release_one(self, pid: int, process_name: str):
        """Release one program (every port it holds). Returns (state, message, commands_tried).

        state is "verified" (the program has stopped), "unverified" (the command ran but the
        program may still be running) or "failed".
        """
        from ..services.port_releaser import PortReleaser

        releaser = PortReleaser()
        success, message, commands_tried = releaser.release(pid, process_name)
        if self.on_command:
            for cmd in commands_tried:  # Shown in the CLI panel and its history
                self.on_command(cmd)
        if not success:
            return "failed", message, commands_tried
        if releaser.verify_release(pid):
            return "verified", message, commands_tried
        return "unverified", message, commands_tried

    def _do_release(self):
        """Release the ports the card was confirmed for, then show one result."""
        from ..components.dialogs import ErrorDialog, WarningDialog

        targets = self._release_targets()
        if not targets:
            return

        # Progress shows in the side panel (no popup)
        if len(targets) == 1:
            port = targets[0]
            progress = (f"Releasing port {port.get('port', '')}...\n"
                        f"Terminating {port.get('process', '')} (PID: {port.get('pid', 0)})")
        else:
            progress = f"Releasing {len(targets)} ports..."
        self.detail_body.configure(text=progress)
        self.winfo_toplevel().update()

        # One release per program: ports held by the same program are released together
        outcomes = []  # (port, state, message, commands_tried)
        for pid, ports in group_targets_by_pid(targets).items():
            state, message, commands = self._release_one(pid, ports[0].get("process", ""))
            outcomes += [(port, state, message, commands) for port in ports]
        self._update_detail_panel()

        if len(targets) == 1:
            self._finish_single_release(*outcomes[0])
            return

        released = [o for o in outcomes if o[1] == "verified"]
        not_released = [o for o in outcomes if o[1] != "verified"]
        self._on_release_complete([o[0] for o in released])
        if not_released:
            # Keep the ports that still need releasing selected, so the user can release them again
            self._select_ports([o[0] for o in not_released])
        if released:
            numbers = ", ".join(str(o[0].get("port", "?")) for o in released)
            self._show_result(f"Released {len(released)} ports: {numbers}. Checked: the programs have stopped.")
        if not_released:
            details = []
            for port, state, message, _ in not_released:
                reason = "may still be running" if state == "unverified" else (message or "failed")
                details.append(f"Port {port.get('port', '?')} ({port.get('process', '')}): {reason}")
            ErrorDialog(
                self.winfo_toplevel(),
                title="Some Ports Not Released",
                message=f"{len(not_released)} of {len(targets)} ports were not released.",
                error_details="\n".join(details),
            )

    def _select_ports(self, ports: List[Dict[str, Any]]):
        """Select the rows of these ports (after a refresh), so they can be acted on again."""
        if self._tree_is_shown():
            keys = {self._port_key(port) for port in ports}
            self.port_tree.select_where(lambda port: self._port_key(port) in keys)
            self._sync_selection()
            return
        indices = indices_of_ports(self.filtered_ports, ports)
        if not indices:
            return
        self.selected_indices = indices
        self.last_selected_index = min(indices)  # The shift-click anchor starts at the first selected row
        for idx in indices:
            if idx in self.row_frames:
                self.row_frames[idx].configure(fg_color="#2196F3")
        self._update_selected_ports_list()
        self._update_selection_count()
        self.release_btn.configure(state="normal")
        self.more_btn.configure(state="normal")
        self.selected_port = self.selected_ports_list[0]

    def _finish_single_release(self, port: Dict[str, Any], state: str, message: str, commands_tried: List[str]):
        """The result of releasing one port: success line, or the same dialogs as before."""
        from ..components.dialogs import ErrorDialog, WarningDialog

        pid = port.get("pid", 0)
        port_num = port.get("port", "")
        process_name = port.get("process", "")

        if state == "verified":
            self._on_release_complete([port])
            self._show_result(
                f"Released port {port_num} ({process_name}, PID {pid}). Checked: the program has stopped.",
            )
        elif state == "unverified":
            WarningDialog(
                self.winfo_toplevel(),
                title="Release Unverified",
                message=f"Port {port_num} release command executed, but verification failed.",
                warning_details=f"Process '{process_name}' (PID: {pid}) may still be running. Try refreshing the port list.",
                on_proceed=lambda: self._on_release_complete([port]),
            )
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
        elif "timeout" in error_lower or "timed out" in error_lower:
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

    def _on_release_complete(self, released: Optional[List[Dict[str, Any]]] = None):
        """Handle cleanup and refresh after a port release or force kill.

        released: the ports that were released. In the flat Treeview view only these are removed from the
        selection (the others stay selected, as the design says). Without it, or in the grid, the whole
        selection is cleared before the refresh, as before.
        """
        in_tree = self._tree_is_shown()
        if in_tree and released is not None:
            gone = {self._port_key(port) for port in released}
            keep = {self._port_key(port) for port in self.port_tree.selected_ports()} - gone
            self.port_tree.select_where(lambda port: self._port_key(port) in keep)
            self._sync_selection()  # the panel and the count follow the remaining selection before the refill
        elif in_tree:
            self.port_tree.clear_selection()
            self._sync_selection()
        else:
            # Clear selection first: the refresh would otherwise restore the old row index,
            # which now points at a different port
            self._clear_selection_highlighting()
            self.selected_port = None
        self.refresh()
        self._hide_release_confirm()
        if in_tree:
            self._sync_selection()
        else:
            self.release_btn.configure(state="disabled")
            self.more_btn.configure(state="disabled")
        # Trigger main window refresh if callback is available
        if self.on_port_released:
            self.on_port_released()

    def _on_force_kill_click(self):
        """Handle force kill button click - shows prominent warning dialog."""
        if not self.selected_port:
            return
        self._hide_release_confirm()  # The release card and Force Kill never show at once

        from ..components.dialogs import ForceKillWarningDialog

        process_name = self.selected_port.get("process", "Unknown")
        port_num = self.selected_port.get("port", 0)
        pid = self.selected_port.get("pid", 0)
        risk_level = self.classifier.classify(self.selected_port)

        # Show prominent force kill warning dialog
        self.force_kill_dialog = ForceKillWarningDialog(
            self.winfo_toplevel(),
            port_num=port_num,
            process_name=process_name,
            pid=pid,
            risk_level=risk_level,
            on_force_kill=self._do_force_kill,
            on_cancel=self._on_dialog_cancel,
        )

    def _do_force_kill(self):
        """Execute force kill after user confirms."""
        if not self.selected_port:
            return

        from ..services.port_releaser import PortReleaser
        from ..components.dialogs import ErrorDialog, SuccessDialog, ProgressDialog

        pid = self.selected_port.get("pid", 0)
        port_num = self.selected_port.get("port", "")
        process_name = self.selected_port.get("process", "")

        # Show progress dialog
        self.progress_dialog = ProgressDialog(
            self.winfo_toplevel(),
            title="Force Kill",
            message=f"Force killing port {port_num}",
        )
        self.progress_dialog.set_status(f"Terminating {process_name} (PID: {pid})")
        self.winfo_toplevel().update()

        # Create releaser and use force_release method
        releaser = PortReleaser()
        success, message, cmd = releaser.force_release(pid)

        # Close progress dialog
        self.progress_dialog.close()

        # Send command to CLI panel
        if self.on_command:
            self.on_command(cmd)

        if success:
            # Post-release verification
            verified = releaser.verify_release(pid)

            if verified:
                SuccessDialog(
                    self.winfo_toplevel(),
                    title="Force Kill Successful",
                    message=f"Port {port_num} has been forcefully released.",
                    details=f"Process '{process_name}' (PID: {pid}) was force killed.",
                    on_close=self._on_release_complete,
                )
            else:
                # Show warning - command succeeded but verification failed
                from ..components.dialogs import WarningDialog
                WarningDialog(
                    self.winfo_toplevel(),
                    title="Force Kill Unverified",
                    message=f"Force kill command executed, but process may still be running.",
                    warning_details=f"Process '{process_name}' (PID: {pid}) may require system restart.",
                    on_proceed=self._on_release_complete,
                )
        else:
            # Show error
            ErrorDialog(
                self.winfo_toplevel(),
                title="Force Kill Failed",
                message=f"Failed to force kill port {port_num}.",
                error_details=f"Error: {message}\n\nYou may need to run as Administrator.",
            )

    def _on_search_change(self, *args):
        """Handle search text change."""
        self._apply_filters()

    def _on_filter_change(self, *args):
        """Handle filter change."""
        self._apply_filters()
        if self._tree_is_shown():  # so the arrow keys reach the table after a filter is picked
            self.port_tree.tree.focus_set()

    def _clear_filters(self):
        """Clear all filters."""
        self.search_var.set("")
        self.protocol_var.set(SECONDARY_FILTER_DEFAULTS["protocol"])
        self.interface_var.set(SECONDARY_FILTER_DEFAULTS["interface"])
        self.time_filter_var.set(SECONDARY_FILTER_DEFAULTS["time"])
        self.category_var.set(SECONDARY_FILTER_DEFAULTS["category"])
        self.favorites_filter_var.set(SECONDARY_FILTER_DEFAULTS["favorites"])
        self.owner_filter_var.set(OWNER_FILTERS[0])
        self._apply_filters()

    def _toggle_more_filters(self):
        """Show or hide the row of secondary filters (behind the Filters button)."""
        self.more_filters_open = not self.more_filters_open
        if self.more_filters_open:
            self.more_filters_frame.grid()
        else:
            self.more_filters_frame.grid_remove()
        self._update_more_filters_button()

    def _update_more_filters_button(self):
        """Label the Filters button with how many hidden filters are set, so none hides silently."""
        set_count = count_set_secondary_filters({
            "protocol": self.protocol_var.get(),
            "interface": self.interface_var.get(),
            "time": self.time_filter_var.get(),
            "category": self.category_var.get(),
            "favorites": self.favorites_filter_var.get(),
        })
        label = "Hide filters" if self.more_filters_open else "Filters"
        if set_count:
            label += f" ({set_count})"
        self.more_filters_btn.configure(text=label)

    def _reset_more_filters(self):
        """Set only the secondary filters back to their defaults; search, Owner and Risk stay as they are."""
        self.protocol_var.set(SECONDARY_FILTER_DEFAULTS["protocol"])
        self.interface_var.set(SECONDARY_FILTER_DEFAULTS["interface"])
        self.time_filter_var.set(SECONDARY_FILTER_DEFAULTS["time"])
        self.category_var.set(SECONDARY_FILTER_DEFAULTS["category"])
        self.favorites_filter_var.set(SECONDARY_FILTER_DEFAULTS["favorites"])
        self._apply_filters()

    def select_port(self, port_num: int, pid: int):
        """Programmatically select a port by port number and PID.

        Preserves the current search filter (e.g. port number filter from
        dashboard alerts) while clearing other filters so the port is visible.

        Args:
            port_num: Port number to select
            pid: Process ID to match
        """
        self.protocol_var.set(SECONDARY_FILTER_DEFAULTS["protocol"])
        self.interface_var.set(SECONDARY_FILTER_DEFAULTS["interface"])
        self.time_filter_var.set(SECONDARY_FILTER_DEFAULTS["time"])
        self.category_var.set(SECONDARY_FILTER_DEFAULTS["category"])
        self.favorites_filter_var.set(SECONDARY_FILTER_DEFAULTS["favorites"])
        self.risk_level_var.set("All Risks")
        self.owner_filter_var.set(OWNER_FILTERS[0])
        self._apply_filters()

        if self._tree_is_shown():
            match = next((port for port in self.filtered_ports
                          if port.get("port") == port_num and port.get("pid") == pid), None)
            if match is not None:
                key = self._port_key(match)
                self.port_tree.select_where(lambda port: self._port_key(port) == key)
                self._sync_selection()
                self.port_tree.show_selection()
            return

        for i, port in enumerate(self.filtered_ports):
            if port.get("port") == port_num and port.get("pid") == pid:
                self._clear_selection_highlighting()
                self.selected_indices = {i}
                self.last_selected_index = i

                if i in self.row_frames:
                    self.row_frames[i].configure(fg_color="#2196F3")

                self._update_selected_ports_list()
                self._update_selection_count()
                self.selected_port = port
                self.selected_row_frame = self.row_frames.get(i)
                self.release_btn.configure(state="normal")
                self.more_btn.configure(state="normal")
                break

    def _on_search_resize_enter(self, event):
        """Handle mouse entering search resize handle."""
        self.search_resize_handle.configure(text_color="#CCCCCC")
        # Change cursor to resize cursor
        try:
            self.search_resize_handle.configure(cursor="sb_h_double_arrow")
        except:
            pass

    def _on_search_resize_leave(self, event):
        """Handle mouse leaving search resize handle."""
        if not self.is_resizing:
            self.search_resize_handle.configure(text_color="#888888")
            try:
                self.search_resize_handle.configure(cursor="arrow")
            except:
                pass

    def _on_resize_start(self, event):
        """Handle start of resize drag."""
        self.is_resizing = True
        self.resize_start_x = event.x_root
        self.search_resize_handle.configure(text_color="#FFFFFF")

    def _on_resize_motion(self, event):
        """Handle resize drag motion."""
        if not self.is_resizing:
            return

        # Calculate the change in width
        delta = event.x_root - self.resize_start_x
        new_width = self.search_bar_width + delta

        # Constrain width to min/max bounds
        if new_width < self.min_search_bar_width:
            new_width = self.min_search_bar_width
        elif new_width > self.max_search_bar_width:
            new_width = self.max_search_bar_width

        # Update the search bar width
        if new_width != self.search_bar_width:
            self.search_bar_width = new_width
            self.search_entry.configure(width=new_width)
            self.resize_start_x = event.x_root

    def _on_resize_end(self, event):
        """Handle end of resize drag."""
        self.is_resizing = False
        self.search_resize_handle.configure(text_color="#888888")

    def _copy_to_clipboard(self, text: str):
        """Copy text to clipboard.

        Args:
            text: Text to copy to clipboard
        """
        try:
            self.clipboard_clear()
            self.clipboard_append(text)
            # Show brief feedback by updating window title temporarily
            root = self.winfo_toplevel()
            original_title = root.title()
            root.title(f"✓ Copied: {text[:30]}...")
            root.after(1500, lambda: root.title(original_title))
        except Exception:
            pass

    def _copy_selected_ports(self):
        """Copy all selected port numbers to clipboard."""
        port_numbers = []
        for idx in sorted(self.selected_indices):
            if 0 <= idx < len(self.filtered_ports):
                port_numbers.append(str(self.filtered_ports[idx].get("port", "")))

        if port_numbers:
            text = ", ".join(port_numbers)
            self._copy_to_clipboard(text)

    def _filter_by_process(self, process_name: str):
        """Filter the port list to show only ports for a specific process.

        Args:
            process_name: Name of the process to filter by
        """
        self.search_var.set(process_name)
        self._apply_filters()

        # Send filter command to CLI panel
        if self.on_command:
            from ..utils.platform import get_platform
            if get_platform() == "windows":
                cmd = f'netstat -ano | findstr "{process_name}"'
            else:
                cmd = f'netstat -tlnp | grep "{process_name}"'
            self.on_command(cmd)

    def _filter_by_risk_level(self, risk_level: str):
        """Filter the port list to show only ports for a specific risk level.

        Args:
            risk_level: Risk level to filter by ("safe", "caution", "critical")
        """
        # Capitalize the risk level for the menu value
        risk_level_display = risk_level.capitalize()
        self.risk_level_var.set(risk_level_display)
        self._apply_filters()

        # Send filter command to CLI panel
        if self.on_command:
            self.on_command(f"# Filtered by risk level: {risk_level_display}")

    def _show_process_details(self, port: Dict[str, Any]):
        """Show detailed information about a process.

        Args:
            port: Port dictionary containing process info
        """
        from ..components.dialogs import ProcessDetailsDialog

        pid = port.get("pid", 0)
        process_name = port.get("process", "Unknown")
        process_path = port.get("process_path", "")

        # Get additional process info using psutil
        import psutil
        process_info = {
            "name": process_name,
            "pid": pid,
            "path": process_path,
        }

        try:
            if pid:
                proc = psutil.Process(pid)
                process_info["username"] = proc.username()
                process_info["create_time"] = proc.create_time()
                process_info["status"] = proc.status()
                process_info["memory_percent"] = proc.memory_percent()
                process_info["cpu_percent"] = proc.cpu_percent(interval=0.1)
                process_info["num_threads"] = proc.num_threads()

                # Get memory info in MB
                try:
                    mem_info = proc.memory_info()
                    process_info["memory_rss_mb"] = mem_info.rss / (1024 * 1024)
                    process_info["memory_vms_mb"] = mem_info.vms / (1024 * 1024)
                except Exception:
                    pass

                # Get command line arguments
                try:
                    cmdline = proc.cmdline()
                    process_info["cmdline"] = " ".join(cmdline) if cmdline else ""
                except Exception:
                    pass

                # Get parent process info
                try:
                    parent = proc.parent()
                    if parent:
                        process_info["parent_name"] = parent.name()
                        process_info["parent_pid"] = parent.pid
                except Exception:
                    pass

                # Count how many ports this process is using
                port_count = sum(
                    1 for p in self.filtered_ports if p.get("pid") == pid
                )
                process_info["port_count"] = port_count
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass

        # Add Windows service names
        service_names = port.get("service_names", [])
        if service_names:
            process_info["windows_services"] = ", ".join(service_names)

        # Send ps command to CLI panel
        if self.on_command:
            from ..utils.platform import get_platform
            if get_platform() == "windows":
                if service_names:
                    cmd = f'tasklist /svc /fi "PID eq {pid}"'
                else:
                    cmd = f'tasklist /FI "PID eq {pid}" /V'
            else:
                cmd = f"ps -p {pid} -o pid,user,%cpu,%mem,command"
            self.on_command(cmd)

        ProcessDetailsDialog(
            self.winfo_toplevel(),
            process_info=process_info,
            on_refresh=lambda: self._show_process_details(port),
        )

    def _get_category_options(self) -> List[str]:
        """Get list of category names for the dropdown.

        Returns:
            List of category names starting with 'All Categories'
        """
        options = [SECONDARY_FILTER_DEFAULTS["category"]]
        if self.custom_categories:
            for cat in self.custom_categories.get_all_categories():
                options.append(cat.name)
        return options

    def _refresh_category_dropdown(self):
        """Refresh the category dropdown with current categories."""
        options = self._get_category_options()
        self.category_menu.configure(values=options)

        # Reset to "All Categories" if current selection is no longer valid
        current = self.category_var.get()
        if current not in options:
            self.category_var.set(SECONDARY_FILTER_DEFAULTS["category"])

    def _on_manage_categories(self):
        """Open the category management dialog."""
        if not self.custom_categories:
            return

        from ..components.dialogs import CategoryManagementDialog

        CategoryManagementDialog(
            self.winfo_toplevel(),
            categories_service=self.custom_categories,
            on_categories_changed=self._on_categories_changed,
        )

    def _on_categories_changed(self):
        """Handle changes to custom categories."""
        self._refresh_category_dropdown()
        self._apply_filters()
