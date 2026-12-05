"""Tests for the port insight notes: the shipped table, the wording rule, and the note order."""

from datetime import date

import pytest

from src.services import port_insight
from src.services.classifier import PortClassifier
from src.services.owner_resolver import OWNER_APP, OWNER_SYSTEM
from src.services.port_insight import (
    DYNAMIC_SENTENCE,
    FORBIDDEN_FOR_CAUTION_OR_CRITICAL,
    NO_INFORMATION,
    insight_lines,
    text_conflicts,
)
from src.services.port_knowledge import (
    NOT_KNOWN,
    PORT_ENTRIES,
    PORT_GROUP_NOTES,
    PROGRAM_NOTES,
    SVCHOST_NOT_TO_RELEASE,
    PortEntry,
)

CLASSIFIER = PortClassifier()
SVCHOST = "svchost.exe"


def _level(port):
    """The level the real classifier gives this port (no process name known)."""
    return CLASSIFIER.classify({"port": port, "process": "", "pid": 0})


def _entry(port, protocol):
    return port_insight.find_entry(port, protocol)


# --- Shipped data -----------------------------------------------------------

def test_every_entry_has_source_and_valid_checked_date():
    for entry in PORT_ENTRIES:
        assert entry.source.startswith("https://"), entry
        assert date.fromisoformat(entry.checked), entry


def test_every_entry_port_and_protocol_pair_is_unique():
    pairs = [(entry.port, entry.protocol) for entry in PORT_ENTRIES]
    assert len(pairs) == len(set(pairs))


def test_every_entry_protocol_is_tcp_or_udp():
    assert {entry.protocol for entry in PORT_ENTRIES} <= {"TCP", "UDP"}


def test_no_shipped_text_is_hidden_by_its_port_level():
    for entry in PORT_ENTRIES:
        level = _level(entry.port)
        for text in (entry.what_it_is, entry.usual_users, entry.effect_on_close):
            assert not text_conflicts(text, level), (entry.port, entry.protocol, text)
    for program, note in PROGRAM_NOTES.items():
        assert not text_conflicts(note, "critical"), program


def test_svchost_program_note_has_only_the_do_not_release_bullet():
    assert PROGRAM_NOTES[SVCHOST] == SVCHOST_NOT_TO_RELEASE
    assert PROGRAM_NOTES[SVCHOST].count("•") == 1
    assert "Ports 53" not in PROGRAM_NOTES[SVCHOST]


# --- Wording rule (text_conflicts) -----------------------------------------

@pytest.mark.parametrize("phrase", FORBIDDEN_FOR_CAUTION_OR_CRITICAL)
@pytest.mark.parametrize("level", ["caution", "critical"])
def test_each_forbidden_phrase_is_caught_at_caution_and_critical(phrase, level):
    assert text_conflicts(f"Something. {phrase.upper()}.", level)


@pytest.mark.parametrize("phrase", FORBIDDEN_FOR_CAUTION_OR_CRITICAL)
def test_forbidden_phrase_is_allowed_for_safe(phrase):
    assert not text_conflicts(phrase, "safe")


def test_text_without_forbidden_phrase_is_not_caught():
    assert not text_conflicts("Name lookups for this computer.", "critical")


def test_unknown_level_is_treated_as_not_safe():
    assert text_conflicts("Safe to close.", None)


# --- Note order and fallbacks ----------------------------------------------

def test_unknown_port_shows_no_information_and_no_guess():
    assert insight_lines(40123, "TCP", "someapp.exe", "safe", False) == [NO_INFORMATION]


def test_port_53_shows_entry_then_program_note_each_once():
    lines = insight_lines(53, "UDP", SVCHOST, "critical", False)
    entry = _entry(53, "UDP")
    assert lines[0] == entry.what_it_is
    assert lines.count(entry.what_it_is) == 1
    assert SVCHOST_NOT_TO_RELEASE in lines
    assert lines.count(SVCHOST_NOT_TO_RELEASE) == 1
    assert lines.index(SVCHOST_NOT_TO_RELEASE) > lines.index(entry.what_it_is)
    assert f"Usually used by: {entry.usual_users}" in lines
    assert f"Usually used by: {NOT_KNOWN}" in lines
    assert "DHCP" not in " ".join(lines[:3])  # the DHCP claim belongs to the svchost group line, not port 53


def test_case_a_critical_entry_saying_safe_to_close_is_hidden(monkeypatch):
    fake = PortEntry(22, "TCP", "SSH text.", "Users.", "https://example.org", "2026-12-05",
                     effect_on_close="Safe to close.")
    monkeypatch.setattr(port_insight, "PORT_ENTRIES", [fake])
    lines = insight_lines(22, "TCP", "", "critical", False)
    assert f"Closing it: {NOT_KNOWN}" in lines


