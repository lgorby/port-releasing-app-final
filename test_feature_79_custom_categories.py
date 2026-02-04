"""
Unit Tests for Feature #79: Custom Port Categories

Tests the CustomCategoriesService, CategoryRule matching, and category management.
"""

import pytest
import os
import tempfile
import json
from src.services.custom_categories import (
    CustomCategoriesService,
    CustomCategory,
    CategoryRule,
)


class TestCategoryRule:
    """Tests for CategoryRule matching logic."""

    def test_port_rule_matches_exact_port(self):
        """Test that port rule matches exact port number."""
        rule = CategoryRule(rule_type="port", pattern="3000")
        port_info = {"port": 3000, "process": "node"}
        assert rule.matches(port_info) is True

    def test_port_rule_no_match_different_port(self):
        """Test that port rule doesn't match different port."""
        rule = CategoryRule(rule_type="port", pattern="3000")
        port_info = {"port": 8080, "process": "node"}
        assert rule.matches(port_info) is False

    def test_port_rule_handles_invalid_pattern(self):
        """Test that port rule handles invalid pattern gracefully."""
        rule = CategoryRule(rule_type="port", pattern="not_a_number")
        port_info = {"port": 3000, "process": "node"}
        assert rule.matches(port_info) is False

    def test_port_range_rule_matches_in_range(self):
        """Test that port range rule matches port within range."""
        rule = CategoryRule(rule_type="port_range", pattern="3000-4000")
        port_info = {"port": 3500, "process": "node"}
        assert rule.matches(port_info) is True

    def test_port_range_rule_matches_start_boundary(self):
        """Test that port range rule matches start boundary."""
        rule = CategoryRule(rule_type="port_range", pattern="3000-4000")
        port_info = {"port": 3000, "process": "node"}
        assert rule.matches(port_info) is True

    def test_port_range_rule_matches_end_boundary(self):
        """Test that port range rule matches end boundary."""
        rule = CategoryRule(rule_type="port_range", pattern="3000-4000")
        port_info = {"port": 4000, "process": "node"}
        assert rule.matches(port_info) is True

    def test_port_range_rule_no_match_outside_range(self):
        """Test that port range rule doesn't match port outside range."""
        rule = CategoryRule(rule_type="port_range", pattern="3000-4000")
        port_info = {"port": 8080, "process": "node"}
        assert rule.matches(port_info) is False

    def test_port_range_handles_invalid_pattern(self):
        """Test that port range handles invalid pattern gracefully."""
        rule = CategoryRule(rule_type="port_range", pattern="invalid-range")
        port_info = {"port": 3000, "process": "node"}
        assert rule.matches(port_info) is False

    def test_process_rule_matches_exact_name(self):
        """Test that process rule matches exact process name."""
        rule = CategoryRule(rule_type="process", pattern="node")
        port_info = {"port": 3000, "process": "node"}
        assert rule.matches(port_info) is True

    def test_process_rule_matches_wildcard(self):
        """Test that process rule matches wildcard pattern."""
        rule = CategoryRule(rule_type="process", pattern="node*")
        port_info = {"port": 3000, "process": "node.exe"}
        assert rule.matches(port_info) is True

    def test_process_rule_matches_wildcard_middle(self):
        """Test that process rule matches wildcard in middle."""
        rule = CategoryRule(rule_type="process", pattern="python*")
        port_info = {"port": 5000, "process": "python3.10"}
        assert rule.matches(port_info) is True

    def test_process_rule_case_insensitive(self):
        """Test that process rule is case insensitive."""
        rule = CategoryRule(rule_type="process", pattern="Node*")
        port_info = {"port": 3000, "process": "node.exe"}
        assert rule.matches(port_info) is True

    def test_process_rule_no_match(self):
        """Test that process rule doesn't match different process."""
        rule = CategoryRule(rule_type="process", pattern="python*")
        port_info = {"port": 3000, "process": "node.exe"}
        assert rule.matches(port_info) is False

    def test_unknown_rule_type_returns_false(self):
        """Test that unknown rule type returns False."""
        rule = CategoryRule(rule_type="unknown", pattern="test")
        port_info = {"port": 3000, "process": "node"}
        assert rule.matches(port_info) is False


