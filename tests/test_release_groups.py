"""Tests for splitting the selected ports into one release per program."""

from src.services.release_groups import group_targets_by_pid, indices_of_ports


def test_two_ports_of_one_program_give_one_entry_with_both_ports():
    ports = [{"port": 80, "pid": 500}, {"port": 443, "pid": 500}]
    groups = group_targets_by_pid(ports)
    assert list(groups) == [500]
    assert groups[500] == ports


def test_two_programs_give_two_entries():
    ports = [{"port": 80, "pid": 500}, {"port": 6379, "pid": 900}]
    groups = group_targets_by_pid(ports)
    assert set(groups) == {500, 900}
    assert groups[500] == [ports[0]]
    assert groups[900] == [ports[1]]


def test_empty_selection_gives_no_groups():
    assert group_targets_by_pid([]) == {}


def test_indices_find_the_rows_of_the_failed_ports_after_a_refresh():
    rows = [{"port": 53, "pid": 1}, {"port": 80, "pid": 500}, {"port": 443, "pid": 500}]
    assert indices_of_ports(rows, [{"port": 443, "pid": 500}]) == {2}


def test_indices_ignore_ports_that_are_gone():
    rows = [{"port": 53, "pid": 1}]
    assert indices_of_ports(rows, [{"port": 80, "pid": 500}]) == set()
