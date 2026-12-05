"""Tests for the words in the release card and the side panel (no window needed)."""

from src.services.owner_resolver import OwnerInfo
from src.services.release_wording import (
    CONFIRM_WORDING,
    RISK_SENTENCES,
    release_button_text,
    release_confirm_lines,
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
