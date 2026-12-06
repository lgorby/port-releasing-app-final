"""Tests for the flat port list on the Treeview (step 1c, USE_TREEVIEW on).

Builds the real list view with a fake scanner and a hidden window (no real scan, nothing shown on screen).
"""

import pytest

from src.services.classifier import PortClassifier
from src.views import port_list


def _ports():
    return [
        {"port": 22, "protocol": "TCP", "process": "sshd.exe", "pid": 101, "owner": None,
         "process_create_time": 0, "connection_count": 1},
        {"port": 80, "protocol": "TCP", "process": "httpd.exe", "pid": 102, "owner": None,
         "process_create_time": 0, "connection_count": 1},
        {"port": 443, "protocol": "TCP", "process": "httpd.exe", "pid": 102, "owner": None,
         "process_create_time": 0, "connection_count": 2},
    ]


class FakeScanner:
    def __init__(self, ports):
        self.ports = ports

    def scan_with_error(self):
        return [dict(p) for p in self.ports], None

    def get_network_interfaces(self):
        return []


@pytest.fixture(scope="module")
def view(tk_root):
    """A flat list view with the Treeview switched on, in the shared hidden window."""
    original = port_list.USE_TREEVIEW
    port_list.USE_TREEVIEW = True
    scanner = FakeScanner(_ports())
    list_view = port_list.PortListView(
        tk_root,
        port_scanner=scanner,
        classifier=PortClassifier(),
    )
    list_view.refresh()
    tk_root.update()
    yield list_view
    list_view.destroy()
    port_list.USE_TREEVIEW = original


@pytest.fixture(autouse=True)
def _reset(view):
    """Each test starts with no selection, the flat view, and the full port list."""
    view.is_grouped_view = False
    view._on_view_mode_change("Flat")
    view._clear_filters()
    view.port_scanner.ports = _ports()
    view.refresh()
    view.port_tree.clear_selection()
    view.port_tree.tree.update()
    yield


def shown(widget):
    """True when the widget is placed in the layout (works in a hidden window)."""
    outer = getattr(widget, "_parent_frame", widget)  # CTkScrollableFrame is placed through its outer frame
    return outer.winfo_manager() == "grid"


def _select_port(view, number):
    items = [item for item in view.port_tree.tree.get_children()
             if view.port_tree.visible_ports()[int(item)]["port"] == number]
    view.port_tree.tree.selection_set(items)
    view.update()


def test_flat_view_shows_the_tree_with_one_row_per_port(view):
    assert shown(view.port_tree)
    assert not shown(view.list_frame)
    assert view.port_tree.row_count() == 3


def test_click_selects_the_row_and_fills_the_side_panel(view):
    _select_port(view, 80)
    assert [p["port"] for p in view.selected_ports_list] == [80]
    assert view.selected_port["port"] == 80
    assert view.release_btn.cget("state") == "normal"
    assert "(1 selected)" in view.count_label.cget("text")


def test_clearing_the_selection_disables_release_and_empties_the_panel(view):
    _select_port(view, 80)
    view.port_tree.clear_selection()
    view._sync_selection()
    assert view.selected_ports_list == []
    assert view.selected_port is None
    assert view.release_btn.cget("state") == "disabled"


def test_refresh_restores_the_selection_by_port_pid_protocol(view):
    _select_port(view, 443)
    view.refresh()
    assert [p["port"] for p in view.selected_ports_list] == [443]
    assert view.selected_port["port"] == 443


def _select_ports(view, numbers):
    items = [item for item in view.port_tree.tree.get_children()
             if view.port_tree.visible_ports()[int(item)]["port"] in numbers]
    view.port_tree.tree.selection_set(items)
    view.update()


def test_release_removes_released_port_from_selection_before_refill(view):
    # Design (section 3a): only the released port's key leaves the selection; the other selected ports stay.
    _select_ports(view, [22, 80, 443])
    view.port_scanner.ports = [p for p in _ports() if p["port"] != 22]
    view._on_release_complete([view.port_tree.visible_ports()[0]])  # the released port: 22
    assert sorted(p["port"] for p in view.selected_ports_list) == [80, 443]
    assert "(2 selected)" in view.count_label.cget("text")
    assert view.selected_port["port"] in (80, 443)
    assert view.release_btn.cget("state") == "normal"
    assert all(p["port"] != 22 for p in view.filtered_ports)


def test_side_panel_after_release_shows_remaining_port_or_nothing(view):
    # Releasing the only selected port leaves the panel empty
    _select_ports(view, [22])
    view.port_scanner.ports = [p for p in _ports() if p["port"] != 22]
    released = [p for p in view.port_tree.visible_ports() if p["port"] == 22]
    view._on_release_complete(released)
    assert view.selected_port is None
    assert view.port_tree.selected_ports() == []
    assert view.release_btn.cget("state") == "disabled"


def test_grouped_view_with_flag_on_still_uses_the_old_grid(view):
    view._on_view_mode_change("Grouped")
    view.update()
    assert not shown(view.port_tree)
    assert shown(view.list_frame)
    view._on_view_mode_change("Flat")
    view.update()
    assert shown(view.port_tree)


def _numbers(view):
    return sorted(p["port"] for p in view.selected_ports_list)


def test_ctrl_a_selects_every_visible_port(view):
    view._on_select_all()
    assert _numbers(view) == [22, 80, 443]
    assert view.port_tree.selected_ports() and view.release_btn.cget("state") == "normal"


def test_select_by_process_adds_ports_and_deselect_removes_them(view):
    _select_port(view, 22)
    view._select_ports_for_process("httpd.exe")
    assert _numbers(view) == [22, 80, 443]
    view._deselect_ports_for_process("httpd.exe")
    assert _numbers(view) == [22]


