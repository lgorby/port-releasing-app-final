"""The CLI side panel collapses to its arrow button, and starts collapsed."""

from src.components.cli_panel import COLLAPSED_WIDTH, CLIPanel


def test_panel_starts_collapsed_with_only_the_arrow_showing(tk_root):
    panel = CLIPanel(tk_root)
    assert panel.collapsed is True
    assert not panel.history_frame.winfo_ismapped() and not panel.history_frame.grid_info()
    assert panel.toggle_btn.grid_info()


def test_toggle_opens_and_collapses_and_tells_the_app(tk_root):
    changes = []
    panel = CLIPanel(tk_root, on_collapse_change=changes.append)
    panel.toggle_collapsed()
    assert panel.collapsed is False
    assert panel.history_frame.grid_info()
    panel.toggle_collapsed()
    assert panel.collapsed is True
    assert changes == [False, True]


def test_collapsed_width_is_small(tk_root):
    assert COLLAPSED_WIDTH < 100
