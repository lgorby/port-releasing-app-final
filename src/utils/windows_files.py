"""
Windows File Details - Who made a program file, and which drives are external.

Uses only the standard library (ctypes). On other systems every function
returns an empty result, so callers never need to check the platform.
"""

import ctypes
import string
import struct
from dataclasses import dataclass
from typing import Dict, Optional, Tuple

from .platform import get_platform

# Windows STORAGE_BUS_TYPE values (winioctl.h)
BUS_TYPE_NAMES = {
    1: "SCSI", 2: "ATAPI", 3: "ATA", 4: "1394", 5: "SSA", 6: "Fibre",
    7: "USB", 8: "RAID", 9: "iSCSI", 10: "SAS", 11: "SATA", 12: "SD",
    13: "MMC", 14: "Virtual", 15: "FileBackedVirtual", 16: "Spaces", 17: "NVMe",
}

# Connection types that mean "plugged in from outside" (USB stick, USB disk, FireWire, SD card)
EXTERNAL_BUS_TYPES = {"USB", "1394", "SD", "MMC"}

_IOCTL_STORAGE_QUERY_PROPERTY = 0x2D1400
_DESCRIPTOR_HEADER = struct.Struct("<IIBBBBIIIII")  # up to and including BusType
_FILE_SHARE_READ_WRITE = 0x1 | 0x2
_OPEN_EXISTING = 3
_DRIVE_FIXED, _DRIVE_REMOVABLE = 3, 2


@dataclass(frozen=True)
class ExternalDrive:
    """A drive connected from outside the PC."""

    letter: str  # e.g. "N:"
    name: str    # e.g. "Seagate BUP BK"
    bus: str     # e.g. "USB"


def read_file_details(path: str) -> Tuple[str, str]:
    """Return (company name, file description) from a program file's version info.

    Returns ("", "") when the file has no details, cannot be read, or not on Windows.
    """
    if get_platform() != "windows" or not path:
        return ("", "")
    try:
        version = ctypes.windll.version
        size = version.GetFileVersionInfoSizeW(path, None)
        if not size:
            return ("", "")
        buffer = ctypes.create_string_buffer(size)
        if not version.GetFileVersionInfoW(path, 0, size, buffer):
            return ("", "")
        languages = _file_languages(version, buffer)
        return (
            _file_string(version, buffer, languages, "CompanyName"),
            _file_string(version, buffer, languages, "FileDescription"),
        )
    except Exception:
        return ("", "")


def _file_languages(version, buffer) -> list:
    """Language/code-page pairs the file's details are stored under."""
    pointer, length = ctypes.c_void_p(), ctypes.c_uint()
    languages = []
    if version.VerQueryValueW(buffer, "\\VarFileInfo\\Translation", ctypes.byref(pointer), ctypes.byref(length)):
        count = length.value // 4
        words = ctypes.cast(pointer, ctypes.POINTER(ctypes.c_ushort * (count * 2))).contents
        languages = [(words[i * 2], words[i * 2 + 1]) for i in range(count)]
    # Common fallbacks: US English with Unicode or Western code page
    return languages + [(0x0409, 0x04B0), (0x0409, 0x04E4)]


def _file_string(version, buffer, languages, key: str) -> str:
    pointer, length = ctypes.c_void_p(), ctypes.c_uint()
    for language, codepage in languages:
        query = f"\\StringFileInfo\\{language:04x}{codepage:04x}\\{key}"
        if version.VerQueryValueW(buffer, query, ctypes.byref(pointer), ctypes.byref(length)) and length.value:
            return ctypes.wstring_at(pointer, length.value - 1).strip()
    return ""


def parse_device_descriptor(data: bytes) -> Tuple[str, str]:
    """Read (bus type, device name) from a Windows STORAGE_DEVICE_DESCRIPTOR.

    Returns ("", "") when the data is too short to hold one.
    """
    if len(data) < _DESCRIPTOR_HEADER.size:
        return ("", "")
    fields = _DESCRIPTOR_HEADER.unpack_from(data)
    vendor_offset, product_offset, bus_type = fields[6], fields[7], fields[10]
    parts = [_c_string(data, offset) for offset in (vendor_offset, product_offset)]
    name = " ".join(part for part in parts if part)
    return (BUS_TYPE_NAMES.get(bus_type, ""), name)


def _c_string(data: bytes, offset: int) -> str:
    """Read a zero-terminated text at offset (0 means 'not present')."""
    if not offset or offset >= len(data):
        return ""
    end = data.find(b"\0", offset)
    raw = data[offset:end if end != -1 else len(data)]
    return raw.decode("ascii", errors="ignore").strip()


def _query_drive(letter: str) -> Tuple[str, str]:
    """Ask Windows how drive `letter` ("E:") is connected. Needs no admin rights."""
    kernel32 = ctypes.windll.kernel32
    kernel32.CreateFileW.restype = ctypes.c_void_p
    handle = kernel32.CreateFileW(
        f"\\\\.\\{letter}", 0, _FILE_SHARE_READ_WRITE, None, _OPEN_EXISTING, 0, None
    )
    if handle in (None, ctypes.c_void_p(-1).value):
        return ("", "")
    try:
        query = struct.pack("<II4x", 0, 0)  # StorageDeviceProperty, PropertyStandardQuery
        output = ctypes.create_string_buffer(1024)
        returned = ctypes.c_ulong()
        ok = kernel32.DeviceIoControl(
            ctypes.c_void_p(handle), _IOCTL_STORAGE_QUERY_PROPERTY,
            query, len(query), output, len(output), ctypes.byref(returned), None,
        )
        return parse_device_descriptor(output.raw[:returned.value]) if ok else ("", "")
    finally:
        kernel32.CloseHandle(ctypes.c_void_p(handle))


def list_external_drives() -> Dict[str, ExternalDrive]:
    """Map drive letter ("N:") to the drives connected from outside (USB, FireWire, SD)."""
    if get_platform() != "windows":
        return {}
    drives = {}
    try:
        kernel32 = ctypes.windll.kernel32
        mask = kernel32.GetLogicalDrives()
        for index, char in enumerate(string.ascii_uppercase):
            if not mask & (1 << index):
                continue
            letter = f"{char}:"
            if kernel32.GetDriveTypeW(f"{letter}\\") not in (_DRIVE_FIXED, _DRIVE_REMOVABLE):
                continue
            bus, name = _query_drive(letter)
            if bus in EXTERNAL_BUS_TYPES:
                drives[letter] = ExternalDrive(letter=letter, name=name, bus=bus)
    except Exception:
        return drives
    return drives


def find_external_drive(path: str, drives: Dict[str, ExternalDrive]) -> Optional[ExternalDrive]:
    """The external drive a file path lives on, or None."""
    if len(path) < 2 or path[1] != ":":
        return None
    return drives.get(path[:2].upper())
