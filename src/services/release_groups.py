"""
Release Groups - how the selected ports are split up for one release.

Pure logic, no window: one release per program (PID), and finding the rows that
match a list of ports again after the list has been refreshed.
"""

from typing import Any, Dict, List, Set


def group_targets_by_pid(ports: List[Dict[str, Any]]) -> Dict[int, List[Dict[str, Any]]]:
    """The ports grouped by the program (PID) that holds them, in selection order."""
    groups: Dict[int, List[Dict[str, Any]]] = {}
    for port in ports:
        groups.setdefault(port.get("pid", 0), []).append(port)
    return groups


def indices_of_ports(rows: List[Dict[str, Any]], ports: List[Dict[str, Any]]) -> Set[int]:
    """The positions in `rows` that match any of `ports` (same port number and PID)."""
    keys = {(port.get("port"), port.get("pid")) for port in ports}
    return {i for i, row in enumerate(rows) if (row.get("port"), row.get("pid")) in keys}