class TestCustomCategory:
    """Tests for CustomCategory class."""

    def test_create_category_with_rules(self):
        """Test creating a category with rules."""
        category = CustomCategory(
            id="test",
            name="Test Category",
            color="#FF0000",
            description="Test description",
            rules=[{"rule_type": "port", "pattern": "3000"}],
        )
        assert category.id == "test"
        assert category.name == "Test Category"
        assert category.color == "#FF0000"
        assert len(category.rules) == 1

    def test_get_rules_returns_rule_objects(self):
        """Test that get_rules returns CategoryRule objects."""
        category = CustomCategory(
            id="test",
            name="Test",
            color="#FF0000",
            rules=[{"rule_type": "port", "pattern": "3000"}],
        )
        rules = category.get_rules()
        assert len(rules) == 1
        assert isinstance(rules[0], CategoryRule)
        assert rules[0].rule_type == "port"
        assert rules[0].pattern == "3000"

    def test_add_rule(self):
        """Test adding a rule to a category."""
        category = CustomCategory(id="test", name="Test", color="#FF0000")
        category.add_rule("port", "8080")
        assert len(category.rules) == 1
        assert category.rules[0] == {"rule_type": "port", "pattern": "8080"}

    def test_remove_rule(self):
        """Test removing a rule from a category."""
        category = CustomCategory(
            id="test",
            name="Test",
            color="#FF0000",
            rules=[
                {"rule_type": "port", "pattern": "3000"},
                {"rule_type": "port", "pattern": "8080"},
            ],
        )
        result = category.remove_rule(0)
        assert result is True
        assert len(category.rules) == 1
        assert category.rules[0]["pattern"] == "8080"

    def test_remove_rule_invalid_index(self):
        """Test removing rule with invalid index returns False."""
        category = CustomCategory(id="test", name="Test", color="#FF0000")
        result = category.remove_rule(0)
        assert result is False

    def test_matches_port(self):
        """Test category matching with port rule."""
        category = CustomCategory(
            id="test",
            name="Test",
            color="#FF0000",
            rules=[{"rule_type": "port", "pattern": "3000"}],
        )
        assert category.matches({"port": 3000, "process": "node"}) is True
        assert category.matches({"port": 8080, "process": "node"}) is False

    def test_matches_any_rule(self):
        """Test that category matches if ANY rule matches."""
        category = CustomCategory(
            id="test",
            name="Test",
            color="#FF0000",
            rules=[
                {"rule_type": "port", "pattern": "3000"},
                {"rule_type": "port", "pattern": "8080"},
            ],
        )
        assert category.matches({"port": 3000, "process": "node"}) is True
        assert category.matches({"port": 8080, "process": "apache"}) is True
        assert category.matches({"port": 5000, "process": "python"}) is False


