"""
Port List Style - The colours of the port table, for light and dark mode. Only colour values live here.

Values come from the palette in app_spec.txt (design_system). The table reads them; nothing else defines these colours.
A Treeview colours a whole row with one tag, so the favourite star cannot have its own colour: it shows in the row's text colour.
"""

from typing import Dict

from ..services.port_rows import TAG_CAUTION, TAG_CRITICAL, TAG_GROUP, TAG_SAFE

# Text colour of a risk, per mode
RISK_TEXT_COLORS: Dict[str, Dict[str, str]] = {
    "light": {TAG_SAFE: "#4CAF50", TAG_CAUTION: "#FF9800", TAG_CRITICAL: "#F44336"},
    "dark": {TAG_SAFE: "#81C784", TAG_CAUTION: "#FFB74D", TAG_CRITICAL: "#E57373"},
}

# Background of a program's header row in the grouped view, per mode (as today's group frame)
GROUP_BACKGROUND: Dict[str, str] = {"light": "#E3F2FD", "dark": "#1A3A5C"}


def tag_colors(mode: str) -> Dict[str, Dict[str, str]]:
    """Every tag and the option it sets for one mode ("light" or "dark"), e.g. {"safe": {"foreground": "#4CAF50"}}."""
    colors = {tag: {"foreground": colour} for tag, colour in RISK_TEXT_COLORS[mode].items()}
    colors[TAG_GROUP] = {"background": GROUP_BACKGROUND[mode]}
    return colors
