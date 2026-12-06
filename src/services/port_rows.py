"""
Port Rows - The text and sort rules for one row of the port list. No screen, no system calls.

Used by the port list view (src/views/port_list.py) to fill the table. Every rule here was
copied from the old row builder, so the table shows the same text and sorts the same way.
"""

from dataclasses import dataclass
from typing import Any, Dict, FrozenSet, List, Optional, Tuple

from .owner_resolver import owner_column_text

RISK_ORDER = {"safe": 0, "caution": 1, "critical": 2}

# Row tags for the Treeview: one per risk, plus the favourite star and the group header
TAG_SAFE = "safe"
TAG_CAUTION = "caution"
TAG_CRITICAL = "critical"
TAG_STAR = "star"
TAG_GROUP = "group"

STAR_ON = "★"   # filled star
STAR_OFF = "☆"  # empty star


def risk_tag(level: Optional[str]) -> str:
    """The row tag for a risk level. Anything unknown gets the safe tag."""
    if level == "caution":
        return TAG_CAUTION
    if level == "critical":
        return TAG_CRITICAL
    return TAG_SAFE


def star_text(is_favorite: bool) -> str:
    """The text of the star column."""
    return STAR_ON if is_favorite else STAR_OFF


def age_text(create_time: float, now: float) -> str:
    """How long a process has run, as the list shows it ("3d 4h", "2h 5m", "7m", "< 1m").

    Zero or missing start time gives "--".
    """
    if not create_time:
        return "--"
    elapsed = max(0.0, now - create_time)
    minutes = int(elapsed // 60)
    hours = int(elapsed // 3600)
    days = int(elapsed // 86400)
    if days > 0:
        remaining_hours = (int(elapsed) % 86400) // 3600
        return f"{days}d {remaining_hours}h"
    if hours > 0:
        remaining_mins = (int(elapsed) % 3600) // 60
        return f"{hours}h {remaining_mins}m"
    if minutes > 0:
        return f"{minutes}m"
    return "< 1m"


def connection_text(port: Dict[str, Any]) -> str:
    """"1", or "3 (2)" when two of the connections are established."""
    count = port.get("connection_count", 1)
    established = port.get("established_count", 0)
    if established > 0:
        return f"{count} ({established})"
    return str(count)


def process_text(port: Dict[str, Any], category_name: Optional[str] = None) -> str:
    """The Process cell: the program name, then the service names in brackets, then the custom category."""
    text = port.get("process", "")
    services = port.get("service_names", [])
    if services:
        if len(services) <= 2:
            text = f"{text} [{', '.join(services)}]"
        else:
            shown = ", ".join(services[:2])
            text = f"{text} [{shown}, +{len(services) - 2} more]"
    if category_name:
        text = f"{text} [{category_name}]"
    return text


def status_text(
    risk: str,
    cve_id: Optional[str] = None,
    conflict: Optional[str] = None,
    suspicious: bool = False,
) -> str:
    """The "Safe to release?" cell text. Priority: vulnerability, then conflict, then suspicious, then risk.

    conflict is "conflict" (a real clash), "time_wait" (a socket state issue), or None.
    """
    shown_risk = risk.capitalize()
    if cve_id:
        return f"!!! {cve_id}"
    if conflict == "conflict":
        return f"! Conflict [{shown_risk}]"
    if conflict == "time_wait":
        return f"~ TIME_WAIT [{shown_risk}]"
    if suspicious:
        return f"⚠ Suspicious [{shown_risk}]"
    return shown_risk


def owner_text(owner: Any, max_chars: Optional[int] = None) -> str:
    """The Owner cell text (same rule as the old list, see owner_column_text)."""
    return owner_column_text(owner, max_chars=max_chars)


def sort_key(
    port: Dict[str, Any],
    column: Optional[str],
    favorite_ports: FrozenSet[int],
    risk: Optional[str] = None,
    owner_text_value: str = "",
) -> Tuple[int, Any]:
    """The sort key for one port. Favourites always come first, then the column.

    column is the data key used by the list ("port", "pid", "connection_count", "process_create_time",
    a string field, "_risk" or "_owner"). None sorts by port number.
    """
    port_num = port.get("port", 0)
    is_fav = 0 if port_num in favorite_ports else 1
    if column == "_risk":
        secondary: Any = RISK_ORDER.get(risk or "safe", 0)
    elif column == "_owner":
        secondary = owner_text_value.lower()
    elif column == "process_create_time":
        # Earliest start time (longest running) first when ascending
        secondary = port.get(column, 0) or 0
    elif column in ("port", "pid", "connection_count"):
        secondary = port.get(column, 0) or 0
    elif column:
        secondary = str(port.get(column, "")).lower()
    else:
        secondary = port_num
    return (is_fav, secondary)


@dataclass(frozen=True)
class TreeRow:
    """One row of the table: the port, its cell texts by column key, and what sorting needs."""

    port: Dict[str, Any]
    values: Dict[str, str]
    risk: str
    owner_text: str
    is_favorite: bool


def build_row(
    port: Dict[str, Any],
    *,
    risk: str,
    owner_text: str,
    is_favorite: bool,
    now: float,
    category_name: Optional[str] = None,
    cve_id: Optional[str] = None,
    conflict: Optional[str] = None,
    suspicious: bool = False,
) -> TreeRow:
    """Build one table row: every cell text, from the port and the level the classifier gave it."""
    values = {
        "star": star_text(is_favorite),
        "port": str(port.get("port", "")),
        "protocol": str(port.get("protocol", "")),
        "process": process_text(port, category_name),
        "owner": owner_text,
        "pid": str(port.get("pid", "")),
        "age": age_text(port.get("process_create_time", 0), now),
        "connections": connection_text(port),
        "status": status_text(risk, cve_id, conflict, suspicious),
    }
    return TreeRow(port=port, values=values, risk=risk, owner_text=owner_text, is_favorite=is_favorite)


def sort_rows(
    rows: List["TreeRow"],
    column: Optional[str],
    favorites: FrozenSet[int],
    ascending: bool = True,
) -> List["TreeRow"]:
    """Sort rows by a column, keeping favourites at the top in BOTH directions (decided by the user).

    The direction is applied to the column part only; favourites are sorted on their own and placed first.
    """
    reverse = not ascending

    def column_value(row: "TreeRow") -> Any:
        return sort_key(row.port, column, favorites, risk=row.risk, owner_text_value=row.owner_text)[1]

    favorite_rows = [row for row in rows if row.port.get("port", 0) in favorites]
    other_rows = [row for row in rows if row.port.get("port", 0) not in favorites]
    return (sorted(favorite_rows, key=column_value, reverse=reverse)
            + sorted(other_rows, key=column_value, reverse=reverse))


ELLIPSIS = "…"


def fit_text(text: str, width_px: float, measure) -> str:
    """The text, cut and ending in "…" when it is wider than width_px. measure(text) gives its width in pixels."""
    if measure(text) <= width_px:
        return text
    lo, hi = 0, len(text)  # find the longest cut that still fits with the "…" mark
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if measure(text[:mid].rstrip() + ELLIPSIS) <= width_px:
            lo = mid
        else:
            hi = mid - 1
    return text[:lo].rstrip() + ELLIPSIS


def count_text(total: int, selected: int) -> str:
    """The result line under the filters, e.g. "1 port found (1 selected)" or "154 ports found"."""
    noun = "port found" if total == 1 else "ports found"
    if selected == 0:
        return f"{total} {noun}"
    return f"{total} {noun} ({selected} selected)"


GROUP_RISK_LABELS = (("critical", "critical"), ("caution", "caution"), ("safe", "safe"))


def group_cell_texts(
    process_name: str,
    port_count: int,
    pid_count: int,
    service_names: List[str],
    owner_label: Optional[str],
    total_connections: int,
    risk_counts: Dict[str, int],
) -> Dict[str, str]:
    """The cell texts of a program's parent row in the grouped view.

    Copied from the old group header: "name (N ports)", then up to three service names (then "+N more"),
    then "| N instances" when the program runs as several processes. The owner goes in its own column,
    and only when it is not a Windows service (the services are already in the name).
    """
    name = f"{process_name} ({port_count} port{'s' if port_count != 1 else ''})"
    if service_names:
        if len(service_names) <= 3:
            name += f" - {', '.join(service_names)}"
        else:
            shown = ", ".join(service_names[:3])
            name += f" - {shown}, +{len(service_names) - 3} more"
    if pid_count > 1:
        name += f" | {pid_count} instances"
    parts = [f"{risk_counts.get(level, 0)} {label}" for level, label in GROUP_RISK_LABELS if risk_counts.get(level, 0)]
    return {
        "star": "",
        "port": "",
        "protocol": "",
        "process": name,
        "owner": owner_label or "",
        "pid": "",
        "age": "",
        "connections": f"{total_connections} conn",
        "status": ", ".join(parts),
    }
