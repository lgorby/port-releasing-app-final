"""Tests for the port list row rules (text, tags and sort keys). No screen needed."""

import pytest

from src.services.port_rows import (
    STAR_OFF,
    build_row,
    sort_rows,
    STAR_ON,
    TAG_CAUTION,
    TAG_CRITICAL,
    TAG_SAFE,
    age_text,
    connection_text,
    process_text,
    risk_tag,
    sort_key,
    star_text,
    status_text,
)


# --- Risk tags and stars ---------------------------------------------------

@pytest.mark.parametrize("level, tag", [
    ("safe", TAG_SAFE),
    ("caution", TAG_CAUTION),
    ("critical", TAG_CRITICAL),
    (None, TAG_SAFE),
    ("unknown", TAG_SAFE),
])
def test_risk_tag(level, tag):
    assert risk_tag(level) == tag


def test_star_text_on_and_off():
    assert star_text(True) == STAR_ON == "★"
    assert star_text(False) == STAR_OFF == "☆"


# --- Age -------------------------------------------------------------------

NOW = 1_000_000.0


@pytest.mark.parametrize("elapsed, text", [
    (0, "< 1m"),
    (59, "< 1m"),
    (60, "1m"),
    (7 * 60 + 30, "7m"),
    (3600, "1h 0m"),
    (2 * 3600 + 5 * 60, "2h 5m"),
    (86400, "1d 0h"),
    (3 * 86400 + 4 * 3600, "3d 4h"),
])
def test_age_text(elapsed, text):
    assert age_text(NOW - elapsed, NOW) == text


def test_age_text_missing_start_time_is_dashes():
    assert age_text(0, NOW) == "--"
    assert age_text(None, NOW) == "--"


def test_age_text_future_start_time_is_less_than_a_minute():
    assert age_text(NOW + 500, NOW) == "< 1m"


# --- Connections and process text -----------------------------------------

def test_connection_text_plain_count():
    assert connection_text({"connection_count": 1}) == "1"


def test_connection_text_with_established():
    assert connection_text({"connection_count": 3, "established_count": 2}) == "3 (2)"


def test_connection_text_defaults_to_one():
    assert connection_text({}) == "1"


def test_process_text_plain():
    assert process_text({"process": "chrome.exe"}) == "chrome.exe"


def test_process_text_two_services_shown_in_brackets():
    port = {"process": "svchost.exe", "service_names": ["Dhcp", "Dnscache"]}
    assert process_text(port) == "svchost.exe [Dhcp, Dnscache]"


def test_process_text_more_than_two_services_counts_the_rest():
    port = {"process": "svchost.exe", "service_names": ["A", "B", "C", "D"]}
    assert process_text(port) == "svchost.exe [A, B, +2 more]"


def test_process_text_appends_category():
    assert process_text({"process": "node.exe"}, category_name="Dev server") == "node.exe [Dev server]"


# --- Status cell -----------------------------------------------------------

def test_status_plain_risk_is_capitalised():
    assert status_text("critical") == "Critical"


def test_status_vulnerability_wins_over_everything():
    assert status_text("caution", cve_id="CVE-2024-1", conflict="conflict", suspicious=True) == "!!! CVE-2024-1"


def test_status_conflict_beats_suspicious():
    assert status_text("safe", conflict="conflict", suspicious=True) == "! Conflict [Safe]"


def test_status_time_wait_text():
    assert status_text("caution", conflict="time_wait") == "~ TIME_WAIT [Caution]"


def test_status_suspicious_text():
    assert status_text("critical", suspicious=True) == "⚠ Suspicious [Critical]"


# --- Sort keys -------------------------------------------------------------

def _port(number, **extra):
    return {"port": number, **extra}


def test_favourites_sort_first_whatever_the_column():
    fav = _port(9000)
    other = _port(80)
    favorites = frozenset({9000})
    assert sort_key(fav, "port", favorites) < sort_key(other, "port", favorites)


def test_numeric_column_sorts_as_numbers_not_text():
    favorites = frozenset()
    keys = [sort_key(_port(p), "port", favorites) for p in (80, 443, 22)]
    assert sorted(keys) == [sort_key(_port(22), "port", favorites),
                            sort_key(_port(80), "port", favorites),
                            sort_key(_port(443), "port", favorites)]


