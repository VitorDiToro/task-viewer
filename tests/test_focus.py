from pathlib import Path

from task_viewer.focus import LINK_FIELDS, FieldId, FocusRing
from task_viewer.model import Task

F = FieldId
ALL = [F.ID, F.CHILD_OF, F.DEPENDENCIES, F.RELATED_TO, F.DESCRIPTION, F.ACCEPTANCE, F.STEPS]


def full_task():
    return Task(
        id="task-3",
        child_of="task-1",
        dependencies=("task-1", "task-99"),
        related_to=("task-2",),
        path=Path("x.md"),
    )


def test_initial_focus_on_id_without_highlight():
    r = FocusRing.for_task(full_task())
    assert r.current is F.ID and r.highlighted is False
    assert r.fields == ALL


def test_full_cycle_wraps_to_highlighted_id():
    r = FocusRing.for_task(full_task())
    seen = []
    for _ in range(len(ALL)):
        r.next()
        seen.append(r.current)
    assert seen == ALL[1:] + [F.ID]
    assert r.highlighted is True


def test_prev_from_initial_id_goes_to_steps():
    r = FocusRing.for_task(full_task())
    r.prev()
    assert r.current is F.STEPS and r.highlighted
    r.prev()
    assert r.current is F.ACCEPTANCE


def test_absent_link_fields_are_skipped():
    r = FocusRing.for_task(Task(id="t", dependencies=("task-1",), path=Path("x")))
    assert r.fields == [F.ID, F.DEPENDENCIES, F.DESCRIPTION, F.ACCEPTANCE, F.STEPS]


def test_left_right_on_link_field():
    r = FocusRing.for_task(full_task())
    r.next()
    r.next()
    assert r.current is F.DEPENDENCIES and r.selected_link == "task-1"
    r.right()
    assert r.link_index == 1 and r.selected_link == "task-99"
    r.right()
    assert r.link_index == 1
    r.left()
    r.left()
    assert r.link_index == 0


def test_entering_link_field_resets_index():
    r = FocusRing.for_task(full_task())
    r.next()
    r.next()
    r.right()
    r.next()
    assert r.current is F.RELATED_TO and r.link_index == 0 and r.selected_link == "task-2"
    r.prev()
    assert r.link_index == 0


def test_left_right_noop_on_non_link_field():
    r = FocusRing.for_task(full_task())
    r.right()
    r.left()
    assert r.current is F.ID and r.selected_link is None and r.highlighted is False


def test_link_fields_constant():
    assert LINK_FIELDS == (F.CHILD_OF, F.DEPENDENCIES, F.RELATED_TO)


def test_links_for_field():
    r = FocusRing.for_task(full_task())
    assert r.links_for(F.CHILD_OF) == ["task-1"]
    assert r.links_for(F.DESCRIPTION) == []


def test_focus_field_directly():
    r = FocusRing.for_task(full_task())
    r.focus(F.RELATED_TO, link_index=0)
    assert r.current is F.RELATED_TO and r.highlighted