class TestCustomCategoriesService:
    """Tests for CustomCategoriesService."""

    @pytest.fixture
    def temp_config_dir(self):
        """Create a temporary directory for config files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield tmpdir

    @pytest.fixture
    def service(self, temp_config_dir):
        """Create a service with temp config directory."""
        return CustomCategoriesService(config_dir=temp_config_dir)

    def test_create_category(self, service):
        """Test creating a new category."""
        category = service.create_category(
            name="Development",
            color="#4CAF50",
            description="Dev servers",
        )
        assert category.id == "development"
        assert category.name == "Development"
        assert category.color == "#4CAF50"
        assert category in service.get_all_categories()

    def test_create_category_generates_unique_id(self, service):
        """Test that duplicate names get unique IDs."""
        cat1 = service.create_category(name="Test", color="#FF0000")
        cat2 = service.create_category(name="Test", color="#00FF00")
        assert cat1.id == "test"
        assert cat2.id == "test_1"

    def test_update_category(self, service):
        """Test updating a category."""
        category = service.create_category(name="Old Name", color="#FF0000")
        updated = service.update_category(
            category.id,
            name="New Name",
            color="#00FF00",
        )
        assert updated is not None
        assert updated.name == "New Name"
        assert updated.color == "#00FF00"

    def test_update_nonexistent_category(self, service):
        """Test updating a nonexistent category returns None."""
        result = service.update_category("nonexistent", name="Test")
        assert result is None

    def test_delete_category(self, service):
        """Test deleting a category."""
        category = service.create_category(name="Test", color="#FF0000")
        result = service.delete_category(category.id)
        assert result is True
        assert category not in service.get_all_categories()

    def test_delete_nonexistent_category(self, service):
        """Test deleting nonexistent category returns False."""
        result = service.delete_category("nonexistent")
        assert result is False

    def test_add_rule_to_category(self, service):
        """Test adding a rule to a category."""
        category = service.create_category(name="Test", color="#FF0000")
        result = service.add_rule_to_category(category.id, "port", "3000")
        assert result is True
        assert len(category.rules) == 1

    def test_add_rule_to_nonexistent_category(self, service):
        """Test adding rule to nonexistent category returns False."""
        result = service.add_rule_to_category("nonexistent", "port", "3000")
        assert result is False

    def test_remove_rule_from_category(self, service):
        """Test removing a rule from a category."""
        category = service.create_category(name="Test", color="#FF0000")
        service.add_rule_to_category(category.id, "port", "3000")
        result = service.remove_rule_from_category(category.id, 0)
        assert result is True
        assert len(category.rules) == 0

    def test_get_category(self, service):
        """Test getting a category by ID."""
        category = service.create_category(name="Test", color="#FF0000")
        found = service.get_category(category.id)
        assert found == category

    def test_get_nonexistent_category(self, service):
        """Test getting nonexistent category returns None."""
        found = service.get_category("nonexistent")
        assert found is None

    def test_get_categories_for_port(self, service):
        """Test getting all categories matching a port."""
        cat1 = service.create_category(name="Dev", color="#FF0000")
        cat2 = service.create_category(name="Web", color="#00FF00")
        service.add_rule_to_category(cat1.id, "port", "3000")
        service.add_rule_to_category(cat2.id, "process", "node*")

        port_info = {"port": 3000, "process": "node.exe"}
        matches = service.get_categories_for_port(port_info)
        assert len(matches) == 2

    def test_get_primary_category(self, service):
        """Test getting the primary (first) matching category."""
        cat1 = service.create_category(name="Dev", color="#FF0000")
        service.add_rule_to_category(cat1.id, "port", "3000")

        port_info = {"port": 3000, "process": "node.exe"}
        primary = service.get_primary_category(port_info)
        assert primary == cat1

    def test_get_primary_category_no_match(self, service):
        """Test primary category returns None when no match."""
        port_info = {"port": 9999, "process": "unknown"}
        primary = service.get_primary_category(port_info)
        assert primary is None

    def test_import_default_categories(self, service):
        """Test importing default categories."""
        count = service.import_default_categories()
        assert count == 3  # Development, Database, Web Server
        assert len(service.get_all_categories()) == 3

    def test_import_default_categories_no_overwrite(self, service):
        """Test import doesn't overwrite existing by default."""
        # Import once
        service.import_default_categories()
        # Modify one category
        dev_cat = service.get_category("development")
        service.update_category("development", name="Modified Dev")

        # Import again without overwrite
        count = service.import_default_categories(overwrite=False)
        assert count == 0  # Nothing imported

        # Verify modification persists
        dev_cat = service.get_category("development")
        assert dev_cat.name == "Modified Dev"

    def test_import_default_categories_with_overwrite(self, service):
        """Test import overwrites existing when flag is set."""
        service.import_default_categories()
        service.update_category("development", name="Modified Dev")

        count = service.import_default_categories(overwrite=True)
        assert count == 3

        # Verify modification is reverted
        dev_cat = service.get_category("development")
        assert dev_cat.name == "Development"

    def test_export_categories(self, service):
        """Test exporting categories as JSON."""
        service.create_category(name="Test", color="#FF0000")
        exported = service.export_categories()
        data = json.loads(exported)
        assert "categories" in data
        assert len(data["categories"]) == 1

    def test_import_categories(self, service):
        """Test importing categories from JSON."""
        json_data = json.dumps({
            "categories": [{
                "id": "imported",
                "name": "Imported Category",
                "color": "#AABBCC",
                "description": "Test import",
                "rules": [{"rule_type": "port", "pattern": "1234"}],
            }]
        })
        count = service.import_categories(json_data)
        assert count == 1
        imported = service.get_category("imported")
        assert imported is not None
        assert imported.name == "Imported Category"

    def test_import_invalid_json(self, service):
        """Test importing invalid JSON returns 0."""
        count = service.import_categories("not valid json")
        assert count == 0

    def test_get_category_filter_options(self, service):
        """Test getting filter dropdown options."""
        service.create_category(name="Test", color="#FF0000")
        options = service.get_category_filter_options()
        assert len(options) == 2
        assert options[0]["id"] == "all"
        assert options[0]["name"] == "All Categories"
        assert options[1]["name"] == "Test"

    def test_persistence_across_instances(self, temp_config_dir):
        """Test that categories persist across service instances."""
        # Create category in first instance
        service1 = CustomCategoriesService(config_dir=temp_config_dir)
        service1.create_category(name="Persistent", color="#FF0000")

        # Load in second instance
        service2 = CustomCategoriesService(config_dir=temp_config_dir)
        found = service2.get_category("persistent")
        assert found is not None
        assert found.name == "Persistent"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