def test_risk_column_orders_safe_caution_critical():
    favorites = frozenset()
    safe = sort_key(_port(1), "_risk", favorites, risk="safe")
    caution = sort_key(_port(2), "_risk", favorites, risk="caution")
    critical = sort_key(_port(3), "_risk", favorites, risk="critical")
    assert safe < caution < critical


def test_owner_column_sorts_case_insensitively():
    favorites = frozenset()
    upper = sort_key(_port(1), "_owner", favorites, owner_text_value="Zeta")
    lower = sort_key(_port(2), "_owner", favorites, owner_text_value="alpha")
    assert lower < upper


def test_text_column_sorts_case_insensitively():
    favorites = frozenset()
    a = sort_key(_port(1, process="Apple.exe"), "process", favorites)
    b = sort_key(_port(2, process="banana.exe"), "process", favorites)
    assert a < b


def test_age_column_puts_longest_running_first_when_ascending():
    favorites = frozenset()
    older = sort_key(_port(1, process_create_time=100.0), "process_create_time", favorites)
    newer = sort_key(_port(2, process_create_time=200.0), "process_create_time", favorites)
    assert older < newer


def test_no_column_sorts_by_port_number():
    favorites = frozenset()
    assert sort_key(_port(22), None, favorites) < sort_key(_port(443), None, favorites)


# --- sort_rows: favourites first in both directions (decided by the user) -------------------

def _tree_row(number, risk="safe", owner="", create=None, connections=1):
    port = {"port": number, "protocol": "TCP", "process": "p.exe", "pid": number,
            "process_create_time": create or 0, "connection_count": connections}
    return build_row(port, risk=risk, owner_text=owner, is_favorite=False, now=1_000_000.0)


def _numbers(rows):
    return [row.port["port"] for row in rows]


def test_sort_rows_favourites_first_ascending():
    rows = [_tree_row(22), _tree_row(9000), _tree_row(80)]
    assert _numbers(sort_rows(rows, "port", frozenset({9000}), ascending=True)) == [9000, 22, 80]


def test_sort_rows_favourites_first_descending():
    rows = [_tree_row(22), _tree_row(9000), _tree_row(80)]
    assert _numbers(sort_rows(rows, "port", frozenset({9000}), ascending=False)) == [9000, 80, 22]


def test_sort_rows_favourites_first_when_no_column_is_chosen():
    rows = [_tree_row(443), _tree_row(9000), _tree_row(22)]
    assert _numbers(sort_rows(rows, None, frozenset({9000}))) == [9000, 22, 443]


def test_sort_rows_age_column_keeps_favourites_first_in_both_directions():
    # older process = earlier start time = longest running
    rows = [_tree_row(1, create=100.0), _tree_row(2, create=200.0), _tree_row(3, create=300.0)]
    favorites = frozenset({3})
    assert _numbers(sort_rows(rows, "process_create_time", favorites, ascending=True)) == [3, 1, 2]
    assert _numbers(sort_rows(rows, "process_create_time", favorites, ascending=False)) == [3, 2, 1]


def test_sort_rows_risk_column_keeps_favourites_first_in_both_directions():
    rows = [_tree_row(1, risk="critical"), _tree_row(2, risk="safe"), _tree_row(3, risk="caution")]
    favorites = frozenset({1})
    assert _numbers(sort_rows(rows, "_risk", favorites, ascending=True)) == [1, 2, 3]
    assert _numbers(sort_rows(rows, "_risk", favorites, ascending=False)) == [1, 3, 2]


def test_fit_text_keeps_text_that_fits():
    from src.services.port_rows import fit_text

    assert fit_text("abc", 10, len) == "abc"


def test_fit_text_cuts_to_the_longest_piece_that_fits_with_an_ellipsis():
    from src.services.port_rows import fit_text

    assert fit_text("abcdefghij", 6, len) == "abcde…"  # "abcde…" is 6 wide; one more letter would not fit


def test_count_text_wording_for_one_and_many_ports():
    from src.services.port_rows import count_text

    assert count_text(0, 0) == "0 ports found"
    assert count_text(1, 0) == "1 port found"
    assert count_text(154, 0) == "154 ports found"
    assert count_text(1, 1) == "1 port found (1 selected)"
    assert count_text(154, 40) == "154 ports found (40 selected)"
