"""Tests for the Treeview port table (step 1b): row building, filling, sorting, tags and selection.

Each test makes a hidden Tk window; nothing is shown on screen.
"""

import tkinter as tk

import pytest

from src.services.port_rows import TAG_CAUTION, TAG_CRITICAL, TAG_SAFE, build_row
from src.views.port_tree import COLUMNS, PortTree

NOW = 1_000_000.0


@pytest.fixture
def root(tk_root):
    """A fresh frame inside the shared hidden window, removed after each test."""
    frame = tk.Frame(tk_root)
    yield frame
    frame.destroy()


def _port(number, protocol="TCP", process="app.exe", pid=100, create=NOW - 3600, favorite=False, **extra):
    return {"port": number, "protocol": protocol, "process": process, "pid": pid,
            "process_create_time": create, **extra}


def _row(port, risk="safe", owner="App A (app)", favorite=False):
    return build_row(port, risk=risk, owner_text=owner, is_favorite=favorite, now=NOW)


# --- build_row -----------------------------------------------------------

def test_build_row_fills_every_cell_text():
    row = build_row(
        _port(3306, pid=42, create=NOW - 2 * 3600 - 5 * 60, connection_count=3, established_count=2),
        risk="caution", owner_text="MySQL (app)", is_favorite=True, now=NOW,
    )
    assert row.values == {
        "star": "★",
        "port": "3306",
        "protocol": "TCP",
        "process": "app.exe",
        "owner": "MySQL (app)",
        "pid": "42",
        "age": "2h 5m",
        "connections": "3 (2)",
        "status": "Caution",
    }
    assert row.risk == "caution"
    assert row.is_favorite is True


def test_build_row_status_shows_conflict_over_risk():
    row = build_row(_port(80), risk="safe", owner_text="", is_favorite=False, now=NOW, conflict="conflict")
    assert row.values["status"] == "! Conflict [Safe]"


# --- columns and widths --------------------------------------------------

def test_table_has_the_nine_columns_in_order(root):
    table = PortTree(root)
    assert list(table.tree["columns"]) == [key for key, _, _ in COLUMNS]
    assert [key for key, _, _ in COLUMNS][0] == "star"
    assert [key for key, _, _ in COLUMNS][-1] == "status"


def test_columns_start_at_their_minimum_width(root):
    table = PortTree(root)
    for key, _, minwidth in COLUMNS:
        assert int(table.tree.column(key, "width")) == minwidth


def test_selectmode_is_extended(root):
    assert str(PortTree(root).tree.cget("selectmode")) == "extended"


# --- filling -------------------------------------------------------------

def test_fill_puts_one_row_per_port(root):
    table = PortTree(root)
    table.fill([_row(_port(80)), _row(_port(443))])
    assert table.row_count() == 2
    assert len(table.tree.get_children()) == 2


def test_fill_puts_favourites_first_with_no_sort_chosen(root):
    table = PortTree(root)
    table.fill([_row(_port(22)), _row(_port(9000)), _row(_port(80))], favorites=[9000])
    assert [p["port"] for p in table.visible_ports()] == [9000, 22, 80]


def test_each_row_has_its_risk_tag(root):
    table = PortTree(root)
    table.fill([_row(_port(22), risk="safe"), _row(_port(3306), risk="caution"), _row(_port(445), risk="critical")])
    tags = [table.tree.item(item, "tags")[0] for item in table.tree.get_children()]
    # no sort chosen: rows are in port order (22, 445, 3306)
    assert tags == [TAG_SAFE, TAG_CRITICAL, TAG_CAUTION]


def test_cell_values_match_the_row(root):
    table = PortTree(root)
    row = _row(_port(22, pid=7))
    table.fill([row])
    item = table.tree.get_children()[0]
    values = table.tree.item(item, "values")
    assert values[1] == "22"
    assert values[5] == "7"


# --- sorting by header ---------------------------------------------------

def test_header_click_sorts_ascending_then_descending(root):
    table = PortTree(root)
    table.fill([_row(_port(443)), _row(_port(22)), _row(_port(80))])
    table.sort_by("port")
    assert [p["port"] for p in table.visible_ports()] == [22, 80, 443]
    table.sort_by("port")
    assert [p["port"] for p in table.visible_ports()] == [443, 80, 22]


def test_sort_keeps_favourites_first(root):
    table = PortTree(root)
    table.fill([_row(_port(22)), _row(_port(9000)), _row(_port(80))], favorites=[9000])
    table.sort_by("port")
    assert table.visible_ports()[0]["port"] == 9000


def test_descending_sort_keeps_favourites_first(root):
    # DECIDED BY THE USER: favourites always stay at the top, in both directions (the old docstring said so).
    # The direction applies to the column part only.
    table = PortTree(root)
    table.fill([_row(_port(22)), _row(_port(9000)), _row(_port(80))], favorites=[9000])
    table.sort_by("port")
    table.sort_by("port")
    assert [p["port"] for p in table.visible_ports()] == [9000, 80, 22]


def test_heading_shows_the_sort_arrow(root):
    table = PortTree(root)
    table.fill([_row(_port(22))])
    table.sort_by("port")
    assert table.tree.heading("port", "text").endswith("▲")
    table.sort_by("port")
    assert table.tree.heading("port", "text").endswith("▼")
    assert table.tree.heading("process", "text") == "Process"


def test_star_column_is_not_sorted(root):
    table = PortTree(root)
    table.fill([_row(_port(443)), _row(_port(22))])
    before = [p["port"] for p in table.visible_ports()]
    table.sort_by("star")
    assert [p["port"] for p in table.visible_ports()] == before


def test_risk_column_sorts_safe_then_caution_then_critical(root):
    table = PortTree(root)
    table.fill([_row(_port(445), risk="critical"), _row(_port(22), risk="safe"), _row(_port(3306), risk="caution")])
    table.sort_by("status")
    assert [p["port"] for p in table.visible_ports()] == [22, 3306, 445]


# --- selection ----------------------------------------------------------

def test_selected_ports_returns_the_selected_rows(root):
    table = PortTree(root)
    table.fill([_row(_port(22)), _row(_port(80)), _row(_port(443))])
    items = table.tree.get_children()
    table.tree.selection_set([items[1], items[2]])
    assert [p["port"] for p in table.selected_ports()] == [80, 443]


def test_selection_follows_the_sorted_order(root):
    table = PortTree(root)
    table.fill([_row(_port(443)), _row(_port(22))])
    table.sort_by("port")
    table.tree.selection_set(table.tree.get_children()[0])
    assert [p["port"] for p in table.selected_ports()] == [22]


def test_nothing_selected_gives_empty_list(root):
    table = PortTree(root)
    table.fill([_row(_port(22))])
    assert table.selected_ports() == []


def test_select_where_selects_only_matching_ports(root):
    table = PortTree(root)
    table.fill([_row(_port(22, pid=1)), _row(_port(80, pid=2)), _row(_port(443, pid=3))])
    count = table.select_where(lambda port: port["pid"] in (1, 3))
    assert count == 2
    assert [p["port"] for p in table.selected_ports()] == [22, 443]


def test_clear_selection_empties_the_selection(root):
    table = PortTree(root)
    table.fill([_row(_port(22)), _row(_port(80))])
    table.select_where(lambda port: True)
    table.clear_selection()
    assert table.selected_ports() == []
