"""Leitura de um arquivo de task (frontmatter YAML + seções `## `)."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

from .i18n import _
from .model import Priority, Section, Status, Task

_HEADING = re.compile(r"^##[ \t]+(.+?)[ \t]*#*[ \t]*$", re.MULTILINE)


class ParseError(Exception):
    def __init__(self, path: Path, message: str) -> None:
        super().__init__(f"{path.name}: {message}")
        self.path = path
        self.message = message


def _split_frontmatter(text: str, path: Path) -> tuple[str, str]:
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        raise ParseError(path, _("no YAML frontmatter (---)"))
    for i in range(1, len(lines)):
        if lines[i].strip() in ("---", "..."):
            return "\n".join(lines[1:i]), "\n".join(lines[i + 1 :])
    raise ParseError(path, _("frontmatter without the closing ---"))


def _text(value: object) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _tuple(value: object) -> tuple[str, ...]:
    if value is None or value == "":
        return ()
    if isinstance(value, (list, tuple)):
        return tuple(_text(v) for v in value if _text(v))
    return (_text(value),)


def _sections(body: str) -> tuple[Section, ...]:
    matches = list(_HEADING.finditer(body))
    out = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        out.append(Section(m.group(1).strip(), body[m.end() : end].strip()))
    return tuple(out)


def parse_task_text(text: str, path: Path) -> Task:
    text = text.lstrip("﻿").replace("\r\n", "\n").replace("\r", "\n")
    front, body = _split_frontmatter(text, path)
    try:
        meta = yaml.safe_load(front) if front.strip() else {}
    except yaml.YAMLError as exc:
        first = str(exc).splitlines()[0] if str(exc) else "?"
        raise ParseError(path, _("invalid YAML ({error})").format(error=first)) from exc
    if not isinstance(meta, dict):
        raise ParseError(path, _("frontmatter is not a key: value map"))
    task_id = _text(meta.get("id"))
    if not task_id:
        raise ParseError(path, _("missing 'id' field"))
    raw_status = _text(meta.get("status")) or "To Do"
    raw_priority = _text(meta.get("priority")) or "medium"
    return Task(
        id=task_id,
        title=_text(meta.get("title")),
        status=Status.parse(raw_status),
        raw_status=raw_status,
        priority=Priority.parse(raw_priority),
        raw_priority=raw_priority,
        assignee=_tuple(meta.get("assignee")),
        created_date=_text(meta.get("created_date")),
        labels=_tuple(meta.get("labels")),
        dependencies=_tuple(meta.get("dependencies")),
        child_of=_text(meta.get("child_of")),
        related_to=_tuple(meta.get("related_to")),
        sp_spec=_text(meta.get("SP-spec")),
        sp_plans=_tuple(meta.get("SP-plans")),
        sections=_sections(body),
        path=path,
    )


def parse_task(path: Path) -> Task:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ParseError(path, _("could not be read ({error})").format(error=exc)) from exc
    return parse_task_text(text, path)
