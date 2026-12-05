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
