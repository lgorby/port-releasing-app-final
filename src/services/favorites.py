"""
Favorites Service - Manages favorite ports for quick access.

Allows users to mark ports as favorites, persisting across sessions.
Favorites are stored by port number (not specific connection instance).
"""

import json
import os
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field, asdict
from datetime import datetime


@dataclass
class FavoritePort:
    """A favorited port entry."""
    port: int
    added_at: str = field(default_factory=lambda: datetime.now().isoformat())
    notes: str = ""  # Optional user notes
    protocol: Optional[str] = None  # Optional protocol (TCP/UDP) - None means both

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "FavoritePort":
        """Create from dictionary."""
        return cls(
            port=data["port"],
            added_at=data.get("added_at", datetime.now().isoformat()),
            notes=data.get("notes", ""),
            protocol=data.get("protocol"),
        )


@dataclass
class FavoriteCategory:
    """A favorited category entry (e.g., risk levels)."""
    category_type: str  # Type of category (e.g., "risk_level")
    category_id: str  # ID of the category (e.g., "safe", "caution", "critical")
    name: str  # Display name
    is_default: bool = False  # Whether this is a default non-removable category
    added_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "FavoriteCategory":
        """Create from dictionary."""
        return cls(
            category_type=data["category_type"],
            category_id=data["category_id"],
            name=data["name"],
            is_default=data.get("is_default", False),
            added_at=data.get("added_at", datetime.now().isoformat()),
        )


class FavoritesService:
    """Service for managing favorite ports with persistent storage."""

    FAVORITES_FILE = ".port_favorites.json"
    DEFAULT_CATEGORIES = [
        {"category_id": "safe", "name": "Safe"},
        {"category_id": "caution", "name": "Caution"},
        {"category_id": "critical", "name": "Critical"},
    ]

    def __init__(self, storage_path: Optional[str] = None):
        """Initialize the favorites service.

        Args:
            storage_path: Optional path to store favorites file.
                         Defaults to current directory.
        """
        self.storage_path = storage_path or os.getcwd()
        self.favorites_file = os.path.join(self.storage_path, self.FAVORITES_FILE)
        self.favorites: Dict[int, FavoritePort] = {}  # port -> FavoritePort
        self.favorite_categories: Dict[str, FavoriteCategory] = {}  # category_id -> FavoriteCategory
        self._load()
        self._ensure_default_categories()

    def _load(self):
        """Load favorites from file."""
        if os.path.exists(self.favorites_file):
            try:
                with open(self.favorites_file, "r") as f:
                    data = json.load(f)
                    for port_data in data.get("favorites", []):
                        fav = FavoritePort.from_dict(port_data)
                        self.favorites[fav.port] = fav
                    for category_data in data.get("categories", []):
                        cat = FavoriteCategory.from_dict(category_data)
                        self.favorite_categories[cat.category_id] = cat
            except (json.JSONDecodeError, IOError):
                # Start fresh if file is corrupted
                self.favorites = {}
                self.favorite_categories = {}

    def _save(self):
        """Save favorites to file."""
        try:
            data = {
                "favorites": [fav.to_dict() for fav in self.favorites.values()],
                "categories": [cat.to_dict() for cat in self.favorite_categories.values()],
                "updated_at": datetime.now().isoformat(),
            }
            with open(self.favorites_file, "w") as f:
                json.dump(data, f, indent=2)
        except IOError:
            pass  # Silently fail on write errors

    def _ensure_default_categories(self):
        """Ensure default risk level categories exist."""
        for cat_def in self.DEFAULT_CATEGORIES:
            cat_id = cat_def["category_id"]
            if cat_id not in self.favorite_categories:
                cat = FavoriteCategory(
                    category_type="risk_level",
                    category_id=cat_id,
                    name=cat_def["name"],
                    is_default=True,
                )
                self.favorite_categories[cat_id] = cat
        self._save()

    def add_favorite(self, port: int, notes: str = "", protocol: Optional[str] = None) -> FavoritePort:
        """Add a port to favorites.

        Args:
            port: Port number to favorite
            notes: Optional notes about the port
            protocol: Optional protocol (TCP/UDP). None means both.

        Returns:
            The created FavoritePort entry
        """
        fav = FavoritePort(port=port, notes=notes, protocol=protocol)
        self.favorites[port] = fav
        self._save()
        return fav

    def remove_favorite(self, port: int) -> bool:
        """Remove a port from favorites.

        Args:
            port: Port number to remove

        Returns:
            True if port was removed, False if it wasn't a favorite
        """
        if port in self.favorites:
            del self.favorites[port]
            self._save()
            return True
        return False

    def toggle_favorite(self, port: int) -> bool:
        """Toggle favorite status of a port.

        Args:
            port: Port number to toggle

        Returns:
            True if port is now a favorite, False if it was removed
        """
        if self.is_favorite(port):
            self.remove_favorite(port)
            return False
        else:
            self.add_favorite(port)
            return True

    def is_favorite(self, port: int) -> bool:
        """Check if a port is a favorite.

        Args:
            port: Port number to check

        Returns:
            True if port is a favorite
        """
        return port in self.favorites

    def get_favorite(self, port: int) -> Optional[FavoritePort]:
        """Get favorite entry for a port.

        Args:
            port: Port number to get

        Returns:
            FavoritePort if exists, None otherwise
        """
        return self.favorites.get(port)

    def get_all_favorites(self) -> List[FavoritePort]:
        """Get all favorite ports.

        Returns:
            List of all FavoritePort entries, sorted by port number
        """
        return sorted(self.favorites.values(), key=lambda f: f.port)

    def get_favorite_port_numbers(self) -> set:
        """Get set of all favorite port numbers.

        Returns:
            Set of port numbers that are favorites
        """
        return set(self.favorites.keys())

    def get_all_favorite_categories(self) -> List[FavoriteCategory]:
        """Get all favorite categories (risk levels, etc.).

        Returns:
            List of all FavoriteCategory entries
        """
        return sorted(self.favorite_categories.values(), key=lambda c: c.name)

    def is_category_default(self, category_id: str) -> bool:
        """Check if a category is a default non-removable category.

        Args:
            category_id: ID of the category

        Returns:
            True if category is default, False otherwise
        """
        cat = self.favorite_categories.get(category_id)
        return cat.is_default if cat else False

    def remove_favorite_category(self, category_id: str) -> bool:
        """Remove a favorite category (only if not default).

        Args:
            category_id: ID of the category to remove

        Returns:
            True if removed, False if it's default or doesn't exist
        """
        if category_id in self.favorite_categories:
            cat = self.favorite_categories[category_id]
            # Prevent removal of default categories
            if cat.is_default:
                return False
            del self.favorite_categories[category_id]
            self._save()
            return True
        return False

    def update_notes(self, port: int, notes: str) -> bool:
        """Update notes for a favorite port.

        Args:
            port: Port number
            notes: New notes

        Returns:
            True if updated, False if port isn't a favorite
        """
        if port in self.favorites:
            self.favorites[port].notes = notes
            self._save()
            return True
        return False

    def get_inactive_favorites(self, active_ports: List[int]) -> List[FavoritePort]:
        """Get favorites that are not currently active.

        Args:
            active_ports: List of currently active port numbers

        Returns:
            List of FavoritePort entries for inactive favorites
        """
        active_set = set(active_ports)
        return [fav for fav in self.favorites.values() if fav.port not in active_set]

    def clear_all(self):
        """Remove all favorites."""
        self.favorites.clear()
        self._save()

    def count(self) -> int:
        """Get count of favorite ports.

        Returns:
            Number of favorite ports
        """
        return len(self.favorites)
