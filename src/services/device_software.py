"""
Device Software - The one list of hardware makers whose helper programs hold ports.

Each group has a plain safety line shown before a port is released.
To recognise a new maker, add its name to the right group's `makers`.
"""

import re
from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass(frozen=True)
class DeviceGroup:
    """A kind of hardware whose maker ships helper software."""

    group: str                  # plain name, e.g. "drive"
    makers: Tuple[str, ...]     # whole words matched against the file's maker and description
    safety: str                 # shown in the hover text


DEVICE_GROUPS: Tuple[DeviceGroup, ...] = (
    DeviceGroup(
        group="drive",
        makers=("Western Digital", "WD", "SanDisk", "Seagate", "LaCie", "Toshiba", "Crucial",
                "Kingston", "Samsung Magician", "Samsung Portable SSD", "ADATA", "Buffalo",
                "Synology", "QNAP", "Acronis"),
        safety=("Safe to release: your files are not affected, but the drive's backup or sync "
                "stops until you restart its app or the PC."),
    ),
    DeviceGroup(
        group="mouse and keyboard",
        makers=("Logitech", "Razer", "Corsair", "SteelSeries", "HyperX", "Elgato"),
        safety=("Safe to release: the device keeps working, but extra features (buttons, lighting, "
                "updates) stop until you restart its app."),
    ),
    DeviceGroup(
        group="printer and scanner",
        makers=("HP Inc", "Hewlett-Packard", "Epson", "Seiko Epson", "Canon", "Brother"),
        safety=("Usually safe to release: printing may still work, but scanning and ink alerts "
                "can stop until you restart its app."),
    ),
    DeviceGroup(
        group="chip and driver",
        makers=("Intel", "Realtek", "NVIDIA", "Advanced Micro Devices", "AMD", "Qualcomm", "Broadcom"),
        safety=("Caution: this helps a hardware driver. Releasing is usually harmless, but some "
                "hardware features may stop until you restart the PC."),
    ),
)


def _whole_word(name: str) -> "re.Pattern[str]":
    return re.compile(rf"(?<![A-Za-z0-9]){re.escape(name)}(?![A-Za-z0-9])", re.IGNORECASE)


_PATTERNS = tuple((group, _whole_word(maker)) for group in DEVICE_GROUPS for maker in group.makers)


def find_device_maker(company: str, description: str) -> Optional[DeviceGroup]:
    """The device group whose maker appears in a program's maker or description, or None."""
    text = f"{company} | {description}"
    for group, pattern in _PATTERNS:
        if pattern.search(text):
            return group
    return None
