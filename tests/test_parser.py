from pathlib import Path

import pytest

from task_viewer.model import Column, Priority, Status
from task_viewer.parser import ParseError, parse_task, parse_task_text

P = Path("x.md")


def test_parses_full_task(fixture_backlog):
    t = parse_task(fixture_backlog / "task-1-fase-1-nucleo.md")
    assert t.id == "task-1"
    assert t.title == "Fase 1: núcleo e CLI"
    assert t.status is Status.DONE
    assert t.priority is Priority.HIGH
    assert t.assignee == ("@vitor",)
    assert t.created_date == "2026-11-16 10:00"
    assert t.labels == ("fase1",)
    assert t.dependencies == ()
    assert t.child_of == ""
    assert t.related_to == ("task-3",)
    assert t.sp_spec == "docs/spec.md"
    assert t.sp_plans == ("docs/plan-1.md",)
    assert [s.title for s in t.sections] == [
        "Description",
        "Acceptance Criteria",
        "Implementation Steps",
    ]
    assert t.section("Description").body == "Why: núcleo do projeto."
    assert t.number == 1
    assert t.path.name == "task-1-fase-1-nucleo.md"


def test_defaults_for_missing_fields():
    t = parse_task_text("---\nid: task-7\n---\n", P)
    assert t.title == ""
    assert t.status is Status.TODO
    assert t.priority is Priority.MEDIUM
    assert t.labels == t.dependencies == t.related_to == t.sp_plans == ()
    assert t.child_of == "" and t.sp_spec == ""
    assert t.sections == ()
    assert t.section("Description") is None


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("To Do", Status.TODO),
        ("to do", Status.TODO),
        ("TODO", Status.TODO),
        ("in progress", Status.IN_PROGRESS),
        ("In-Progress", Status.IN_PROGRESS),
        ("DONE", Status.DONE),
        ("refused", Status.REFUSED),
        ("Blocked", Status.UNKNOWN),
    ],
)
def test_status_case_insensitive(raw, expected):
    assert Status.parse(raw) is expected


def test_unknown_status_goes_to_todo_column(fixture_backlog):
    t = parse_task(fixture_backlog / "task-5-bloqueada.md")
    assert t.status is Status.UNKNOWN
    assert t.raw_status == "Blocked"
    assert t.column is Column.TODO
    assert t.priority is Priority.UNKNOWN


def test_refused_goes_to_done_column(fixture_backlog):
    t = parse_task(fixture_backlog / "task-4-recusada.md")
    assert t.status is Status.REFUSED
    assert t.column is Column.DONE
    assert t.section("Reason for refusal").body == "2026-11-17: não vale a pena."


def test_columns_titles():
    assert [c.title for c in Column] == ["To Do", "In Progress", "Done"]


def test_single_string_dependency_becomes_tuple(fixture_backlog):
    t = parse_task(fixture_backlog / "task-5-bloqueada.md")
    assert t.dependencies == ("task-2",)


def test_criteria_progress(fixture_backlog):
    t = parse_task(fixture_backlog / "task-2-validacao.md")
    assert t.criteria_progress == (2, 3)
    t2 = parse_task(fixture_backlog / "task-10-arvore.md")
    assert t2.criteria_progress == (0, 0)


def test_crlf_and_bom():
    text = "﻿---\r\nid: task-8\r\ntitle: Win\r\n---\r\n\r\n## Description\r\n\r\nOi\r\n"
    t = parse_task_text(text, P)
    assert t.title == "Win"
    assert t.section("Description").body == "Oi"


def test_number_for_nonstandard_id():
    t = parse_task_text("---\nid: bug-x\n---\n", P)
    assert t.number > 10**6


def test_numeric_id_becomes_string():
    t = parse_task_text("---\nid: 12\ntitle: 3\n---\n", P)
    assert t.id == "12" and t.title == "3"


def test_no_frontmatter_raises():
    with pytest.raises(ParseError):
        parse_task_text("# só um markdown\n", P)


def test_bad_yaml_raises(fixture_backlog):
    with pytest.raises(ParseError) as e:
        parse_task(fixture_backlog / "task-6-quebrada.md")
    assert "task-6-quebrada.md" in str(e.value)


def test_missing_id_raises():
    with pytest.raises(ParseError):
        parse_task_text("---\ntitle: sem id\n---\n", P)


def test_frontmatter_not_a_mapping_raises():
    with pytest.raises(ParseError):
        parse_task_text("---\n- a\n- b\n---\n", P)
