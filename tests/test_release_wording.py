"""Tests for the words in the release card and the side panel (no window needed)."""

from src.services.owner_resolver import OwnerInfo
from src.services.release_wording import (
    CONFIRM_WORDING,
    MAX_LISTED_PORTS,
    RISK_SENTENCES,
    batch_confirm_lines,
    release_button_text,
    release_confirm_lines,
    release_many_button_text,
    worst_level,
)

PORT = {"port": 68, "process": "svchost.exe", "pid": 4668}


def test_question_names_the_port_and_program():
    lines = release_confirm_lines(PORT, "safe")
    assert lines[0] == "Release port 68 (svchost.exe)?"


def test_each_risk_level_has_its_own_sentence():
    assert release_confirm_lines(PORT, "safe")[1] == CONFIRM_WORDING["safe"]
    assert release_confirm_lines(PORT, "caution")[1] == CONFIRM_WORDING["caution"]
    assert release_confirm_lines(PORT, "critical")[1] == CONFIRM_WORDING["critical"]
    assert len({CONFIRM_WORDING[k] for k in ("safe", "caution", "critical")}) == 3


def test_unknown_risk_still_asks_before_releasing():
    assert release_confirm_lines(PORT, None)[1] == "Check before releasing."


def test_owner_safety_line_is_added_when_present():
    owner = OwnerInfo(kind="device", label="LGHUB Agent", safety="Safe to release: extra features stop.")
    lines = release_confirm_lines({**PORT, "owner": owner}, "safe")
    assert lines[-1] == "Safe to release: extra features stop."


def test_no_owner_safety_line_without_owner():
    assert len(release_confirm_lines(PORT, "safe")) == 2


def test_button_text_by_risk():
    assert release_button_text("safe") == "Release"
    assert release_button_text("caution") == "Release anyway"
    assert release_button_text("critical") == "Release anyway"
    assert release_button_text(None) == "Release anyway"


def test_side_panel_risk_sentences_cover_all_levels():
    assert set(RISK_SENTENCES) == {"safe", "caution", "critical"}


def _port(number, process):
    return {"port": number, "process": process, "pid": number * 10}


def test_worst_level_picks_the_most_serious():
    assert worst_level(["safe", "critical", "caution"]) == "critical"
    assert worst_level(["safe", "caution"]) == "caution"
    assert worst_level(["safe", "safe"]) == "safe"


def test_unknown_level_counts_as_caution_in_a_list():
    assert worst_level([None, "safe"]) == "caution"
    assert worst_level([]) is None


def test_batch_card_lists_each_port_and_the_worst_wording():
    ports = [_port(68, "svchost.exe"), _port(8765, "python.exe")]
    lines = batch_confirm_lines(ports, ["critical", "safe"])
    assert lines[0] == "Release 2 ports?"
    assert lines[1] == "Port 68 (svchost.exe): Critical"
    assert lines[2] == "Port 8765 (python.exe): Safe"
    assert lines[-1] == CONFIRM_WORDING["critical"]


def test_batch_card_caps_the_list_and_says_how_many_more():
    ports = [_port(n, "app.exe") for n in range(1, 12)]
    lines = batch_confirm_lines(ports, ["safe"] * 11)
    assert lines[1 + MAX_LISTED_PORTS] == "and 3 more"
    assert len(lines) == 1 + MAX_LISTED_PORTS + 1 + 1


def test_batch_button_text_depends_on_risk():
    assert release_many_button_text(["safe", "safe"], 2) == "Release 2 ports"
    assert release_many_button_text(["safe", "caution"], 2) == "Release 2 ports anyway"


def test_batch_row_with_unknown_risk_says_caution_unknown_like_the_sentence_below():
    ports = [_port(68, "svchost.exe"), _port(8766, "python.exe")]
    lines = batch_confirm_lines(ports, [None, "safe"])
    assert lines[1] == "Port 68 (svchost.exe): Caution (unknown)"
    assert lines[-1] == CONFIRM_WORDING["caution"]
