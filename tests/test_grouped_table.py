"""The grouped view on the table: program rows open and close, select, and have their own right-click menu.

Uses the same hidden list view and fake scanner as test_port_list_tree.py.
"""

import time

from tests.test_port_list_tree import _numbers, _reset, _select_port, view  # noqa: F401  (fixtures)
from src.views import port_list


class FakeEvent:
    x_root = 10
    y_root = 10


def _capture_menu(monkeypatch):
    """Replace the shared popup with a recorder; returns the list that receives each menu's entries."""
    shown = []
    monkeypatch.setattr(port_list, "popup_menu", lambda parent, entries, x, y: shown.append(entries))
    return shown


def _labels(entries):
    return [entry[0] for entry in entries if entry is not None]


def _grouped(view):
    view._on_view_mode_change("Grouped")
    view.update()


def test_one_click_on_a_program_row_opens_it(view):
    _grouped(view)
    view.expanded_groups.clear()
    view._last_program_click = None
    view._on_program_click("httpd.exe")
    assert "httpd.exe" in view.expanded_groups
    assert view.port_tree.visible_ports()  # ports are still listed


def test_second_click_within_half_a_second_selects_all_the_program_ports(view):
    _grouped(view)
    view.expanded_groups.clear()
    view._last_program_click = None
    view._on_program_click("httpd.exe")  # opens
    view._on_program_click("httpd.exe")  # double-click: undoes the open and selects
    assert "httpd.exe" not in view.expanded_groups
    assert _numbers(view) == [80, 443]
    assert view.release_btn.cget("state") == "normal"


def test_a_click_after_the_double_click_window_only_toggles(view):
    _grouped(view)
    view.expanded_groups.clear()
    view._last_program_click = None
    view._on_program_click("httpd.exe")
    time.sleep(port_list.PROGRAM_DOUBLE_CLICK_S + 0.1)
    view._on_program_click("httpd.exe")  # too late for a double-click: closes it again
    assert "httpd.exe" not in view.expanded_groups
    assert _numbers(view) == []


def test_program_rows_are_never_selected(view):
    _grouped(view)
    view.port_tree.tree.selection_set([iid for iid in view.port_tree.tree.get_children()
                                       if view.port_tree.is_group(iid)])
    view.update()
    assert view.port_tree.selected_ports() == []


def test_expand_button_says_collapse_all_only_when_every_group_is_open(view):
    _grouped(view)
    view.expanded_groups.clear()
    view._update_expand_button_text()
    assert view.expand_collapse_btn.cget("text") == "Expand All"
    view.expanded_groups.update(view.process_groups.keys())
    view._update_expand_button_text()
    assert view.expand_collapse_btn.cget("text") == "Collapse All"
    view.expanded_groups.clear()


def test_right_click_on_a_program_row_offers_expand_and_the_flat_selection_items(view, monkeypatch):
    _grouped(view)
    view.expanded_groups.clear()
    view.port_tree.clear_selection()
    shown = _capture_menu(monkeypatch)
    view._on_program_right_click(FakeEvent(), "httpd.exe")
    assert _labels(shown[-1]) == ["Expand", "Select All Ports for 'httpd.exe' (2)", "Select All (Ctrl+A)"]


def test_right_click_on_an_open_program_row_offers_collapse(view, monkeypatch):
    _grouped(view)
    view.expanded_groups.clear()
    view.expanded_groups.add("httpd.exe")
    shown = _capture_menu(monkeypatch)
    view._on_program_right_click(FakeEvent(), "httpd.exe")
    assert _labels(shown[-1])[0] == "Collapse"
    view.expanded_groups.clear()


def test_program_menu_adds_deselect_once_some_of_its_ports_are_selected(view, monkeypatch):
    view._on_view_mode_change("Flat")
    _select_port(view, 80)
    shown = _capture_menu(monkeypatch)
    view._on_program_right_click(FakeEvent(), "httpd.exe")
    labels = _labels(shown[-1])
    assert "Deselect All Ports for 'httpd.exe'" in labels
    assert "Clear Selection" in labels


def test_flat_row_menu_offers_the_same_selection_items_as_the_program_menu(view, monkeypatch):
    view._on_view_mode_change("Flat")
    view.port_tree.clear_selection()
    view._sync_selection()
    shown = _capture_menu(monkeypatch)
    row = view.filtered_ports[1]  # an httpd.exe port
    view._on_row_right_click(FakeEvent(), 1, row)
    labels = _labels(shown[-1])
    assert "Select All Ports for 'httpd.exe' (2)" in labels
    assert "Select All (Ctrl+A)" in labels
    assert "Clear Selection" in labels
