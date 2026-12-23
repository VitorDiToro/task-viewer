"""Tela de ajuda com os atalhos."""

from __future__ import annotations

from typing import ClassVar

from rich.table import Table
from rich.text import Text
from textual.app import ComposeResult
from textual.binding import Binding, BindingType
from textual.containers import Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import Static

from ..i18n import _
from . import palette as P


def sections() -> list[tuple[str, list[tuple[str, str]]]]:
    return [
        (
            _("Board"),
            [
                ("← → ↑ ↓  /  h l k j", _("move between columns and tasks")),
                ("Home / End  ·  PgUp / PgDn", _("first / last task, jump 5")),
                (_("Enter  or  click"), _("open the task")),
                ("s", _("cycle the sort order: priority → name → id")),
                ("p  /  n", _("sort by priority / by name")),
                ("r", _("reverse the order")),
                ("/", _("filter (Enter keeps it, Esc clears it)")),
                (_("o  or  Ctrl+O"), _("open another directory/project")),
                (_("F5  or  Ctrl+R"), _("reload (also reloads by itself when a file is saved)")),
                (_("q  or  Esc"), _("quit (asks for confirmation)")),
            ],
        ),
        (
            _("Task details"),
            [
                ("↑ ↓  /  k j", _("scroll the text one line")),
                (_("PgUp PgDn  /  b Space"), _("scroll one page")),
                ("Home End  /  g G", _("start / end")),
                ("Tab  /  Shift+Tab", _("next / previous field (circular)")),
                ("← →", _("choose the linked task in the focused field")),
                (_("Enter  or  click"), _("open the linked task on top")),
                (_("q  or  Esc"), _("close this window and go back to the previous one")),
            ],
        ),
        (
            _("Quit confirmation"),
            [("s  y", _("Yes")), ("n  Esc", _("No"))],
        ),
    ]


def help_table() -> Table:
    table = Table.grid(padding=(0, 3))
    table.add_column(style=f"bold {P.PINK}", no_wrap=True)
    table.add_column(style=P.FOREGROUND)
    for i, (title, rows) in enumerate(sections()):
        if i:
            table.add_row("", "")
        table.add_row(Text(title, style=f"bold {P.GREEN}"), "")
        for keys, what in rows:
            table.add_row(keys, what)
    return table


class HelpScreen(ModalScreen[None]):
    BINDINGS: ClassVar[list[BindingType]] = [
        Binding("escape,q,question_mark", "close", "Close", priority=True)
    ]

    def compose(self) -> ComposeResult:
        with Vertical(id="help-dialog", classes="dialog"):
            with VerticalScroll(id="help-body"):
                yield Static(help_table())
            yield Static(Text(_("q / Esc / ? closes"), style=P.COMMENT), id="help-hint")

    def on_mount(self) -> None:
        self.query_one("#help-dialog").border_title = " " + _("Shortcuts") + " "

    def action_close(self) -> None:
        self.dismiss()
