"""The right-click menus: rounded, with the same calls the app uses."""

from src.components.themed_menu import RoundedMenu, make_menu


def test_make_menu_returns_a_rounded_menu(tk_root):
    menu = make_menu(tk_root)
    assert isinstance(menu, RoundedMenu)


def test_picking_an_item_runs_its_command_and_closes_the_menu(tk_root):
    calls = []
    menu = make_menu(tk_root)
    menu.add_command(label="Do it", command=lambda: calls.append("done"))
    menu.add_separator()
    menu.add_command(label="Off", state="disabled")
    menu.tk_popup(10, 10)
    assert menu._window is not None
    menu._run(menu._entries[0][1])
    assert calls == ["done"]
    assert menu._window is None


def test_escape_closes_the_menu(tk_root):
    menu = make_menu(tk_root)
    menu.add_command(label="A", command=lambda: None)
    menu.tk_popup(10, 10)
    menu._close()
    assert menu._window is None
    menu.grab_release()  # no error


def test_arrow_keys_move_the_highlight_and_skip_disabled_items(tk_root):
    menu = make_menu(tk_root)
    menu.add_command(label="One", command=lambda: None)
    menu.add_command(label="Off", state="disabled")
    menu.add_command(label="Two", command=lambda: None)
    menu.tk_popup(10, 10)
    menu._move(1)
    assert menu._highlight == 0
    menu._move(1)
    assert menu._highlight == 2  # skips the disabled item
    menu._move(1)
    assert menu._highlight == 0  # wraps around
    menu._close()


def test_return_runs_the_highlighted_item(tk_root):
    calls = []
    menu = make_menu(tk_root)
    menu.add_command(label="Go", command=lambda: calls.append("go"))
    menu.tk_popup(10, 10)
    menu._move(1)
    menu._activate_highlighted()
    assert calls == ["go"]
    assert menu._window is None
