"""Tests for working out who really owns a port."""

from src.services.device_software import find_device_maker
from src.services.owner_resolver import (
    OWNER_FILTERS,
    OWNER_SERVICE,
    OwnerInfo,
    OwnerResolver,
    matches_owner_filter,
    owner_column_text,
    owner_tooltip_text,
)
from src.utils.windows_files import ExternalDrive

FILES = {
    r"C:\Program Files\LGHUB\lghub_agent.exe": ("Logitech, Inc.", "LGHUB Agent"),
    r"C:\Program Files\Seagate\Toolkit\Toolkit.exe": ("Seagate Technology LLC", "Seagate Toolkit"),
    r"C:\Program Files\Google\Chrome\chrome.exe": ("Google LLC", "Google Chrome"),
    r"C:\Windows\System32\svchost.exe": ("Microsoft Corporation", "Host Process for Windows Services"),
    r"N:\tools\server.exe": ("", ""),
}
DRIVES = {"N:": ExternalDrive(letter="N:", name="Seagate BUP BK", bus="USB")}


def make_resolver():
    return OwnerResolver(
        file_details=lambda path: FILES.get(path, ("", "")),
        external_drives=lambda: DRIVES,
    )


def resolve(process, pid, path, services=()):
    resolver = make_resolver()
    resolver.refresh()
    return resolver.resolve(process, pid, path, list(services))


def test_device_maker_found_by_company_name():
    maker = find_device_maker("Logitech, Inc.", "LGHUB Agent")
    assert maker is not None
    assert maker.group == "mouse and keyboard"


def test_device_maker_needs_whole_word():
    # "Intelligent Systems" must not count as Intel
    assert find_device_maker("Intelligent Systems Ltd", "Some tool") is None


def test_logitech_agent_is_device_software():
    info = resolve("lghub_agent.exe", 100, r"C:\Program Files\LGHUB\lghub_agent.exe")
    assert info.kind == "device"
    assert info.label == "LGHUB Agent"
    assert info.maker == "Logitech, Inc."
    assert "Safe to release" in info.safety


def test_drive_software_gets_drive_safety_line():
    info = resolve("Toolkit.exe", 101, r"C:\Program Files\Seagate\Toolkit\Toolkit.exe")
    assert info.kind == "device"
    assert "backup" in info.safety.lower()


def test_svchost_shows_its_windows_services():
    info = resolve("svchost.exe", 200, r"C:\Windows\System32\svchost.exe", ["DNS Client", "DHCP Client"])
    assert info.kind == "service"
    assert info.label == "DNS Client, DHCP Client"


def test_many_services_are_shortened():
    info = resolve("svchost.exe", 200, r"C:\Windows\System32\svchost.exe", ["A", "B", "C", "D"])
    assert info.label == "A, B +2 more"


def test_ordinary_program_is_an_app():
    info = resolve("chrome.exe", 300, r"C:\Program Files\Google\Chrome\chrome.exe")
    assert info.kind == "app"
    assert info.label == "Google Chrome"
    assert info.drive is None


def test_program_on_external_drive_is_flagged():
    info = resolve("server.exe", 400, r"N:\tools\server.exe")
    assert info.kind == "app"
    assert info.label == "server.exe"
    assert info.drive == DRIVES["N:"]


def test_windows_kernel_is_system():
    info = resolve("System", 4, "")
    assert info.kind == "system"


def test_hidden_process_is_unknown():
    info = resolve("Unknown", 500, "")
    assert info.kind == "unknown"
    assert "administrator" in info.label


def test_file_details_are_read_once_per_program():
    calls = []

    def details(path):
        calls.append(path)
        return FILES.get(path, ("", ""))

    resolver = OwnerResolver(file_details=details, external_drives=lambda: {})
    resolver.refresh()
    path = r"C:\Program Files\Google\Chrome\chrome.exe"
    for pid in range(10):
        resolver.resolve("chrome.exe", pid, path, [])
    assert calls == [path]


def test_column_text_names_the_type():
    info = resolve("lghub_agent.exe", 100, r"C:\Program Files\LGHUB\lghub_agent.exe")
    assert owner_column_text(info) == "LGHUB Agent (device software)"


def test_column_text_mentions_external_drive():
    info = resolve("server.exe", 400, r"N:\tools\server.exe")
    assert owner_column_text(info) == "server.exe (app, on drive N:)"


def test_column_text_shortens_the_name_but_keeps_the_type():
    info = resolve("svchost.exe", 200, r"C:\Windows\System32\svchost.exe", ["Internet Connection Sharing (ICS)"])
    text = owner_column_text(info, max_chars=30)
    assert text.endswith(" (Windows service)")
    assert text.startswith("Internet Co")
    assert "\u2026" in text
    assert len(text) <= 30
    assert owner_column_text(info) == "Internet Connection Sharing (ICS) (Windows service)"


def test_tooltip_has_maker_file_drive_and_safety():
    info = resolve("lghub_agent.exe", 100, r"C:\Program Files\LGHUB\lghub_agent.exe")
    text = owner_tooltip_text(info)
    assert "Made by: Logitech, Inc." in text
    assert r"File: C:\Program Files\LGHUB\lghub_agent.exe" in text
    assert info.safety in text

    on_drive = owner_tooltip_text(resolve("server.exe", 400, r"N:\tools\server.exe"))
    assert "Runs from drive N: (Seagate BUP BK, USB)" in on_drive


def test_owner_filters():
    device = resolve("lghub_agent.exe", 100, r"C:\Program Files\LGHUB\lghub_agent.exe")
    service = resolve("svchost.exe", 200, r"C:\Windows\System32\svchost.exe", ["DNS Client"])
    on_drive = resolve("server.exe", 400, r"N:\tools\server.exe")

    assert OWNER_FILTERS[0] == "All owners"
    assert all(matches_owner_filter(i, "All owners") for i in (device, service, on_drive))
    assert matches_owner_filter(device, "Device software")
    assert not matches_owner_filter(service, "Device software")
    assert matches_owner_filter(service, "Windows services")
    assert matches_owner_filter(on_drive, "Apps")
    assert matches_owner_filter(on_drive, "Runs from external drive")
    assert not matches_owner_filter(device, "Runs from external drive")
    assert matches_owner_filter(None, "All owners")
    assert not matches_owner_filter(None, "Apps")


def test_owner_column_text_keeps_type_when_it_fits():
    info = OwnerInfo(kind=OWNER_SERVICE, label="Internet Connection Sharing")
    text = owner_column_text(info, max_chars=40)
    assert text.endswith("(Windows service)")
    assert len(text) <= 40


def test_owner_column_text_fits_narrow_column_even_without_room_for_type():
    info = OwnerInfo(kind=OWNER_SERVICE, label="Internet Connection Sharing")
    text = owner_column_text(info, max_chars=12)
    assert len(text) == 12
    assert text.endswith("…")
