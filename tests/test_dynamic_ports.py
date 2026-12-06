"""Tests for the Windows dynamic port range (netsh output, fallback, lookup)."""

import subprocess

from src.services.dynamic_ports import (
    FALLBACK_RANGE,
    is_dynamic_port,
    parse_dynamic_range,
    read_dynamic_ranges,
)

TCP_OUTPUT = (
    "Protocol tcp Dynamic Port Range\n"
    "---------------------------------\n"
    "Start Port      : 1024\n"
    "Number of Ports : 64511\n"
)
UDP_OUTPUT = (
    "Protocol udp Dynamic Port Range\n"
    "---------------------------------\n"
    "Start Port      : 49152\n"
    "Number of Ports : 16384\n"
)


def _runner_from(outputs):
    return lambda protocol: outputs[protocol]


def test_parse_sample_tcp_range():
    assert parse_dynamic_range(TCP_OUTPUT) == (1024, 65534)


def test_parse_sample_udp_range():
    assert parse_dynamic_range(UDP_OUTPUT) == (49152, 65535)


def test_missing_line_gives_none():
    assert parse_dynamic_range("Start Port      : 1024\n") is None


def test_non_number_gives_none():
    text = "Start Port : 1024\nNumber of Ports : many\n"
    assert parse_dynamic_range(text) is None


def test_count_below_one_gives_none():
    text = "Start Port : 1024\nNumber of Ports : 0\n"
    assert parse_dynamic_range(text) is None


def test_end_above_65535_gives_none():
    text = "Start Port : 60000\nNumber of Ports : 10000\n"
    assert parse_dynamic_range(text) is None


def test_read_uses_fallback_per_protocol_when_one_fails():
    ranges = read_dynamic_ranges(_runner_from({"TCP": "garbage", "UDP": UDP_OUTPUT}))
    assert ranges["TCP"] == FALLBACK_RANGE
    assert ranges["UDP"] == (49152, 65535)


def test_read_uses_fallback_when_netsh_cannot_run():
    def no_netsh(protocol):
        raise FileNotFoundError("netsh")

    assert read_dynamic_ranges(no_netsh) == {"TCP": FALLBACK_RANGE, "UDP": FALLBACK_RANGE}


def test_read_uses_fallback_on_timeout():
    def slow(protocol):
        raise subprocess.TimeoutExpired(cmd="netsh", timeout=5)

    assert read_dynamic_ranges(slow) == {"TCP": FALLBACK_RANGE, "UDP": FALLBACK_RANGE}


def test_read_gives_sample_ranges_when_both_work():
    ranges = read_dynamic_ranges(_runner_from({"TCP": TCP_OUTPUT, "UDP": UDP_OUTPUT}))
    assert ranges == {"TCP": (1024, 65534), "UDP": (49152, 65535)}


def test_tcp_5353_is_inside_tcp_range_and_udp_5353_is_not_inside_udp_range():
    ranges = {"TCP": (1024, 65534), "UDP": (49152, 65535)}
    assert is_dynamic_port(5353, "TCP", ranges) is True
    assert is_dynamic_port(5353, "UDP", ranges) is False


def test_is_dynamic_port_unknown_protocol_is_false():
    assert is_dynamic_port(50000, "SCTP", {"TCP": (1024, 65534)}) is False
