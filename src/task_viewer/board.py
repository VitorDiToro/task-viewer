"""Estado do quadro: colunas, ordenação, filtro e seleção (sem UI)."""

from __future__ import annotations

from collections.abc import Iterable

from .model import Column, Task
from .sorting import SortKey, fold, sort_tasks

COLUMNS = list(Column)


class BoardModel:
    def __init__(
        self,
        tasks: Iterable[Task],
        key: SortKey = SortKey.PRIORITY,
        reverse: bool = False,
        filter_text: str = "",
    ) -> None:
        self._tasks: list[Task] = list(tasks)
        self.key = key
        self.reverse = reverse
        self.filter_text = filter_text
        self.columns: dict[Column, list[Task]] = {}
        self.col: Column = Column.TODO
        self.row: int = 0
        self._rows: dict[Column, int] = {}
        self._rebuild(keep_id=None)

    # ---- consultas -------------------------------------------------------
    @property
    def tasks(self) -> list[Task]:
        return list(self._tasks)

    @property
    def selected(self) -> Task | None:
        cards = self.columns.get(self.col, [])
        if 0 <= self.row < len(cards):
            return cards[self.row]
        return None

    @property
    def total(self) -> int:
        return len(self._tasks)

    @property
    def visible(self) -> int:
        return sum(len(c) for c in self.columns.values())

    # ---- mudanças de dados -------------------------------------------------
    def set_tasks(self, tasks: Iterable[Task]) -> None:
        self._replace(lambda: setattr(self, "_tasks", list(tasks)))

    def set_sort(self, key: SortKey, reverse: bool = False) -> None:
        def apply() -> None:
            self.key, self.reverse = key, reverse

        self._replace(apply)

    def set_filter(self, text: str) -> None:
        self._replace(lambda: setattr(self, "filter_text", text))

    def _replace(self, mutate) -> None:
        current = self.selected
        mutate()
        self._rebuild(keep_id=current.id if current else None)

    def _matches(self, task: Task) -> bool:
        needle = fold(self.filter_text.strip())
        if not needle:
            return True
        hay = " ".join([task.id, task.title, *task.labels, *task.assignee])
        return needle in fold(hay)

    def _rebuild(self, keep_id: str | None) -> None:
        old_col, old_row = self.col, self.row
        ordered = sort_tasks(self._tasks, self.key, self.reverse)
        self.all_columns: dict[Column, list[Task]] = {c: [] for c in COLUMNS}
        self.columns = {c: [] for c in COLUMNS}
        for task in ordered:
            self.all_columns[task.column].append(task)
            if self._matches(task):
                self.columns[task.column].append(task)
        if keep_id and self.select_id(keep_id):
            return
        cards = self.columns[old_col]
        if cards:
            self.col, self.row = old_col, min(old_row, len(cards) - 1)
            return
        first = next((c for c in COLUMNS if self.columns[c]), None)
        self.col, self.row = (first or Column.TODO), 0

    # ---- navegação ---------------------------------------------------------
    def select_id(self, task_id: str) -> bool:
        for col, cards in self.columns.items():
            for i, task in enumerate(cards):
                if task.id == task_id:
                    self.col, self.row = col, i
                    return True
        return False

    def move(self, dx: int, dy: int) -> None:
        if dx:
            idx = COLUMNS.index(self.col)
            step = 1 if dx > 0 else -1
            for _ in range(abs(dx)):
                j = idx + step
                while 0 <= j < len(COLUMNS) and not self.columns[COLUMNS[j]]:
                    j += step
                if not 0 <= j < len(COLUMNS):
                    break
                idx = j
            if COLUMNS[idx] is not self.col:
                self._rows[self.col] = self.row
                self.col = COLUMNS[idx]
                remembered = self._rows.get(self.col, self.row)
                self.row = min(remembered, len(self.columns[self.col]) - 1)
        if dy:
            cards = self.columns[self.col]
            if cards:
                self.row = max(0, min(len(cards) - 1, self.row + dy))

    def home(self) -> None:
        self.row = 0

    def end(self) -> None:
        self.row = max(0, len(self.columns[self.col]) - 1)
