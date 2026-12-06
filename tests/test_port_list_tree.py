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
