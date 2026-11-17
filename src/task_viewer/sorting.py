"""Critérios de ordenação das tasks."""

from __future__ import annotations

import unicodedata
from enum import Enum
from typing import Iterable

from .model import Task


class SortKey(Enum):
    PRIORITY = "prioridade"
    NAME = "nome"
    ID = "id"

    @property
    def label(self) -> str:
        return self.value

    def next(self) -> "SortKey":
        members = list(SortKey)
        return members[(members.index(self) + 1) % len(members)]


def fold(text: str) -> str:
    """Minúsculas e sem acentos, para comparar e buscar."""
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c)).casefold()


def _id_key(task: Task) -> tuple[int, str]:
    return (task.number, task.id.casefold())


def sort_tasks(tasks: Iterable[Task], key: SortKey, reverse: bool = False) -> list[Task]:
    if key is SortKey.PRIORITY:
        func = lambda t: (t.priority.rank, _id_key(t))  # noqa: E731
    elif key is SortKey.NAME:
        func = lambda t: (fold(t.title).strip(), _id_key(t))  # noqa: E731
    else:
        func = _id_key
    return sorted(tasks, key=func, reverse=reverse)
