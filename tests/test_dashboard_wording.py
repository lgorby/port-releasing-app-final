"""Tests for the wording of the Dashboard's critical-ports summary."""

from src.views.dashboard import critical_summary_title


def test_one_critical_port_is_singular():
    assert critical_summary_title(1) == "1 Critical port"


def test_many_critical_ports_are_plural():
    assert critical_summary_title(50) == "50 Critical ports"


def test_zero_critical_ports_is_plural():
    assert critical_summary_title(0) == "0 Critical ports"