def test_clear_selection_empties_the_panel_and_disables_release(view):
    _select_port(view, 80)
    view._clear_all_selection()
    assert view.selected_port is None
    assert view.selected_ports_list == []
    assert view.release_btn.cget("state") == "disabled"


def test_resolve_from_dashboard_selects_the_port(view):
    view.select_port(443, 102)
    assert _numbers(view) == [443]
    assert view.selected_port["port"] == 443
    assert [p["port"] for p in view.port_tree.selected_ports()] == [443]


def test_dashboard_risk_card_filters_table(view):
    view._filter_by_risk_level("critical")
    expected = [p for p in _ports() if view.classifier.classify(p) == "critical"]
    assert view.risk_level_var.get() == "Critical"
    assert sorted(p["port"] for p in view.port_tree.visible_ports()) == sorted(p["port"] for p in expected)


def test_row_menu_filter_by_process_filters_table(view):
    view._filter_by_process("httpd.exe")
    assert view.search_var.get() == "httpd.exe"
    assert [p["process"] for p in view.port_tree.visible_ports()] == ["httpd.exe", "httpd.exe"]


def test_clicking_group_header_with_flag_on_selects_as_before(view):
    view._on_view_mode_change("Grouped")
    view._select_group("httpd.exe")
    assert _numbers(view) == [80, 443]
    assert view.release_btn.cget("state") == "normal"
    view._on_view_mode_change("Flat")
    assert sorted(p["port"] for p in view.port_tree.selected_ports()) == [80, 443]


def test_release_cancel_releases_nothing(view):
    _select_port(view, 22)
    view._on_release_click()
    assert view.confirm_frame.winfo_manager() == "pack"
    view._hide_release_confirm()
    assert view.confirm_frame.winfo_manager() == ""
    assert _numbers(view) == [22]
    assert view.port_tree.row_count() == 3


def test_no_matching_ports_shows_empty_state_and_clears_selection(view):
    _select_port(view, 22)
    view.search_var.set("no-such-program")
    view._apply_filters()
    assert view.port_tree.row_count() == 0
    assert not shown(view.port_tree)
    assert shown(view.empty_label)
    assert view.selected_port is None
    assert view.release_btn.cget("state") == "disabled"
    view._clear_filters()


def test_table_colours_follow_the_theme(view):
    from tkinter import ttk

    from src.views.port_list_style import TABLE_COLORS, TABLE_STYLE

    style = ttk.Style(view.port_tree)
    for mode in ("dark", "light"):
        view.port_tree.apply_mode(mode)
        assert style.lookup(TABLE_STYLE, "fieldbackground") == TABLE_COLORS[mode]["field"]
        assert style.lookup(f"{TABLE_STYLE}.Heading", "background") == TABLE_COLORS[mode]["heading"]
    view.port_tree.apply_mode("light")


def test_narrow_column_cuts_text_with_an_ellipsis_and_keeps_the_selection(view):
    _select_port(view, 22)
    view.port_tree.set_column_width("process", 40)
    view.port_tree.refit()
    shown_texts = [view.port_tree.tree.item(item, "values")[3] for item in view.port_tree.tree.get_children()]
    assert all(text.endswith("…") for text in shown_texts)
    assert [p["port"] for p in view.port_tree.selected_ports()] == [22]
    view.port_tree.set_column_width("process", 130)
    view.port_tree.refit()
    assert view.port_tree.tree.item(view.port_tree.tree.get_children()[0], "values")[3] == "sshd.exe"


def test_release_looks_off_when_nothing_is_selected(view):
    from src.views.port_list import ACTION_DISABLED_COLOR

    view.port_tree.clear_selection()
    view._sync_selection()
    assert view.release_btn.cget("state") == "disabled"
    assert view.release_btn.cget("fg_color") == ACTION_DISABLED_COLOR
    _select_port(view, 22)
    assert view.release_btn.cget("state") == "normal"
    assert view.release_btn.cget("fg_color") != ACTION_DISABLED_COLOR


def test_table_field_matches_the_app_panels_in_both_modes(tk_root):
    import customtkinter as ctk

    from src.views.port_list_style import TABLE_COLORS

    light_panel, dark_panel = ctk.ThemeManager.theme["CTkFrame"]["fg_color"]  # e.g. ("gray86", "gray17")
    assert tk_root.winfo_rgb(TABLE_COLORS["light"]["field"]) == tk_root.winfo_rgb(light_panel)
    assert tk_root.winfo_rgb(TABLE_COLORS["dark"]["field"]) == tk_root.winfo_rgb(dark_panel)


class CountingScanner(FakeScanner):
    """Counts the interface lookups: a refresh must not scan the machine a second time for them."""

    def __init__(self, ports):
        super().__init__(ports)
        self.interface_lookups = 0

    def get_network_interfaces(self):
        self.interface_lookups += 1
        return []


def test_refresh_builds_the_interface_list_without_a_second_scan(tk_root):
    ports = _ports()
    ports[0]["ip"] = "192.168.1.5"
    scanner = CountingScanner(ports)
    original = port_list.USE_TREEVIEW
    port_list.USE_TREEVIEW = True
    list_view = port_list.PortListView(tk_root, port_scanner=scanner, classifier=PortClassifier())
    try:
        list_view.refresh()
        assert scanner.interface_lookups == 0
        assert "192.168.1.5" in list_view.interface_menu.cget("values")
    finally:
        list_view.destroy()
        port_list.USE_TREEVIEW = original
