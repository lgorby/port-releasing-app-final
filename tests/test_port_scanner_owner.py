"""The scanner attaches an owner to every port."""

import socket
from collections import namedtuple

import psutil
import pytest

from src.services import port_scanner as scanner_module
from src.services.owner_resolver import OwnerInfo, OwnerResolver
from src.services.port_scanner import PortScanner

Address = namedtuple("Address", "ip port")
Connection = namedtuple("Connection", "laddr raddr status pid type")

FAKE_CONNECTIONS = [
    Connection(Address("127.0.0.1", 9010), None, "LISTEN", 4242, socket.SOCK_STREAM),
    Connection(Address("0.0.0.0", 5353), None, "NONE", 4, socket.SOCK_DGRAM),
]


class CountingResolver(OwnerResolver):
    def __init__(self):
        super().__init__(file_details=lambda path: ("", ""), external_drives=lambda: {})
        self.refreshes = 0

    def refresh(self):
        self.refreshes += 1
        super().refresh()


@pytest.fixture
def fake_connections(monkeypatch):
    monkeypatch.setattr(scanner_module.psutil, "net_connections", lambda kind="all": FAKE_CONNECTIONS)

    def no_such_process(pid):
        raise psutil.NoSuchProcess(pid)

    monkeypatch.setattr(scanner_module.psutil, "Process", no_such_process)


def test_every_scanned_port_has_an_owner(fake_connections):
    resolver = CountingResolver()
    ports = PortScanner(owner_resolver=resolver).scan()

    assert resolver.refreshes == 1
    assert [port["port"] for port in ports] == [5353, 9010]
    assert all(isinstance(port["owner"], OwnerInfo) for port in ports)
    owners = {port["port"]: port["owner"].kind for port in ports}
    assert owners == {5353: "system", 9010: "unknown"}


def test_scanner_works_without_owner_resolver(fake_connections):
    ports = PortScanner().scan()
    assert len(ports) == 2
    assert all(port["owner"] is None for port in ports)
