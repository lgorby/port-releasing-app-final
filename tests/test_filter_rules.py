"""Tests for the secondary filter rules behind the Port List's "Filters" button."""

from src.services.filter_rules import SECONDARY_FILTER_DEFAULTS, count_set_secondary_filters


def test_defaults_count_as_zero():
    assert count_set_secondary_filters(dict(SECONDARY_FILTER_DEFAULTS)) == 0


def test_each_changed_filter_counts_once():
    values = dict(SECONDARY_FILTER_DEFAULTS)
    values["protocol"] = "TCP"
    assert count_set_secondary_filters(values) == 1
    values["time"] = "Last hour"
    values["favorites"] = "Favorites Only"
    assert count_set_secondary_filters(values) == 3


def test_missing_keys_count_as_default():
    assert count_set_secondary_filters({}) == 0
    assert count_set_secondary_filters({"interface": "Localhost"}) == 1


def test_unknown_value_still_counts_as_set():
    values = dict(SECONDARY_FILTER_DEFAULTS)
    values["category"] = "My category"
    assert count_set_secondary_filters(values) == 1
