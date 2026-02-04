"""
Custom Categories Service - Allows users to create and manage custom port categories.

Provides functionality to create, edit, delete custom categories and assign ports
to them based on port number or process name patterns.
"""

import json
import os
import re
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict, field


@dataclass
class CategoryRule:
    """A rule for matching ports to a category."""
    rule_type: str  # "port", "port_range", "process"
    pattern: str  # Port number, "start-end" for range, or regex for process

    def matches(self, port_info: Dict[str, Any]) -> bool:
        """Check if this rule matches the given port info.

        Args:
            port_info: Dictionary with 'port' and 'process' keys

        Returns:
            True if the rule matches, False otherwise
        """
        if self.rule_type == "port":
            try:
                return port_info.get("port", 0) == int(self.pattern)
            except ValueError:
                return False

        elif self.rule_type == "port_range":
            try:
                parts = self.pattern.split("-")
                if len(parts) == 2:
                    start, end = int(parts[0]), int(parts[1])
                    port = port_info.get("port", 0)
                    return start <= port <= end
            except ValueError:
                pass
            return False

        elif self.rule_type == "process":
            try:
                process = port_info.get("process", "")
                # Support wildcard patterns (* and ?)
                regex_pattern = self.pattern.replace(".", r"\.").replace("*", ".*").replace("?", ".")
                return bool(re.match(regex_pattern, process, re.IGNORECASE))
            except re.error:
                return False

        return False


@dataclass
class CustomCategory:
    """A custom port category defined by the user."""
    id: str  # Unique identifier
    name: str  # Display name
    color: str  # Hex color code (e.g., "#FF5722")
    description: str = ""  # Optional description
    rules: List[Dict] = field(default_factory=list)  # List of rule dictionaries

    def get_rules(self) -> List[CategoryRule]:
        """Get the rules as CategoryRule objects."""
        return [CategoryRule(**r) for r in self.rules]

    def add_rule(self, rule_type: str, pattern: str):
        """Add a new rule to the category.

        Args:
            rule_type: Type of rule ("port", "port_range", "process")
            pattern: The pattern to match
        """
        self.rules.append({"rule_type": rule_type, "pattern": pattern})

    def remove_rule(self, index: int) -> bool:
        """Remove a rule by index.

        Args:
            index: Index of the rule to remove

        Returns:
            True if removed, False if index out of range
        """
        if 0 <= index < len(self.rules):
            self.rules.pop(index)
            return True
        return False

    def matches(self, port_info: Dict[str, Any]) -> bool:
        """Check if any rule in this category matches the port.

        Args:
            port_info: Dictionary with port information

        Returns:
            True if any rule matches, False otherwise
        """
        for rule in self.get_rules():
            if rule.matches(port_info):
                return True
        return False


