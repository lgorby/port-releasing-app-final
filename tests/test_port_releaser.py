"""Tests for the release fallback: on Windows a release must stop only the one PID, never every process with a name."""

import pytest

from src.services.port_releaser import PortReleaser


@pytest.fixture
def windows_releaser(monkeypatch):
    """A releaser set to Windows that records each command and reports every command as failed."""
    releaser = PortReleaser()
    releaser.os_type = "windows"
    attempted = []

    def fake_execute(cmd):
        attempted.append(cmd)
        return False, "access denied", cmd

    monkeypatch.setattr(releaser, "_execute_command", fake_execute)
    releaser.attempted = attempted
    return releaser


@pytest.mark.parametrize("name", ["svchost.exe", "python.exe", "System", "", "lsass.exe"])
def test_windows_alternative_3_never_builds_an_image_name_kill(windows_releaser, name):
    windows_releaser._alternative_3(4242, name)
    assert windows_releaser.attempted == ["taskkill /F /PID 4242"]
    assert all("/IM" not in cmd for cmd in windows_releaser.attempted)


def test_windows_release_fallback_never_builds_an_image_name_kill(windows_releaser):
    success, _message, tried = windows_releaser.release(4242, "svchost.exe")
    assert success is False
    assert tried, "the fallback should have tried at least one command"
    assert all("/IM" not in cmd for cmd in tried)
    assert all(cmd.endswith(" 4242") for cmd in tried), tried


def test_windows_release_uses_the_pid_in_every_kill_step(windows_releaser):
    windows_releaser.release(4242, "python.exe")
    assert all("/PID 4242" in cmd for cmd in windows_releaser.attempted), windows_releaser.attempted
