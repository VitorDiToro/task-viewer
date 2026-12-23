from pathlib import Path

from task_viewer.model import Priority, Task
from task_viewer.sorting import SortKey, sort_tasks


def T(id, title="", prio=Priority.MEDIUM):
    return Task(id=id, title=title, priority=prio, path=Path(f"{id}.md"))


def ids(tasks):
    return [t.id for t in tasks]


def test_priority_order_with_numeric_id_tiebreak():
    tasks = [
        T("task-10", prio=Priority.HIGH),
        T("task-3", prio=Priority.UNKNOWN),
        T("task-2", prio=Priority.HIGH),
        T("task-1", prio=Priority.LOW),
        T("task-4", prio=Priority.MEDIUM),
    ]
    assert ids(sort_tasks(tasks, SortKey.PRIORITY)) == [
        "task-2",
        "task-10",
        "task-4",
        "task-1",
        "task-3",
    ]


def test_priority_reverse():
    tasks = [T("task-1", prio=Priority.LOW), T("task-2", prio=Priority.HIGH)]
    assert ids(sort_tasks(tasks, SortKey.PRIORITY, reverse=True)) == ["task-1", "task-2"]


def test_name_order_ignores_accents_and_case():
    tasks = [T("task-1", "bcd"), T("task-2", "Árvore"), T("task-3", "abc"), T("task-4", "ÁRVORE")]
    assert ids(sort_tasks(tasks, SortKey.NAME)) == ["task-3", "task-2", "task-4", "task-1"]


def test_id_order_numeric():
    tasks = [T("task-10"), T("task-2"), T("bug-1"), T("task-1")]
    assert ids(sort_tasks(tasks, SortKey.ID)) == ["task-1", "task-2", "task-10", "bug-1"]


def test_sortkey_cycle_and_labels():
    assert SortKey.PRIORITY.next() is SortKey.NAME
    assert SortKey.NAME.next() is SortKey.ID
    assert SortKey.ID.next() is SortKey.PRIORITY
    assert [k.label for k in SortKey] == ["prioridade", "nome", "id"]
