"""
Filter Rules - which Port List filters sit behind the "Filters" button.

The main screen shows Search, Owner and Risk. The other filters are "secondary": they sit behind one
button, and the button shows how many of them are set, so a hidden filter never changes the list silently.
"""

from typing import Dict

# Secondary filter key -> the value that means "do nothing" for it
SECONDARY_FILTER_DEFAULTS: Dict[str, str] = {
    "protocol": "All",
    "interface": "All",
    "time": "All time",
    "category": "All Categories",
    "favorites": "All Ports",
}


def count_set_secondary_filters(values: Dict[str, str]) -> int:
    """How many secondary filters are not at their default. A missing key counts as default."""
    return sum(
        1
        for key, default in SECONDARY_FILTER_DEFAULTS.items()
        if values.get(key, default) != default
    )
