"""
Owner Resolver - Says in plain words what really holds a port.

An owner is one of: an app, a Windows service, device software (helper programs
from hardware makers, see device_software.py), Windows itself, or unknown.
Program file details are read once per program and remembered, so scans stay fast.
"""

from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Tuple

from ..utils.windows_files import (
    ExternalDrive,
    find_external_drive,
    list_external_drives,
    read_file_details,
)
from .device_software import find_device_maker

OWNER_APP = "app"
OWNER_SERVICE = "service"
OWNER_DEVICE = "device"
OWNER_SYSTEM = "system"
OWNER_UNKNOWN = "unknown"

KIND_NAMES = {
    OWNER_APP: "app",
    OWNER_SERVICE: "Windows service",
    OWNER_DEVICE: "device software",
    OWNER_SYSTEM: "Windows",
    OWNER_UNKNOWN: "unknown",
}

FILTER_ALL = "All owners"
FILTER_EXTERNAL = "Runs from external drive"
_FILTER_KINDS = {
    "Apps": OWNER_APP,
    "Windows services": OWNER_SERVICE,
    "Device software": OWNER_DEVICE,
}
OWNER_FILTERS = [FILTER_ALL, *_FILTER_KINDS, FILTER_EXTERNAL]

_SYSTEM_PIDS = {0, 4}
_SYSTEM_NAMES = {"system", "system idle process"}
_HIDDEN_NAMES = {"", "unknown"}
_MAX_SERVICES_SHOWN = 2


@dataclass(frozen=True)
class OwnerInfo:
    """Who holds a port, in plain words."""

    kind: str                       # one of the OWNER_* values
    label: str                      # e.g. "LGHUB Agent", "DNS Client, DHCP Client"
    maker: str = ""                 # e.g. "Logitech, Inc."
    path: str = ""                  # program file location
    drive: Optional[ExternalDrive] = None  # set when the program runs from an external drive
    safety: str = ""                # plain safety line (device software only)
    device_group: str = ""          # e.g. "drive", "mouse and keyboard"


class OwnerResolver:
    """Works out the owner of each port. Call refresh() once per scan."""

    def __init__(
        self,
        file_details: Callable[[str], Tuple[str, str]] = read_file_details,
        external_drives: Callable[[], Dict[str, ExternalDrive]] = list_external_drives,
    ):
        self._file_details = file_details
        self._external_drives = external_drives
        self._details_cache: Dict[str, Tuple[str, str]] = {}
        self._drives: Dict[str, ExternalDrive] = {}

    def refresh(self) -> None:
        """Re-check which drives are plugged in (they can change between scans)."""
        try:
            self._drives = self._external_drives()
        except Exception:
            self._drives = {}

    def _details(self, path: str) -> Tuple[str, str]:
        if path not in self._details_cache:
            try:
                self._details_cache[path] = self._file_details(path)
            except Exception:
                self._details_cache[path] = ("", "")
        return self._details_cache[path]

    def resolve(self, process: str, pid: int, path: str, service_names: List[str]) -> OwnerInfo:
        """The owner of a port held by `process` (pid, file path, Windows services)."""
        process = process or ""
        if pid in _SYSTEM_PIDS or process.lower() in _SYSTEM_NAMES:
            return OwnerInfo(kind=OWNER_SYSTEM, label="Windows (system)")
        if process.lower() in _HIDDEN_NAMES and not path:
            return OwnerInfo(kind=OWNER_UNKNOWN, label="Hidden (run as administrator to see)")

        maker, description = self._details(path) if path else ("", "")
        drive = find_external_drive(path, self._drives)
        common = {"maker": maker, "path": path, "drive": drive}

        device = find_device_maker(maker, description)
        if device:
            return OwnerInfo(
                kind=OWNER_DEVICE, label=description or process, safety=device.safety,
                device_group=device.group, **common,
            )
        if service_names:
            return OwnerInfo(kind=OWNER_SERVICE, label=_services_label(service_names), **common)
        return OwnerInfo(kind=OWNER_APP, label=description or process, **common)


def _services_label(names: List[str]) -> str:
    shown = ", ".join(names[:_MAX_SERVICES_SHOWN])
    hidden = len(names) - _MAX_SERVICES_SHOWN
    return f"{shown} +{hidden} more" if hidden > 0 else shown


def owner_column_text(info: Optional[OwnerInfo], max_chars: Optional[int] = None) -> str:
    """Text for the Owner column, e.g. "LGHUB Agent (device software)".

    With max_chars, the name is shortened (ending in "…") so the type in brackets stays visible.
    """
    if info is None:
        return ""
    if info.kind in (OWNER_SYSTEM, OWNER_UNKNOWN):
        suffix = ""
    elif info.drive:
        suffix = f" ({KIND_NAMES[info.kind]}, on drive {info.drive.letter})"
    else:
        suffix = f" ({KIND_NAMES[info.kind]})"
    label = info.label
    if max_chars is not None and len(label) + len(suffix) > max_chars:
        if len(suffix) + 2 > max_chars:
            # The type in brackets does not fit either: shorten the whole text
            return (label + suffix)[:max_chars - 1] + "…"
        room = max_chars - len(suffix) - 1
        label = label[:room].rstrip() + "…"
    return label + suffix


def owner_detail_lines(info: OwnerInfo) -> List[str]:
    """The owner facts shared by the hover text and the side panel: owner, type, maker, file, drive."""
    type_line = f"Type: {KIND_NAMES[info.kind]}"
    if info.device_group:
        type_line += f" ({info.device_group})"
    lines = [f"Owner: {info.label}", type_line]
    if info.maker:
        lines.append(f"Made by: {info.maker}")
    if info.path:
        lines.append(f"File: {info.path}")
    if info.drive:
        details = ", ".join(part for part in (info.drive.name, info.drive.bus) if part)
        lines.append(f"Runs from drive {info.drive.letter} ({details})")
    return lines


def owner_tooltip_text(info: Optional[OwnerInfo]) -> str:
    """Hover text: the owner detail lines, then the safety line."""
    if info is None:
        return ""
    lines = owner_detail_lines(info)
    if info.safety:
        lines.extend(["", info.safety])
    return "\n".join(lines)


def matches_owner_filter(info: Optional[OwnerInfo], choice: str) -> bool:
    """True when a port's owner fits the chosen Owner filter."""
    if choice == FILTER_ALL:
        return True
    if info is None:
        return False
    if choice == FILTER_EXTERNAL:
        return info.drive is not None
    return info.kind == _FILTER_KINDS.get(choice)
