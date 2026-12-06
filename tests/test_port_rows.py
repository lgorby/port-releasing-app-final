"""Tests for the port list row rules (text, tags and sort keys). No screen needed."""

import pytest

from src.services.port_rows import (
    STAR_OFF,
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


def test_age_column_ascending_matches_the_current_list_order():
    # KNOWN DISCREPANCY (kept on purpose during the Treeview refactor, to be decided separately):
    # the old code's comment says "ascending = longest running first", but its key (negative start
    # time) puts the NEWEST process first when ascending. This test pins what the list does today.
    favorites = frozenset()
    older = sort_key(_port(1, process_create_time=100.0), "process_create_time", favorites)
    newer = sort_key(_port(2, process_create_time=200.0), "process_create_time", favorites)
    assert newer < older


def test_no_column_sorts_by_port_number():
    favorites = frozenset()
    assert sort_key(_port(22), None, favorites) < sort_key(_port(443), None, favorites)
