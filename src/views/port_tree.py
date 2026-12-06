"""
Port Tree - The port table as one native Tkinter table (ttk.Treeview). Shows rows; no scanning, no release.

Step 1b of the Treeview plan: this module is built beside the old grid and is not yet used by the app
(see USE_TREEVIEW in port_list.py). Sorting uses the rules in services/port_rows.py.
"""

import tkinter as tk
from tkinter import ttk
from typing import Dict, List, Optional, Sequence, Tuple

from tkinter import font as tkfont

from ..services.port_rows import TreeRow, fit_text, risk_tag, sort_rows
from .port_list_style import TABLE_STYLE, apply_table_style, tag_colors

# (column key, heading text, minimum width in px). Same columns and order as the old list.
COLUMNS = (
    ("star", "", 30),
    ("port", "Port", 50),
    ("protocol", "Type", 45),
    ("process", "Process", 130),
    ("owner", "Owner", 160),
    ("pid", "PID", 45),
    ("age", "Age", 45),
    ("connections", "Connections", 75),
    ("status", "Safe to release?", 115),
)

# Header key -> the data column the sort rules use (None: the star column is not sortable)
SORT_COLUMN: Dict[str, Optional[str]] = {
    "star": None,
    "port": "port",
    "protocol": "protocol",
    "process": "process",
    "owner": "_owner",
    "pid": "pid",
    "age": "process_create_time",
    "connections": "connection_count",
    "status": "_risk",
}

COLUMN_KEYS = tuple(key for key, _, _ in COLUMNS)

CELL_PADDING = 12  # pixels kept free in each cell, so the text does not touch the divider
FIT_CACHE_LIMIT = 20000  # cut texts kept in memory; cleared when this many are stored

_ARROWS = {True: " ▲", False: " ▼"}


