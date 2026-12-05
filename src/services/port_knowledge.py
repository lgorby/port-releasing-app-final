"""
Port Knowledge - The offline table that says what a port is for, and the program notes.

Text only. Risk levels come from classifier.py and are never stored here.
Each table entry is keyed by (port, protocol) and carries the source it was checked against
and the date that source was read. See docs/specs/2026-12-05-port-insight-design.md.
Nothing here is read from or written to disk at run time.
"""

from dataclasses import dataclass
from typing import Dict, FrozenSet, List, Tuple

NOT_KNOWN = "Not known from the app yet."
CHECKED_DATE = "2026-12-05"

MS_PORTS_PAGE = (
    "https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/"
    "service-overview-and-network-port-requirements"
)
RFC_6762 = "https://www.rfc-editor.org/rfc/rfc6762"
RFC_4253 = "https://www.rfc-editor.org/rfc/rfc4253"
RFC_9110 = "https://www.rfc-editor.org/rfc/rfc9110"
RFC_2131 = "https://www.rfc-editor.org/rfc/rfc2131"
TAILSCALE_PORTS = "https://tailscale.com/kb/1082/firewall-ports"
MYSQL_OPTIONS = "https://dev.mysql.com/doc/refman/8.4/en/server-options.html"
POSTGRES_CONFIG = "https://www.postgresql.org/docs/current/runtime-config-connection.html"


SVCHOST_NOT_TO_RELEASE = (
    "• Don't release svchost ports to \"clean up\". Windows will often restart them, "
    "and some of the services are needed for networking and sign-in."
)


@dataclass(frozen=True)
class PortEntry:
    """What one (port, protocol) pair is for. Text only."""

    port: int
    protocol: str                 # "TCP" or "UDP"
    what_it_is: str
    usual_users: str
    source: str                   # URL the text was checked against
    checked: str                  # ISO date the source was read
    effect_on_close: str = NOT_KNOWN


# Port group notes: one note for several ports, shown for any of those ports (see port_insight.py)
PORT_GROUP_NOTES: List[Tuple[FrozenSet[int], str]] = [
    (frozenset({53, 67, 68, 137, 138, 139}),
     "• Ports 53, 67, 68 and 137–139 are used by Windows networking. Leave them alone."),
]

# Program notes, keyed by the program's file name in lower case (see port_insight.py)
PROGRAM_NOTES: Dict[str, str] = {
    "svchost.exe": SVCHOST_NOT_TO_RELEASE,
}

PORT_ENTRIES = [
    # what_it_is: a plain sentence about the port, resting on the quote named in the review request.
    # usual_users: NOT_KNOWN where the source does not say who uses the port.
    PortEntry(53, "UDP",
              "Port 53 is DNS: the DNS Server service answers requests that turn computer and website names into addresses.",
              NOT_KNOWN, MS_PORTS_PAGE, CHECKED_DATE),
    PortEntry(67, "UDP",
              "Port 67 is the DHCP server: it hands out network addresses to devices.",
              NOT_KNOWN, MS_PORTS_PAGE, CHECKED_DATE),
    PortEntry(68, "UDP",
              "Port 68 is the DHCP client: it receives a network address from the DHCP server.",
              NOT_KNOWN, RFC_2131, CHECKED_DATE),
    PortEntry(123, "UDP",
              NOT_KNOWN, NOT_KNOWN, MS_PORTS_PAGE, CHECKED_DATE),
    PortEntry(135, "TCP",
              NOT_KNOWN, NOT_KNOWN, MS_PORTS_PAGE, CHECKED_DATE),
    PortEntry(137, "UDP",
              "Port 137 is NetBIOS name lookup, an optional Windows service. Newer Windows can use port 445 instead.",
              NOT_KNOWN, MS_PORTS_PAGE, CHECKED_DATE),
    PortEntry(138, "UDP",
              "Port 138 is the NetBIOS datagram service, an optional Windows service. Newer Windows can use port 445 instead.",
              NOT_KNOWN, MS_PORTS_PAGE, CHECKED_DATE),
    PortEntry(139, "TCP",
              "Port 139 is the NetBIOS session service, an optional Windows service. Newer Windows can use port 445 instead.",
              NOT_KNOWN, MS_PORTS_PAGE, CHECKED_DATE),
    PortEntry(445, "TCP",
              NOT_KNOWN, NOT_KNOWN, MS_PORTS_PAGE, CHECKED_DATE),
    PortEntry(500, "UDP",
              "Port 500 is the IPsec key setup port (ISAKMP).",
              NOT_KNOWN, MS_PORTS_PAGE, CHECKED_DATE),
    PortEntry(1900, "UDP",
              "Port 1900 is the SSDP Discovery Service: it receives announcements from devices on the local network.",
              "Windows SSDP Discovery Service.", MS_PORTS_PAGE, CHECKED_DATE),
    PortEntry(3389, "TCP",
              "Port 3389 is Remote Desktop: it lets client devices use a virtual Windows desktop on this computer.",
              NOT_KNOWN, MS_PORTS_PAGE, CHECKED_DATE),
    PortEntry(3702, "UDP",
              "Port 3702 is used to find cached content on a client (BranchCache).",
              "Windows BranchCache.", MS_PORTS_PAGE, CHECKED_DATE),
    PortEntry(4500, "UDP",
              "Port 4500 is IPsec NAT traversal (NAT-T).",
              NOT_KNOWN, MS_PORTS_PAGE, CHECKED_DATE),
    PortEntry(5353, "UDP",
              "Port 5353 is mDNS: it looks up device names on the local network when there is no DNS server.",
              NOT_KNOWN, RFC_6762, CHECKED_DATE),
    PortEntry(41641, "UDP",
              "Port 41641 is where Tailscale listens for direct connections between your devices.",
              "Tailscale.", TAILSCALE_PORTS, CHECKED_DATE),
    PortEntry(22, "TCP",
              "Port 22 is where an SSH server normally listens for connections.",
              NOT_KNOWN, RFC_4253, CHECKED_DATE),
    PortEntry(80, "TCP",
              "Port 80 is the standard port for ordinary web (HTTP) traffic.",
              NOT_KNOWN, RFC_9110, CHECKED_DATE),
    PortEntry(443, "TCP",
              "Port 443 is the standard port for secure web (HTTPS) traffic.",
              NOT_KNOWN, RFC_9110, CHECKED_DATE),
    PortEntry(3306, "TCP",
              "Port 3306 is where a MySQL database server listens for connections.",
              NOT_KNOWN, MYSQL_OPTIONS, CHECKED_DATE),
    PortEntry(5432, "TCP",
              "Port 5432 is where a PostgreSQL database server listens for connections.",
              NOT_KNOWN, POSTGRES_CONFIG, CHECKED_DATE),
]