class CustomCategoriesService:
    """Service for managing custom port categories."""

    # Default categories that users might want
    DEFAULT_CATEGORIES = [
        {
            "id": "development",
            "name": "Development",
            "color": "#4CAF50",
            "description": "Development servers and tools",
            "rules": [
                {"rule_type": "port", "pattern": "3000"},
                {"rule_type": "port", "pattern": "3001"},
                {"rule_type": "port", "pattern": "4200"},
                {"rule_type": "port", "pattern": "5000"},
                {"rule_type": "port", "pattern": "5173"},
                {"rule_type": "port", "pattern": "8000"},
                {"rule_type": "port", "pattern": "8080"},
                {"rule_type": "process", "pattern": "node*"},
                {"rule_type": "process", "pattern": "python*"},
            ]
        },
        {
            "id": "database",
            "name": "Database",
            "color": "#2196F3",
            "description": "Database servers",
            "rules": [
                {"rule_type": "port", "pattern": "3306"},
                {"rule_type": "port", "pattern": "5432"},
                {"rule_type": "port", "pattern": "27017"},
                {"rule_type": "port", "pattern": "6379"},
                {"rule_type": "port", "pattern": "9200"},
                {"rule_type": "process", "pattern": "mysqld*"},
                {"rule_type": "process", "pattern": "postgres*"},
                {"rule_type": "process", "pattern": "mongod*"},
                {"rule_type": "process", "pattern": "redis*"},
            ]
        },
        {
            "id": "web_server",
            "name": "Web Server",
            "color": "#FF9800",
            "description": "Web servers and reverse proxies",
            "rules": [
                {"rule_type": "port", "pattern": "80"},
                {"rule_type": "port", "pattern": "443"},
                {"rule_type": "port", "pattern": "8443"},
                {"rule_type": "process", "pattern": "nginx*"},
                {"rule_type": "process", "pattern": "apache*"},
                {"rule_type": "process", "pattern": "httpd*"},
            ]
        },
    ]

    def __init__(self, config_dir: str = None):
        """Initialize the custom categories service.

        Args:
            config_dir: Directory to store configuration. Defaults to project root.
        """
        self.config_dir = config_dir or os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        self.config_file = os.path.join(self.config_dir, ".custom_categories.json")
        self.categories: Dict[str, CustomCategory] = {}
        self._load_config()

    def _load_config(self):
        """Load categories from config file."""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    data = json.load(f)

                for cat_data in data.get("categories", []):
                    cat = CustomCategory(
                        id=cat_data["id"],
                        name=cat_data["name"],
                        color=cat_data["color"],
                        description=cat_data.get("description", ""),
                        rules=cat_data.get("rules", []),
                    )
                    self.categories[cat.id] = cat
        except (json.JSONDecodeError, IOError, KeyError):
            pass  # Start with empty categories

    def _save_config(self):
        """Save categories to config file."""
        try:
            data = {
                "categories": [
                    {
                        "id": cat.id,
                        "name": cat.name,
                        "color": cat.color,
                        "description": cat.description,
                        "rules": cat.rules,
                    }
                    for cat in self.categories.values()
                ]
            }
            with open(self.config_file, 'w') as f:
                json.dump(data, f, indent=2)
        except IOError:
            pass

    def create_category(self, name: str, color: str, description: str = "") -> CustomCategory:
        """Create a new custom category.

        Args:
            name: Display name for the category
            color: Hex color code
            description: Optional description

        Returns:
            The created CustomCategory
        """
        # Generate unique ID from name
        base_id = name.lower().replace(" ", "_")
        cat_id = base_id
        counter = 1
        while cat_id in self.categories:
            cat_id = f"{base_id}_{counter}"
            counter += 1

        category = CustomCategory(
            id=cat_id,
            name=name,
            color=color,
            description=description,
        )
        self.categories[cat_id] = category
        self._save_config()
        return category

    def update_category(self, category_id: str, name: str = None, color: str = None,
                       description: str = None) -> Optional[CustomCategory]:
        """Update an existing category.

        Args:
            category_id: ID of the category to update
            name: New name (optional)
            color: New color (optional)
            description: New description (optional)

        Returns:
            Updated category or None if not found
        """
        if category_id not in self.categories:
            return None

        cat = self.categories[category_id]
        if name is not None:
            cat.name = name
        if color is not None:
            cat.color = color
        if description is not None:
            cat.description = description

        self._save_config()
        return cat

    def delete_category(self, category_id: str) -> bool:
        """Delete a category.

        Args:
            category_id: ID of the category to delete

        Returns:
            True if deleted, False if not found
        """
        if category_id in self.categories:
            del self.categories[category_id]
            self._save_config()
            return True
        return False

    def add_rule_to_category(self, category_id: str, rule_type: str, pattern: str) -> bool:
        """Add a matching rule to a category.

        Args:
            category_id: ID of the category
            rule_type: Type of rule ("port", "port_range", "process")
            pattern: The pattern to match

        Returns:
            True if added, False if category not found
        """
        if category_id not in self.categories:
            return False

        self.categories[category_id].add_rule(rule_type, pattern)
        self._save_config()
        return True

    def remove_rule_from_category(self, category_id: str, rule_index: int) -> bool:
        """Remove a rule from a category.

        Args:
            category_id: ID of the category
            rule_index: Index of the rule to remove

        Returns:
            True if removed, False if not found
        """
        if category_id not in self.categories:
            return False

        result = self.categories[category_id].remove_rule(rule_index)
        if result:
            self._save_config()
        return result

    def get_category(self, category_id: str) -> Optional[CustomCategory]:
        """Get a category by ID.

        Args:
            category_id: The category ID

        Returns:
            CustomCategory or None if not found
        """
        return self.categories.get(category_id)

    def get_all_categories(self) -> List[CustomCategory]:
        """Get all custom categories.

        Returns:
            List of all CustomCategory objects
        """
        return list(self.categories.values())

    def get_categories_for_port(self, port_info: Dict[str, Any]) -> List[CustomCategory]:
        """Get all categories that match a port.

        Args:
            port_info: Dictionary with port information

        Returns:
            List of matching CustomCategory objects
        """
        matching = []
        for cat in self.categories.values():
            if cat.matches(port_info):
                matching.append(cat)
        return matching

    def get_primary_category(self, port_info: Dict[str, Any]) -> Optional[CustomCategory]:
        """Get the primary (first matching) category for a port.

        Args:
            port_info: Dictionary with port information

        Returns:
            First matching CustomCategory or None
        """
        categories = self.get_categories_for_port(port_info)
        return categories[0] if categories else None

    def import_default_categories(self, overwrite: bool = False) -> int:
        """Import the default category templates.

        Args:
            overwrite: If True, overwrite existing categories with same ID

        Returns:
            Number of categories imported
        """
        count = 0
        for cat_data in self.DEFAULT_CATEGORIES:
            cat_id = cat_data["id"]
            if cat_id in self.categories and not overwrite:
                continue

            cat = CustomCategory(
                id=cat_id,
                name=cat_data["name"],
                color=cat_data["color"],
                description=cat_data.get("description", ""),
                rules=cat_data.get("rules", []),
            )
            self.categories[cat_id] = cat
            count += 1

        if count > 0:
            self._save_config()
        return count

    def export_categories(self) -> str:
        """Export categories as JSON string.

        Returns:
            JSON string of all categories
        """
        data = {
            "categories": [
                {
                    "id": cat.id,
                    "name": cat.name,
                    "color": cat.color,
                    "description": cat.description,
                    "rules": cat.rules,
                }
                for cat in self.categories.values()
            ]
        }
        return json.dumps(data, indent=2)

    def import_categories(self, json_string: str, overwrite: bool = False) -> int:
        """Import categories from JSON string.

        Args:
            json_string: JSON string with categories data
            overwrite: If True, overwrite existing categories

        Returns:
            Number of categories imported
        """
        try:
            data = json.loads(json_string)
            count = 0
            for cat_data in data.get("categories", []):
                cat_id = cat_data["id"]
                if cat_id in self.categories and not overwrite:
                    continue

                cat = CustomCategory(
                    id=cat_id,
                    name=cat_data["name"],
                    color=cat_data["color"],
                    description=cat_data.get("description", ""),
                    rules=cat_data.get("rules", []),
                )
                self.categories[cat_id] = cat
                count += 1

            if count > 0:
                self._save_config()
            return count
        except (json.JSONDecodeError, KeyError):
            return 0

    def get_category_filter_options(self) -> List[Dict[str, str]]:
        """Get category options for filter dropdown.

        Returns:
            List of dictionaries with 'id', 'name', 'color' keys
        """
        options = [{"id": "all", "name": "All Categories", "color": None}]
        for cat in self.categories.values():
            options.append({
                "id": cat.id,
                "name": cat.name,
                "color": cat.color,
            })
        return options
