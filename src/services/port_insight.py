"""
Port Insight - Decides which plain notes the side panel shows for one port.

Pure logic: no screen, no system calls. The data lives in port_knowledge.py and the
risk level comes from classifier.py (passed in as `level`; this module never sets it).

Order of the notes for one port (see docs/specs/2026-12-05-port-insight-design.md, section 9):
  1. the port's table entry, if the (port, protocol) pair has one;
  2. otherwise, if the port is in the dynamic range and a program note exists, the dynamic sentence;
  3. the program note, if the program has one;
  4. the port group note, if the port is in a group that has one AND the program is Windows's own
     (svchost.exe, System, or an owner of kind Windows). Each group note is shown once.
If nothing applies, "No information in the app yet." is shown alone.
"""

from typing import FrozenSet, List, Optional

from .owner_resolver import OWNER_SYSTEM
from .port_knowledge import NOT_KNOWN, PORT_ENTRIES, PORT_GROUP_NOTES, PROGRAM_NOTES, PortEntry

NO_INFORMATION = "No information in the app yet."

# Programs that are part of Windows itself (their port group notes may say "Windows networking")
WINDOWS_PROCESSES: FrozenSet[str] = frozenset({"svchost.exe", "system"})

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


def is_windows_program(process: str, owner_kind: Optional[str]) -> bool:
    """True for Windows' own programs: svchost.exe, System, or an owner of kind Windows."""
    return (process or "").lower() in WINDOWS_PROCESSES or owner_kind == OWNER_SYSTEM


def group_note_for(port: int, process: str, owner_kind: Optional[str]) -> Optional[str]:
    """The group note for a port, or None when no group contains it or the program is not Windows's own."""
    if not is_windows_program(process, owner_kind):
        return None
    for ports, note in PORT_GROUP_NOTES:
        if port in ports:
            return note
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
    owner_kind: Optional[str] = None,
) -> List[str]:
    """The lines for the side panel's notes section. Blocks are separated by one empty line."""
    entry = find_entry(port, protocol)
    program_note = PROGRAM_NOTES.get((process or "").lower())
    group_note = group_note_for(port, process, owner_kind)
    notes: List[List[str]] = []
    if program_note:
        notes.append([_shown(program_note, level)])
    if group_note:
        notes.append([_shown(group_note, level)])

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
