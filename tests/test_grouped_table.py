"""The grouped view on the table: program rows open and close, select, and have their own right-click menu.

Uses the same hidden list view and fake scanner as test_port_list_tree.py.
"""

import time

from tests.test_port_list_tree import _numbers, _reset, view  # noqa: F401  (fixtures)
from src.views import port_list


class FakeEvent:
    x_root = 10
    y_root = 10


class RecordingMenu:
    """Stands in for the rounded menu: records the labels it was given."""

    created = []

    def __init__(self, parent):
        self.labels = []
        RecordingMenu.created.append(self)

    def add_command(self, label="", command=None, **_options):
        self.labels.append(label)

    def add_separator(self, **_options):
        pass

    def tk_popup(self, x, y):
        pass

    def grab_release(self):
        pass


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


def test_right_click_on_a_program_row_offers_select_and_expand(view, monkeypatch):
    _grouped(view)
    view.expanded_groups.clear()
    RecordingMenu.created = []
    monkeypatch.setattr(port_list, "make_menu", lambda parent: RecordingMenu(parent))
    view._on_program_right_click(FakeEvent(), "httpd.exe")
    menu = RecordingMenu.created[-1]
    assert menu.labels == ["Select all in 'httpd.exe'", "Expand"]


def test_right_click_on_an_open_program_row_offers_collapse(view, monkeypatch):
    _grouped(view)
    view.expanded_groups.clear()
    view.expanded_groups.add("httpd.exe")
    RecordingMenu.created = []
    monkeypatch.setattr(port_list, "make_menu", lambda parent: RecordingMenu(parent))
    view._on_program_right_click(FakeEvent(), "httpd.exe")
    assert RecordingMenu.created[-1].labels == ["Select all in 'httpd.exe'", "Collapse"]
    view.expanded_groups.clear()
