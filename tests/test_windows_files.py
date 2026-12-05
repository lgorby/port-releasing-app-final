"""Tests for reading drive and program-file details from Windows."""

import platform
import struct

import pytest

from src.utils.windows_files import (
    EXTERNAL_BUS_TYPES,
    ExternalDrive,
    find_external_drive,
    list_external_drives,
    parse_device_descriptor,
    read_file_details,
)


def make_descriptor(bus_type, vendor=b"", product=b""):
    """Build the bytes Windows returns for a storage device (STORAGE_DEVICE_DESCRIPTOR)."""
    header_size = 40
    vendor_offset = header_size if vendor else 0
    product_offset = header_size + len(vendor) + 1 if product else 0
    header = struct.pack(
        "<IIBBBBIIIIII",
        1, 0, 0, 0, 1, 0,
        vendor_offset, product_offset, 0, 0,
        bus_type, 0,
    )
    return header + b"\0" * 4 + vendor + b"\0" + product + b"\0"


def test_parse_usb_drive():
    bus, name = parse_device_descriptor(make_descriptor(7, b"Seagate ", b"BUP BK  "))
    assert bus == "USB"
    assert name == "Seagate BUP BK"


def test_parse_internal_drive():
    bus, name = parse_device_descriptor(make_descriptor(17, b"", b"KINGSTON OM8PGP4"))
    assert bus == "NVMe"
    assert name == "KINGSTON OM8PGP4"


def test_parse_short_buffer_is_safe():
    assert parse_device_descriptor(b"\0" * 8) == ("", "")


def test_external_bus_types():
    assert EXTERNAL_BUS_TYPES == {"USB", "1394", "SD", "MMC"}


def test_find_external_drive_by_path():
    drives = {"N:": ExternalDrive("N:", "Seagate BUP BK", "USB")}
    assert find_external_drive(r"n:\tools\server.exe", drives) == drives["N:"]
    assert find_external_drive(r"C:\Windows\notepad.exe", drives) is None
    assert find_external_drive("", drives) is None


@pytest.mark.skipif(platform.system() != "Windows", reason="Windows only")
def test_real_file_details_of_python():
    import sys
    company, description = read_file_details(sys.executable)
    assert "Python" in company or "Python" in description


@pytest.mark.skipif(platform.system() != "Windows", reason="Windows only")
def test_real_drive_list_never_includes_system_drive():
    drives = list_external_drives()
    assert "C:" not in drives
    assert all(d.bus in EXTERNAL_BUS_TYPES for d in drives.values())


def test_missing_file_has_no_details():
    assert read_file_details(r"Z:\does\not\exist.exe") == ("", "")
