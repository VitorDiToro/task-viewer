"""Widgets do quadro: cartão de task e coluna."""

from __future__ import annotations

import re

from rich.text import Text
from textual.containers import Vertical, VerticalScroll
from textual.message import Message
from textual.widgets import Static

from ..i18n import _
from ..model import Column, Status, Task
from . import palette as P

_SAFE = re.compile(r"[^A-Za-z0-9_-]")


def safe_id(raw: str) -> str:
    """Converte um id de task num id de widget válido e único (injetivo).

    '_' e os caracteres fora de [A-Za-z0-9-] viram `_<hex>_`, então dois ids
    diferentes nunca colidem.
    """
    return "".join(c if c.isascii() and (c.isalnum() or c == "-") else f"_{ord(c):x}_" for c in raw)


def progress_bar(done: int, total: int, width: int = 8) -> str:
    if total <= 0:
        return ""
    filled = round(width * done / total)
    return "━" * filled + "─" * (width - filled)


def card_text(task: Task) -> Text:
    dim = task.status is Status.DONE
    refused = task.status is Status.REFUSED
    text = Text(no_wrap=False, overflow="fold")
    text.append(task.id, style=f"bold {P.COMMENT if dim else (P.RED if refused else P.PINK)}")
    text.append("  ")
    if task.status in (Status.DONE, Status.REFUSED, Status.UNKNOWN):
        glyph, color = P.STATUS_GLYPH[task.status]
        label = task.raw_status if task.status is Status.UNKNOWN else task.status.value
        text.append(f"{glyph} {label}", style=f"bold {P.COMMENT if dim else color}")
        text.append("  ")
    glyph, color = P.PRIORITY_GLYPH[task.priority]
    if task.priority.name == "UNKNOWN" and task.raw_priority:
        glyph = f"◆ {task.raw_priority}"
    text.append(glyph, style=P.COMMENT if dim else color)
    text.append("\n")
    title = task.title or _("(untitled)")
    if dim:
        text.append(title, style=P.COMMENT)
    elif refused:
        text.append(title, style=f"strike {P.FOREGROUND}")
    else:
        text.append(title, style=f"bold {P.FOREGROUND}")
    done, total = task.criteria_progress
    extras = []
    if total:
        extras.append(
            (
                f"{progress_bar(done, total)} {done}/{total}",
                P.COMMENT if dim else (P.GREEN if done == total else P.PURPLE),
            )
        )
    if task.labels:
        extras.append(("  ".join(f"#{lb}" for lb in task.labels), P.COMMENT if dim else P.CYAN))
    if extras:
        text.append("\n")
        for i, (chunk, style) in enumerate(extras):
            if i:
                text.append("  ")
            text.append(chunk, style=style)
    return text


class TaskCard(Static):
    """Cartão clicável de uma task no quadro."""

    class Clicked(Message):
        def __init__(self, task: Task) -> None:
            super().__init__()
            self.item = task

    def __init__(self, task: Task, selected: bool = False) -> None:
        classes = ["card"]
        if task.status is Status.DONE:
            classes.append("done")
        elif task.status is Status.REFUSED:
            classes.append("refused")
        elif task.status is Status.UNKNOWN:
            classes.append("unknown")
        if selected:
            classes.append("selected")
        super().__init__(card_text(task), id=f"card-{safe_id(task.id)}", classes=" ".join(classes))
        self.item = task

    def set_task(self, task: Task) -> None:
        """Atualiza o cartão no lugar (recarga), sem remontar o widget."""
        self.item = task
        self.set_class(task.status is Status.DONE, "done")
        self.set_class(task.status is Status.REFUSED, "refused")
        self.set_class(task.status is Status.UNKNOWN, "unknown")
        self.update(card_text(task))

    def on_click(self) -> None:
        self.post_message(self.Clicked(self.item))


class CardList(VerticalScroll, can_focus=False):
    """Lista rolável de cartões (não recebe foco: o teclado é do quadro)."""

    @property
    def cards(self) -> list[TaskCard]:
        return list(self.query_children(TaskCard))


class BoardColumn(Vertical):
    def __init__(self, column: Column) -> None:
        key = column.name.lower().replace("_", "-")
        super().__init__(id=f"col-{key}", classes=f"column column-{key}")
        self.column = column
        self.key = key

    def compose(self):
        yield Static(self.column.title, id=f"title-{self.key}", classes="column-title")
        yield CardList(id=f"list-{self.key}")

    @property
    def list(self) -> CardList:
        return self.query_one(CardList)

    @property
    def cards(self) -> list[TaskCard]:
        return self.list.cards

    def set_title(self, count: int, active: bool) -> None:
        title = Text()
        color = P.COLUMN_COLOR[self.column]
        title.append(self.column.title, style=f"bold {color}")
        title.append(f" ({count})", style=P.FOREGROUND if active else P.COMMENT)
        self.query_one(".column-title", Static).update(title)
        self.set_class(active, "active")
