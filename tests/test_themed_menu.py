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


def test_popup_menu_turns_entries_into_items_lines_and_disabled_items(tk_root, monkeypatch):
    from src.components import themed_menu

    made = []

    class Recorder:
        def __init__(self, parent):
            self.calls = []
            made.append(self)

        def add_command(self, label="", command=None, state="normal"):
            self.calls.append(("command", label, state))

        def add_separator(self):
            self.calls.append(("separator",))

        def tk_popup(self, x, y):
            self.calls.append(("popup", x, y))

        def grab_release(self):
            self.calls.append(("release",))

    monkeypatch.setattr(themed_menu, "make_menu", lambda parent: Recorder(parent))
    themed_menu.popup_menu(tk_root, [("One", lambda: None), None, ("Off", None, False)], 5, 6)
    assert made[0].calls == [
        ("command", "One", "normal"),
        ("separator",),
        ("command", "Off", "disabled"),
        ("popup", 5, 6),
        ("release",),
    ]


def _click(button):
    """A click on a menu button: runs the handler that CustomTkinter binds to a mouse press on the button."""
    button._clicked()


def test_a_greyed_out_item_does_not_run_when_clicked(tk_root):
    calls = []
    menu = make_menu(tk_root)
    menu.add_command(label="Off", command=lambda: calls.append("off"), state="disabled")
    menu.add_command(label="On", command=lambda: calls.append("on"))
    menu.tk_popup(10, 10)
    _click(menu._buttons[0][0])
    assert calls == []  # the greyed-out item did nothing
    menu._close()

    # Sanity check: the same kind of click runs an enabled item, so the test above can fail
    menu = make_menu(tk_root)
    menu.add_command(label="On", command=lambda: calls.append("on"))
    menu.tk_popup(10, 10)
    _click(menu._buttons[0][0])
    assert calls == ["on"]
