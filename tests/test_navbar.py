"""Tests for the navigation bar: the button of the view on screen looks selected."""

from src.components.navbar import ACTIVE_NAV_COLOR, NavigationBar


def test_active_view_button_is_dark_blue_in_both_modes(tk_root):
    bar = NavigationBar(tk_root)
    bar.set_active("list")
    assert bar.port_list_btn.cget("fg_color") == ACTIVE_NAV_COLOR
    assert bar.dashboard_btn.cget("fg_color") != ACTIVE_NAV_COLOR
    bar.set_active("dashboard")
    assert bar.dashboard_btn.cget("fg_color") == ACTIVE_NAV_COLOR
    assert bar.port_list_btn.cget("fg_color") != ACTIVE_NAV_COLOR
    bar.destroy()
