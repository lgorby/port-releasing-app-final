"""
Release Wording - The plain sentences for the Port List side panel and the release question.

One place for the words, so the panel and the confirm card always agree.
Risk levels come from the classifier: "safe", "caution", "critical".
"""

from typing import Any, Dict, List, Optional

# Risk level -> plain sentence for the side panel
RISK_SENTENCES: Dict[str, str] = {
    "safe": "Safe to release",
    "caution": "Caution: check before releasing",
    "critical": "Critical: releasing may break something important",
}

# Risk level -> the sentence under the release question (the risk is named before the button)
CONFIRM_WORDING: Dict[str, str] = {
    "safe": "Safe. Nothing else should depend on this port.",
    "caution": "Caution: this may affect other programs.",
    "critical": "Critical: releasing may break something important. Only continue if you know what this program does.",
}

_UNKNOWN_CONFIRM = "Check before releasing."


def release_confirm_lines(port: Dict[str, Any], level: Optional[str]) -> List[str]:
    """The text of the inline release card: the question, the risk, and the owner's safety line if any."""
    owner = port.get("owner")
    lines = [
        f"Release port {port.get('port', '?')} ({port.get('process') or 'Unknown'})?",
        CONFIRM_WORDING.get(level, _UNKNOWN_CONFIRM),
    ]
    if owner and owner.safety:
        lines.append(owner.safety)
    return lines


def release_button_text(level: Optional[str]) -> str:
    """Safe ports get "Release"; anything riskier, or unknown, says "Release anyway"."""
    return "Release" if level == "safe" else "Release anyway"


# Short risk names for the lists of several ports
RISK_LABELS: Dict[str, str] = {"safe": "Safe", "caution": "Caution", "critical": "Critical"}
_RISK_RANK = {"safe": 0, "caution": 1, "critical": 2}
UNKNOWN_RISK_LABEL = "Caution (unknown)"
MAX_LISTED_PORTS = 8  # The card lists this many ports, then says how many more


def worst_level(levels: List[Optional[str]]) -> Optional[str]:
    """The most serious level in the list. An unknown level counts as caution."""
    ranked = [level if level in _RISK_RANK else "caution" for level in levels]
    return max(ranked, key=lambda level: _RISK_RANK[level], default=None)


def batch_confirm_lines(ports: List[Dict[str, Any]], levels: List[Optional[str]]) -> List[str]:
    """The text of the inline card when several ports are selected."""
    lines = [f"Release {len(ports)} ports?"]
    for port, level in list(zip(ports, levels))[:MAX_LISTED_PORTS]:
        name = port.get("process") or "Unknown"
        # An unknown level is counted as caution (see worst_level), so the row says so too
        lines.append(f"Port {port.get('port', '?')} ({name}): {RISK_LABELS.get(level, UNKNOWN_RISK_LABEL)}")
    if len(ports) > MAX_LISTED_PORTS:
        lines.append(f"and {len(ports) - MAX_LISTED_PORTS} more")
    lines.append(CONFIRM_WORDING.get(worst_level(levels), _UNKNOWN_CONFIRM))
    return lines


def release_many_button_text(levels: List[Optional[str]], count: int) -> str:
    """"Release 3 ports" when all are safe, otherwise "Release 3 ports anyway"."""
    if all(level == "safe" for level in levels):
        return f"Release {count} ports"
    return f"Release {count} ports anyway"
