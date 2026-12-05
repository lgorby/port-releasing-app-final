"""
Port Insight - Decides which plain notes the side panel shows for one port.

Pure logic: no screen, no system calls. The data lives in port_knowledge.py and the
risk level comes from classifier.py (passed in as `level`; this module never sets it).

Order of the notes for one port (see docs/specs/2026-12-05-port-insight-design.md, section 9):
  1. the port's table entry, if the (port, protocol) pair has one;
  2. otherwise, if the port is in the dynamic range and a program note exists, the dynamic sentence;
  3. the program note, if the program has one.
If nothing applies, "No information in the app yet." is shown alone.
"""

from typing import List, Optional

from .port_knowledge import NOT_KNOWN, PORT_ENTRIES, PROGRAM_NOTES, PortEntry

NO_INFORMATION = "No information in the app yet."

DYNAMIC_SENTENCE = (
    "This port is picked by the program or the system when it starts, so the number can change "
    "between runs. The note below says what it is."
)

# Wording that must not appear for a port that is not Safe (the classifier decides the level)
FORBIDDEN_FOR_CAUTION_OR_CRITICAL = (
    "safe to close",
    "safe to release",
    "can be closed",
    "can be released",
    "ok to close",
    "ok to release",
)

_SAFE_LEVEL = "safe"


def text_conflicts(text: str, level: Optional[str]) -> bool:
    """True when the text uses wording that is allowed only for a Safe port, and the port is not Safe."""
    if level == _SAFE_LEVEL:
        return False
    lowered = text.lower()
    return any(phrase in lowered for phrase in FORBIDDEN_FOR_CAUTION_OR_CRITICAL)


def _shown(text: str, level: Optional[str]) -> str:
    """The text to show: the text itself, or the not-known line when it conflicts with the level."""
    return NOT_KNOWN if text_conflicts(text, level) else text


def find_entry(port: int, protocol: str) -> Optional[PortEntry]:
    """The table entry for an exact (port, protocol) pair, or None."""
    protocol = protocol.upper()
    for entry in PORT_ENTRIES:
        if entry.port == port and entry.protocol == protocol:
            return entry
    return None


def _entry_lines(entry: PortEntry, level: Optional[str]) -> List[str]:
    return [
        _shown(entry.what_it_is, level),
        f"Usually used by: {_shown(entry.usual_users, level)}",
        f"Closing it: {_shown(entry.effect_on_close, level)}",
    ]


def insight_lines(
    port: int,
    protocol: str,
    process: str,
    level: Optional[str],
    in_dynamic_range: bool,
) -> List[str]:
    """The lines for the side panel's notes section. Blocks are separated by one empty line."""
    entry = find_entry(port, protocol)
    program_note = PROGRAM_NOTES.get((process or "").lower())
    notes: List[List[str]] = []
    if program_note:
        notes.append([_shown(program_note, level)])

    blocks: List[List[str]] = []
    if entry is not None:
        blocks.append(_entry_lines(entry, level))
    elif in_dynamic_range and notes:
        blocks.append([DYNAMIC_SENTENCE])
    blocks.extend(notes)

    if not blocks:
        return [NO_INFORMATION]

    lines: List[str] = []
    for index, block in enumerate(blocks):
        if index:
            lines.append("")
        lines.extend(block)
    return lines
