"""Tests for the interface list the dropdown shows: built from the ports already scanned."""

from src.services.port_scanner import interfaces_from_ports


def test_interfaces_are_unique_and_sorted_localhost_first():
    ports = [
        {"ip": "192.168.1.5"}, {"ip": "127.0.0.1"}, {"ip": "0.0.0.0"},
        {"ip": "8.8.8.8"}, {"ip": "192.168.1.5"}, {"ip": ""}, {},
    ]
    assert interfaces_from_ports(ports) == ["127.0.0.1", "0.0.0.0", "192.168.1.5", "8.8.8.8"]


def test_no_ports_means_no_interfaces():
    assert interfaces_from_ports([]) == []
