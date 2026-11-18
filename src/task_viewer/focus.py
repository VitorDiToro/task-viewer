"""Anel de foco da janela de detalhes (TAB / Shift+TAB / ← →)."""

from __future__ import annotations

from enum import Enum

from .model import Task


class FieldId(Enum):
    ID = "id"
    CHILD_OF = "child-of"
    DEPENDENCIES = "dependencies"
    RELATED_TO = "related-to"
    DESCRIPTION = "description"
    ACCEPTANCE = "acceptance"
    STEPS = "steps"


LINK_FIELDS = (FieldId.CHILD_OF, FieldId.DEPENDENCIES, FieldId.RELATED_TO)


class FocusRing:
    def __init__(self, fields: list[FieldId], links: dict[FieldId, list[str]]) -> None:
        self.fields = list(fields)
        self._links = {k: list(v) for k, v in links.items()}
        self._index = 0
        self.highlighted = False
        self.link_index = 0

    @classmethod
    def for_task(cls, task: Task) -> "FocusRing":
        links = {
            FieldId.CHILD_OF: [task.child_of] if task.child_of else [],
            FieldId.DEPENDENCIES: list(task.dependencies),
            FieldId.RELATED_TO: list(task.related_to),
        }
        fields = [FieldId.ID]
        fields += [f for f in LINK_FIELDS if links[f]]
        fields += [FieldId.DESCRIPTION, FieldId.ACCEPTANCE, FieldId.STEPS]
        return cls(fields, links)

    @property
    def current(self) -> FieldId:
        return self.fields[self._index]

    def links_for(self, field: FieldId) -> list[str]:
        return list(self._links.get(field, []))

    @property
    def selected_link(self) -> str | None:
        links = self._links.get(self.current, [])
        return links[self.link_index] if links else None

    def _go(self, index: int) -> None:
        self._index = index % len(self.fields)
        self.highlighted = True
        self.link_index = 0

    def next(self) -> None:
        self._go(self._index + 1)

    def prev(self) -> None:
        self._go(self._index - 1)

    def focus(self, field: FieldId, link_index: int = 0) -> None:
        self._go(self.fields.index(field))
        links = self._links.get(field, [])
        self.link_index = max(0, min(link_index, len(links) - 1)) if links else 0

    def left(self) -> None:
        if self._links.get(self.current):
            self.link_index = max(0, self.link_index - 1)

    def right(self) -> None:
        links = self._links.get(self.current, [])
        if links:
            self.link_index = min(len(links) - 1, self.link_index + 1)
