"""The scanner attaches an owner to every port."""

from src.services.owner_resolver import OwnerInfo, OwnerResolver
from src.services.port_scanner import PortScanner


class CountingResolver(OwnerResolver):
    def __init__(self):
        super().__init__(file_details=lambda path: ("", ""), external_drives=lambda: {})
        self.refreshes = 0

    def refresh(self):
        self.refreshes += 1
        super().refresh()


def test_every_scanned_port_has_an_owner():
    resolver = CountingResolver()
    ports = PortScanner(owner_resolver=resolver).scan()
    assert resolver.refreshes == 1
    assert all(isinstance(port["owner"], OwnerInfo) for port in ports)


def test_scanner_works_without_owner_resolver():
    ports = PortScanner().scan()
    assert all(port["owner"] is None for port in ports)
