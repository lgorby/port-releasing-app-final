"""
Dynamic Ports - The Windows dynamic (ephemeral) port range, read once.

A dynamic port is a number that programs and the system pick when they start. The range
comes from `netsh int ipv4 show dynamicport` (no admin rights needed). If the output
cannot be read or does not make sense, the fallback range 49152-65535 is used.
Nothing is saved to disk.
"""

import re
import subprocess
from functools import lru_cache
from typing import Callable, Dict, Optional, Tuple

PROTOCOLS = ("TCP", "UDP")
FALLBACK_RANGE: Tuple[int, int] = (49152, 65535)
MAX_PORT = 65535

_START_RE = re.compile(r"Start Port\s*:\s*(\S+)")
_COUNT_RE = re.compile(r"Number of Ports\s*:\s*(\S+)")
_NETSH_TIMEOUT_SECONDS = 5

Runner = Callable[[str], str]


def parse_dynamic_range(text: str) -> Optional[Tuple[int, int]]:
    """Return (first, last) port of a netsh dynamic range, or None if the text is not usable."""
    start_match = _START_RE.search(text)
    count_match = _COUNT_RE.search(text)
    if not start_match or not count_match:
        return None
    try:
        start = int(start_match.group(1))
        count = int(count_match.group(1))
    except ValueError:
        return None
    end = start + count - 1
    if start < 0 or count < 1 or end > MAX_PORT:
        return None
    return start, end


def _run_netsh(protocol: str) -> str:
    """Run netsh for one protocol and return its text output. Raises OSError if netsh cannot run."""
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # no console window on Windows
    result = subprocess.run(
        ["netsh", "int", "ipv4", "show", "dynamicport", protocol.lower()],
        capture_output=True,
        text=True,
        timeout=_NETSH_TIMEOUT_SECONDS,
        creationflags=flags,
        check=False,
    )
    return result.stdout


def read_dynamic_ranges(runner: Runner = _run_netsh) -> Dict[str, Tuple[int, int]]:
    """Return {"TCP": (first, last), "UDP": (first, last)}, using the fallback for any protocol that fails."""
    ranges: Dict[str, Tuple[int, int]] = {}
    for protocol in PROTOCOLS:
        try:
            parsed = parse_dynamic_range(runner(protocol))
        except (OSError, subprocess.SubprocessError):
            parsed = None
        ranges[protocol] = parsed or FALLBACK_RANGE
    return ranges


@lru_cache(maxsize=1)
def get_dynamic_ranges() -> Dict[str, Tuple[int, int]]:
    """The ranges for this run: read on first use, then kept in memory."""
    return read_dynamic_ranges()


def is_dynamic_port(port: int, protocol: str, ranges: Dict[str, Tuple[int, int]]) -> bool:
    """True when the port number lies inside the dynamic range for its protocol."""
    bounds = ranges.get(protocol.upper())
    if bounds is None:
        return False
    first, last = bounds
    return first <= port <= last
