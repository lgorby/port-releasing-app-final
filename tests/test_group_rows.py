"""The parent row of a program in the grouped view: the text rules copied from the old group header."""

from src.services.port_rows import group_cell_texts


def test_one_port_one_process_shows_name_and_counts():
    texts = group_cell_texts("claude.exe", 1, 1, [], None, 1, {"safe": 1})
    assert texts["process"] == "claude.exe (1 port)"
    assert texts["connections"] == "1 conn"
    assert texts["status"] == "1 safe"
    assert texts["owner"] == ""


def test_services_are_listed_first_three_then_more():
    texts = group_cell_texts("svchost.exe", 5, 1, ["A", "B", "C", "D", "E"], None, 9, {"critical": 5})
    assert texts["process"] == "svchost.exe (5 ports) - A, B, C, +2 more"
    assert texts["status"] == "5 critical"


def test_owner_shows_in_its_own_column_and_instances_in_the_name():
    texts = group_cell_texts("msedge.exe", 3, 2, [], "Microsoft Edge (app)", 4, {"safe": 2, "caution": 1})
    assert texts["owner"] == "Microsoft Edge (app)"
    assert texts["process"] == "msedge.exe (3 ports) | 2 instances"
    assert texts["status"] == "1 caution, 2 safe"
