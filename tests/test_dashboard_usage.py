"""Tests for how many programs the Dashboard's usage list shows."""

from src.views.dashboard import USAGE_TOP_N, split_top_programs


def _ranked(n):
    return [(f"prog{i}.exe", n - i) for i in range(n)]


def test_top_six_are_shown_and_the_rest_are_counted():
    shown, left_out = split_top_programs(_ranked(10))
    assert len(shown) == USAGE_TOP_N == 6
    assert shown[0] == ("prog0.exe", 10)
    assert left_out == 4


def test_short_list_shows_everything():
    shown, left_out = split_top_programs(_ranked(3))
    assert len(shown) == 3
    assert left_out == 0


def test_exactly_top_n_leaves_nothing_out():
    shown, left_out = split_top_programs(_ranked(USAGE_TOP_N))
    assert len(shown) == USAGE_TOP_N
    assert left_out == 0


def test_empty_list():
    assert split_top_programs([]) == ([], 0)
