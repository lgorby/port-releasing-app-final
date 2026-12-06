"""
Port List Style - The colours of the port table, for light and dark mode. Only colour values live here.

Values come from the palette in app_spec.txt (design_system). The table reads them; nothing else defines these colours.
A Treeview colours a whole row with one tag, so the favourite star cannot have its own colour: it shows in the row's text colour.
"""

from typing import Dict

from ..services.port_rows import TAG_CAUTION, TAG_CRITICAL, TAG_GROUP, TAG_SAFE

# Text colour of a risk, per mode
RISK_TEXT_COLORS: Dict[str, Dict[str, str]] = {
    "light": {TAG_SAFE: "#1B5E20", TAG_CAUTION: "#FF9800", TAG_CRITICAL: "#F44336"},
    "dark": {TAG_SAFE: "#4CAF50", TAG_CAUTION: "#FFB74D", TAG_CRITICAL: "#E57373"},
}

# Background of a program's header row in the grouped view, per mode (as today's group frame)
GROUP_BACKGROUND: Dict[str, str] = {"light": "#E3F2FD", "dark": "#1A3A5C"}


def tag_colors(mode: str) -> Dict[str, Dict[str, str]]:
    """Every tag and the option it sets for one mode ("light" or "dark"), e.g. {"safe": {"foreground": "#4CAF50"}}."""
    colors = {tag: {"foreground": colour} for tag, colour in RISK_TEXT_COLORS[mode].items()}
    colors[TAG_GROUP] = {"background": GROUP_BACKGROUND[mode]}
    return colors


# Table (ttk) colours per mode: field and text, heading, selected row, scrollbars. Read by apply_table_style().
TABLE_COLORS: Dict[str, Dict[str, str]] = {
    # field = the app's panel colour in each mode (CustomTkinter "gray86" / "gray17"), so the table is not a white box
    "light": {"field": "#DBDBDB", "text": "#1A1A1A", "heading": "#C2C2C2", "selected": "#3B8ED0",
              "selected_text": "#FFFFFF", "trough": "#D0D0D0", "thumb": "#9A9A9A"},
    "dark": {"field": "#2B2B2B", "text": "#DCE4EE", "heading": "#343638", "selected": "#1F6AA5",
             "selected_text": "#FFFFFF", "trough": "#1F1F1F", "thumb": "#565B5E"},
}

# The ttk theme that lets the colours above show (the default Windows theme ignores them)
TABLE_THEME = "clam"
TABLE_STYLE = "Port.Treeview"


def apply_table_style(style, mode: str) -> None:
    """Set the Treeview, its headings and its scrollbars to one mode's colours. style is a ttk.Style."""
    colors = TABLE_COLORS[mode]
    style.theme_use(TABLE_THEME)
    style.configure(TABLE_STYLE, background=colors["field"], fieldbackground=colors["field"],
                    foreground=colors["text"], bordercolor=colors["heading"], lightcolor=colors["field"],
                    darkcolor=colors["field"])
    style.map(TABLE_STYLE, background=[("selected", colors["selected"])],
              foreground=[("selected", colors["selected_text"])])
    style.configure(f"{TABLE_STYLE}.Heading", background=colors["heading"], foreground=colors["text"],
                    relief="flat")
    style.map(f"{TABLE_STYLE}.Heading", background=[("active", colors["trough"])])
    for orient in ("Vertical", "Horizontal"):
        name = f"Port.{orient}.TScrollbar"
        style.configure(name, background=colors["thumb"], troughcolor=colors["trough"],
                        bordercolor=colors["trough"], arrowcolor=colors["text"])
