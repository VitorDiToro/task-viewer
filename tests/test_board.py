from pathlib import Path

from task_viewer.board import BoardModel
from task_viewer.model import Column, Priority, Status, Task
from task_viewer.sorting import SortKey


def T(id, status=Status.TODO, prio=Priority.MEDIUM, title=None, labels=()):
    return Task(
        id=id,
        title=title or f"titulo {id}",
        status=status,
        priority=prio,
        labels=labels,
        path=Path(f"{id}.md"),
    )


TASKS = [
    T("task-1", Status.TODO, Priority.LOW, "Zebra"),
    T("task-2", Status.TODO, Priority.HIGH, "Alfa"),
    T("task-3", Status.TODO, Priority.MEDIUM, "Meio", labels=("gui",)),
    T("task-4", Status.DONE),
    T("task-5", Status.REFUSED),
]


def ids(model, col):
    return [t.id for t in model.columns[col]]


def test_groups_into_columns_sorted_by_priority():
    m = BoardModel(TASKS)
    assert ids(m, Column.TODO) == ["task-2", "task-3", "task-1"]
    assert ids(m, Column.IN_PROGRESS) == []
    assert ids(m, Column.DONE) == ["task-4", "task-5"]


def test_initial_selection_is_first_card_of_first_nonempty_column():
    m = BoardModel([T("task-9", Status.DONE)])
    assert m.col is Column.DONE and m.selected.id == "task-9"


def test_move_down_up_clamps():
    m = BoardModel(TASKS)
    assert m.selected.id == "task-2"
    m.move(0, 1)
    m.move(0, 1)
    m.move(0, 1)
    assert m.selected.id == "task-1"
    m.move(0, -5)
    assert m.selected.id == "task-2"


def test_horizontal_move_skips_empty_columns_and_clamps_row():
    m = BoardModel(TASKS)
    m.move(0, 2)
    m.move(1, 0)
    assert m.col is Column.DONE
    assert m.selected.id == "task-5"
    m.move(1, 0)
    assert m.col is Column.DONE
    m.move(-1, 0)
    assert m.col is Column.TODO and m.selected.id == "task-1"


def test_home_end():
    m = BoardModel(TASKS)
    m.end()
    assert m.selected.id == "task-1"
    m.home()
    assert m.selected.id == "task-2"


def test_empty_board():
    m = BoardModel([])
    assert m.selected is None
    m.move(1, 1)
    m.home()
    m.end()
    assert m.selected is None


def test_selection_preserved_on_resort():
    m = BoardModel(TASKS)
    m.move(0, 1)
    assert m.selected.id == "task-3"
    m.set_sort(SortKey.NAME, reverse=False)
    assert ids(m, Column.TODO) == ["task-2", "task-3", "task-1"]
    m.set_sort(SortKey.NAME, reverse=True)
    assert ids(m, Column.TODO) == ["task-1", "task-3", "task-2"]
    assert m.selected.id == "task-3" and m.row == 1


def test_selection_follows_task_to_other_column_on_reload():
    m = BoardModel(TASKS)
    m.select_id("task-3")
    new = [t if t.id != "task-3" else T("task-3", Status.IN_PROGRESS) for t in TASKS]
    m.set_tasks(new)
    assert m.col is Column.IN_PROGRESS and m.selected.id == "task-3"


def test_selection_falls_back_when_task_disappears():
    m = BoardModel(TASKS)
    m.select_id("task-1")
    m.set_tasks([t for t in TASKS if t.id != "task-1"])
    assert m.col is Column.TODO and m.selected.id == "task-3"


def test_select_id():
    m = BoardModel(TASKS)
    assert m.select_id("task-5") is True
    assert m.selected.id == "task-5"
    assert m.select_id("task-99") is False
    assert m.selected.id == "task-5"


def test_filter_matches_id_title_labels():
    m = BoardModel(TASKS)
    m.set_filter("GUI")
    assert ids(m, Column.TODO) == ["task-3"]
    assert ids(m, Column.DONE) == []
    m.set_filter("task-4")
    assert ids(m, Column.DONE) == ["task-4"] and m.selected.id == "task-4"
    m.set_filter("zeb")
    assert m.selected.id == "task-1"
    m.set_filter("nada disso")
    assert m.selected is None
    m.set_filter("")
    assert len(ids(m, Column.TODO)) == 3


def test_total_and_visible_counts():
    m = BoardModel(TASKS)
    m.set_filter("gui")
    assert m.total == 5 and m.visible == 1
