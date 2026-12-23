"""Localiza e carrega o diretório de backlog."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .i18n import _
from .model import Task
from .parser import ParseError, parse_task

_ID_LINE = re.compile(r"^id\s*:", re.MULTILINE)


class BacklogNotFound(Exception):
    def __init__(self, path: Path) -> None:
        super().__init__(_("No backlog structure with tasks was found in {path}").format(path=path))
        self.path = path


@dataclass(frozen=True)
class Backlog:
    dir: Path
    tasks: tuple[Task, ...]
    warnings: tuple[str, ...] = ()

    def by_id(self, task_id: str) -> Task | None:
        key = task_id.strip().casefold()
        for task in self.tasks:
            if task.id.casefold() == key:
                return task
        return None


def _task_files(directory: Path) -> list[Path]:
    try:
        files = [p for p in directory.iterdir() if p.suffix.lower() == ".md" and p.is_file()]
    except OSError:
        return []
    return sorted(p for p in files if p.name.casefold() != "readme.md")


def _looks_like_task(path: Path) -> bool:
    try:
        with path.open("rb") as fh:
            head = fh.read(4096).decode("utf-8", errors="replace")
    except OSError:
        return False
    head = head.lstrip("﻿").replace("\r\n", "\n")
    if not head.startswith("---"):
        return False
    end = head.find("\n---", 3)
    front = head[: end if end != -1 else len(head)]
    return bool(_ID_LINE.search(front))


def has_tasks(directory: Path) -> bool:
    """O diretório contém ao menos um arquivo de task?"""
    return directory.is_dir() and any(_looks_like_task(p) for p in _task_files(directory))


def resolve_backlog_dir(path: Path) -> Path:
    path = Path(path).expanduser()
    for candidate in (path / "backlog", path):
        if has_tasks(candidate):
            return candidate.resolve() if not candidate.is_absolute() else candidate
    raise BacklogNotFound(path)


def load_backlog(path: Path) -> Backlog:
    directory = resolve_backlog_dir(path)
    tasks: list[Task] = []
    warnings: list[str] = []
    for file in _task_files(directory):
        if not _looks_like_task(file):
            continue
        try:
            tasks.append(parse_task(file))
        except ParseError as exc:
            warnings.append(str(exc))
    return Backlog(directory, tuple(_dedupe(tasks, warnings)), tuple(warnings))


def _mtime(task: Task) -> float:
    try:
        return task.path.stat().st_mtime
    except OSError:
        return float("inf")


def _dedupe(tasks: list[Task], warnings: list[str]) -> list[Task]:
    """Ids repetidos: fica o arquivo mais antigo; os outros viram aviso."""
    kept: dict[str, Task] = {}
    for task in sorted(tasks, key=lambda t: (_mtime(t), t.path.name)):
        key = task.id.casefold()
        if key in kept:
            warnings.append(
                _("{file}: duplicate id {id} (already used by {other})").format(
                    file=task.path.name, id=task.id, other=kept[key].path.name
                )
            )
        else:
            kept[key] = task
    return [t for t in tasks if kept.get(t.id.casefold()) is t]


def snapshot(directory: Path) -> dict[str, float]:
    """Nome → mtime dos .md do diretório; usado para detectar mudanças."""
    out: dict[str, float] = {}
    for file in _task_files(directory) if directory.is_dir() else []:
        try:
            out[file.name] = file.stat().st_mtime
        except OSError:
            pass
    return out