class PortTree(ttk.Frame):
    """A table of ports: one row per port, sortable by header click, with the selected ports readable."""

    def __init__(self, master: tk.Misc, mode: str = "light"):
        super().__init__(master)
        keys = [key for key, _, _ in COLUMNS]
        self.tree = ttk.Treeview(self, columns=keys, show="headings", selectmode="extended", style=TABLE_STYLE)
        for key, heading, minwidth in COLUMNS:
            self.tree.heading(key, text=heading, command=lambda k=key: self.sort_by(k))
            self.tree.column(key, width=minwidth, minwidth=minwidth, stretch=False, anchor="w")
        self.apply_mode(mode)

        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview, style="Port.Vertical.TScrollbar")
        hsb = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview, style="Port.Horizontal.TScrollbar")
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.tree.bind("<ButtonRelease-1>", self._on_release, add="+")  # a column may have been dragged
        self._widths = self._current_widths()
        self._font = tkfont.nametofont("TkDefaultFont")
        self._fit_cache: dict = {}
        self._rows: List[TreeRow] = []
        self._favorites = frozenset()
        self._sort_key: Optional[str] = None
        self._ascending = True

    def apply_mode(self, mode: str) -> None:
        """Colour the table for "light" or "dark": cells, risk tags, headings, selection and scrollbars."""
        apply_table_style(ttk.Style(self), mode)
        for tag, options in tag_colors(mode).items():
            self.tree.tag_configure(tag, **options)

    # --- filling and sorting -------------------------------------------------

    def fill(self, rows: Sequence[TreeRow], favorites: Sequence[int] = ()) -> None:
        """Replace all rows, keep the current sort, and show them."""
        self._rows = list(rows)
        self._favorites = frozenset(favorites)
        self._sort_rows()
        self._show()

    def sort_by(self, key: str) -> None:
        """Sort by a header: a new header sorts ascending; the same header again reverses."""
        if key == self._sort_key:
            self._ascending = not self._ascending
        else:
            self._sort_key = key
            self._ascending = True
        self._sort_rows()
        self._show()

    def _sort_rows(self) -> None:
        data_column = SORT_COLUMN.get(self._sort_key) if self._sort_key else None
        ascending = self._ascending if self._sort_key else True
        self._rows = sort_rows(self._rows, data_column, self._favorites, ascending)

    def _show(self) -> None:
        tree = self.tree
        tree.delete(*tree.get_children())
        for key, heading, _ in COLUMNS:
            arrow = _ARROWS[self._ascending] if key == self._sort_key else ""
            tree.heading(key, text=heading + arrow)
        keys = [key for key, _, _ in COLUMNS]
        for index, row in enumerate(self._rows):
            tree.insert("", "end", iid=str(index),
                        values=[self._cell_text(key, row.values[key]) for key in keys],
                        tags=(risk_tag(row.risk),))

    def _cell_text(self, key: str, text: str) -> str:
        """The text as it fits its column now: cut with "…" when the column is too narrow for it.
        Each distinct text is measured once per column width (measuring is the slow part of a refill)."""
        room = self.tree.column(key, option="width") - CELL_PADDING
        cache_key = (key, room, text)
        if cache_key not in self._fit_cache:
            if len(self._fit_cache) > FIT_CACHE_LIMIT:
                self._fit_cache.clear()
            self._fit_cache[cache_key] = fit_text(text, room, self._font.measure)
        return self._fit_cache[cache_key]

    def _current_widths(self) -> tuple:
        return tuple(self.tree.column(key, option="width") for key, _, _ in COLUMNS)

    def _on_release(self, event=None) -> None:
        """After a mouse release: if a column was dragged, cut the texts again. Selection is kept."""
        if self._current_widths() != self._widths:
            self._widths = self._current_widths()
            self.refit()

    def refit(self) -> None:
        """Cut or restore every cell text for the current column widths, without refilling (selection kept)."""
        keys = [key for key, _, _ in COLUMNS]
        for iid in self.tree.get_children():
            row = self._rows[int(iid)]
            self.tree.item(iid, values=[self._cell_text(key, row.values[key]) for key in keys])

    # --- reading -------------------------------------------------------------

    def row_count(self) -> int:
        return len(self._rows)

    def visible_ports(self) -> List[dict]:
        """The port dicts in the order shown."""
        return [row.port for row in self._rows]

    def selected_ports(self) -> List[dict]:
        """The port dicts of the selected rows, in the order shown."""
        return [self._rows[int(iid)].port for iid in self.tree.selection()]

    def select_where(self, predicate, add: bool = False) -> int:
        """Select the rows whose port matches predicate. Replaces the selection, or adds to it when add is True.
        Returns how many rows matched."""
        matched = [str(index) for index, row in enumerate(self._rows) if predicate(row.port)]
        items = list(dict.fromkeys(list(self.tree.selection()) + matched)) if add else matched
        self.tree.selection_set(items)
        return len(matched)

    def deselect_where(self, predicate) -> None:
        """Remove the rows whose port matches predicate from the selection; the others stay selected."""
        keep = [iid for iid in self.tree.selection() if not predicate(self._rows[int(iid)].port)]
        self.tree.selection_set(keep)

    def clear_selection(self) -> None:
        self.tree.selection_set([])

    def show_selection(self) -> None:
        """After a programmatic selection: focus the first selected row and scroll so it is visible."""
        selected = self.tree.selection()
        if selected:
            self.tree.focus(selected[0])
            self.tree.see(selected[0])

    def reveal(self) -> None:
        """After a keyboard move: scroll so the focused row is visible, if it is selected.
        Does nothing after a refill, when no row has focus."""
        focus = self.tree.focus()
        if focus and focus in self.tree.selection():
            self.tree.see(focus)

    def cell_at(self, x: int, y: int) -> Optional[Tuple[dict, str]]:
        """The port and column key of the table cell at (x, y); None on a heading or in empty space."""
        if self.tree.identify_region(x, y) != "cell":
            return None
        iid = self.tree.identify_row(y)
        column = self.tree.identify_column(x)  # "#1", "#2", ... in display order
        if not iid or not column:
            return None
        return self._rows[int(iid)].port, COLUMN_KEYS[int(column[1:]) - 1]

    def set_column_width(self, key: str, width: int) -> None:
        self.tree.column(key, width=width)