def test_case_b_caution_entry_saying_safe_to_close_is_hidden(monkeypatch):
    fake = PortEntry(3306, "TCP", "DB text.", "Users.", "https://example.org", "2026-12-05",
                     effect_on_close="Safe to close.")
    monkeypatch.setattr(port_insight, "PORT_ENTRIES", [fake])
    lines = insight_lines(3306, "TCP", "", "caution", False)
    assert f"Closing it: {NOT_KNOWN}" in lines


def test_case_c_safe_entry_with_same_text_is_shown(monkeypatch):
    fake = PortEntry(3389, "TCP", "RDP text.", "Users.", "https://example.org", "2026-12-05",
                     effect_on_close="Safe to close.")
    monkeypatch.setattr(port_insight, "PORT_ENTRIES", [fake])
    lines = insight_lines(3389, "TCP", "", "safe", False)
    assert "Closing it: Safe to close." in lines


def test_entry_without_effect_text_shows_not_known():
    entry = _entry(5353, "UDP")
    assert entry.effect_on_close == NOT_KNOWN
    assert f"Closing it: {NOT_KNOWN}" in insight_lines(5353, "UDP", "", "safe", False)


def test_dynamic_port_without_entry_shows_sentence_then_program_note_once():
    lines = insight_lines(56379, "UDP", SVCHOST, "critical", True)
    assert lines == [DYNAMIC_SENTENCE, "", SVCHOST_NOT_TO_RELEASE]


def test_dynamic_port_without_any_note_shows_no_information_alone():
    assert insight_lines(59445, "UDP", "crossdeviceservice.exe", "safe", True) == [NO_INFORMATION]


def test_tcp_5353_listener_has_no_table_text_and_shows_dynamic_sentence_with_note():
    # TCP 5353 has no table entry (only UDP 5353 does), and is in the TCP dynamic range
    assert _entry(5353, "TCP") is None
    lines = insight_lines(5353, "TCP", SVCHOST, "safe", True)
    assert lines[0] == DYNAMIC_SENTENCE
    assert _entry(5353, "UDP").what_it_is not in lines


def test_udp_5353_shows_its_entry_not_the_dynamic_sentence():
    lines = insight_lines(5353, "UDP", "chrome.exe", "safe", False)
    assert lines[0] == _entry(5353, "UDP").what_it_is
    assert DYNAMIC_SENTENCE not in lines


def test_protocol_is_matched_case_insensitively():
    assert insight_lines(53, "udp", SVCHOST, "critical", False) == insight_lines(53, "UDP", SVCHOST, "critical", False)


# --- Port group note (networking line for ports 53, 67, 68 and 137-139) ---

GROUP_NOTE = PORT_GROUP_NOTES[0][1]


def test_group_note_has_no_dhcp_word_on_any_port():
    assert "DHCP" not in GROUP_NOTE


def test_group_note_shown_once_after_program_note_for_svchost_port_53():
    lines = insight_lines(53, "UDP", SVCHOST, "critical", False)
    assert lines.count(GROUP_NOTE) == 1
    assert lines.index(GROUP_NOTE) > lines.index(SVCHOST_NOT_TO_RELEASE)


def test_third_party_program_on_port_53_gets_no_windows_claim():
    lines = insight_lines(53, "UDP", "dnstool.exe", "critical", False, owner_kind=OWNER_APP)
    assert GROUP_NOTE not in lines
    assert "Windows networking" not in " ".join(lines)


def test_third_party_program_on_port_137_gets_no_group_note():
    lines = insight_lines(137, "UDP", "someapp.exe", "critical", False, owner_kind=OWNER_APP)
    assert GROUP_NOTE not in lines


def test_windows_owner_kind_gets_group_note_on_port_137():
    lines = insight_lines(137, "UDP", "someservice.exe", "critical", False, owner_kind=OWNER_SYSTEM)
    assert lines.count(GROUP_NOTE) == 1


def test_system_process_name_gets_group_note_on_port_139():
    lines = insight_lines(139, "TCP", "System", "critical", False)
    assert lines.count(GROUP_NOTE) == 1


def test_group_note_not_shown_for_port_outside_the_group():
    lines = insight_lines(22, "TCP", "", "critical", False)
    assert GROUP_NOTE not in lines


def test_group_note_is_not_mistaken_for_dynamic_note_without_program_note():
    # A dynamic port in no group, with no note, shows no information alone
    assert insight_lines(59445, "UDP", "", "safe", True) == [NO_INFORMATION]
