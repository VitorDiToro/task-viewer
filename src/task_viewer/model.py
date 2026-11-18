"""Modelo de dados das tasks no formato managing-backlog-tasks."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

_CHECKBOX = re.compile(r"^\s*[-*]\s+\[([ xX])\]", re.MULTILINE)
_TASK_NUMBER = re.compile(r"^task-(\d+)$", re.IGNORECASE)
NO_NUMBER = 10**9


def _norm(value: str) -> str:
    return re.sub(r"[\s_\-]+", "", value).casefold()


class Status(Enum):
    TODO = "To Do"
    IN_PROGRESS = "In Progress"
    DONE = "Done"
    REFUSED = "Refused"
    UNKNOWN = "?"

    @classmethod
    def parse(cls, raw: object) -> "Status":
        key = _norm(str(raw or ""))
        for status in (cls.TODO, cls.IN_PROGRESS, cls.DONE, cls.REFUSED):
            if _norm(status.value) == key:
                return status
        return cls.UNKNOWN


class Priority(Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    UNKNOWN = "?"

    @property
    def rank(self) -> int:
        return {"high": 0, "medium": 1, "low": 2}.get(self.value, 3)

    @classmethod
    def parse(cls, raw: object) -> "Priority":
        key = str(raw or "").strip().casefold()
        for prio in (cls.HIGH, cls.MEDIUM, cls.LOW):
            if prio.value == key:
                return prio
        return cls.UNKNOWN


class Column(Enum):
    TODO = "To Do"
    IN_PROGRESS = "In Progress"
    DONE = "Done"

    @property
    def title(self) -> str:
        return self.value


@dataclass(frozen=True)
class Section:
    title: str
    body: str


@dataclass(frozen=True)
class Task:
    id: str
    title: str = ""
    status: Status = Status.TODO
    raw_status: str = "To Do"
    priority: Priority = Priority.MEDIUM
    raw_priority: str = "medium"
    assignee: tuple[str, ...] = ()
    created_date: str = ""
    labels: tuple[str, ...] = ()
    dependencies: tuple[str, ...] = ()
    child_of: str = ""
    related_to: tuple[str, ...] = ()
    sp_spec: str = ""
    sp_plans: tuple[str, ...] = ()
    sections: tuple[Section, ...] = ()
    path: Path = field(default_factory=lambda: Path("."))

    @property
    def number(self) -> int:
        m = _TASK_NUMBER.match(self.id.strip())
        return int(m.group(1)) if m else NO_NUMBER

    @property
    def column(self) -> Column:
        if self.status in (Status.DONE, Status.REFUSED):
            return Column.DONE
        if self.status is Status.IN_PROGRESS:
            return Column.IN_PROGRESS
        return Column.TODO

    def section(self, name: str) -> Section | None:
        key = name.casefold()
        for sec in self.sections:
            if sec.title.casefold() == key:
                return sec
        return None

    @property
    def criteria_progress(self) -> tuple[int, int]:
        sec = self.section("Acceptance Criteria")
        if sec is None:
            return (0, 0)
        marks = _CHECKBOX.findall(sec.body)
        return (sum(1 for m in marks if m in "xX"), len(marks))
