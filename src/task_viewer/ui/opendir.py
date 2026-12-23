"""Seletor de diretório: caminho digitado, recentes ou árvore."""

from __future__ import annotations

import os
from collections.abc import Iterable
from functools import lru_cache
from pathlib import Path
from string import Formatter
from typing import ClassVar

from rich.text import Text
from textual import on
from textual.app import ComposeResult
from textual.binding import Binding, BindingType
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.suggester import Suggester
from textual.widgets import DirectoryTree, Input, OptionList, Static
from textual.widgets.option_list import Option

from ..i18n import _
from ..loader import BacklogNotFound, has_tasks, resolve_backlog_dir
from . import palette as P
from .board import pretty_path


class PathSuggester(Suggester):
    """Completa o último trecho do caminho com subdiretórios existentes."""

    def __init__(self) -> None:
        super().__init__(use_cache=False, case_sensitive=True)

    async def get_suggestion(self, value: str) -> str | None:
        if not value:
            return None
        expanded = os.path.expanduser(value)
        parent, prefix = os.path.split(expanded)
        if not prefix:
            return None
        try:
            names = sorted(
                e.name
                for e in os.scandir(parent or ".")
                if e.is_dir() and e.name.startswith(prefix)
            )
        except OSError:
            return None
        visible = [n for n in names if not n.startswith(".")] or names
        if not visible:
            return None
        return value + visible[0][len(prefix) :] + "/"


@lru_cache(maxsize=2048)
def _backlog_kind(path: str) -> str:
    p = Path(path)
    try:
        if has_tasks(p):
            return "backlog"
        if has_tasks(p / "backlog"):
            return "project"
    except OSError:
        pass
    return ""


def decorate_label(label: Text, path: Path) -> Text:
    """Acrescenta um marcador às pastas que são (ou contêm) um backlog."""
    kind = _backlog_kind(str(path))
    if not kind:
        return label
    out = label.copy()
    out.append("  ◆ backlog" if kind == "project" else "  ◆ tasks", style=f"bold {P.GREEN}")
    return out


def highlight_fields(template: str, **fields: str) -> Text:
    """Preenche os `{campos}` da frase traduzida, destacando-os."""
    out = Text()
    for literal, field, *_rest in Formatter().parse(template):
        out.append(literal, style=P.FOREGROUND)
        if field:
            out.append(fields[field], style=f"bold {P.CYAN}")
    return out


class DirTree(DirectoryTree):
    """Árvore só com diretórios (sem os ocultos); 'o' abre o destacado."""

    BINDINGS: ClassVar[list[BindingType]] = [
        Binding("o", "open_highlighted", "Open this one", show=False)
    ]

    def filter_paths(self, paths: Iterable[Path]) -> Iterable[Path]:
        return [p for p in paths if p.is_dir() and not p.name.startswith(".")]

    def render_label(self, node, base_style, style) -> Text:
        label = super().render_label(node, base_style, style)
        if node.data is None:
            return label
        return decorate_label(label, Path(node.data.path))

    async def action_open_highlighted(self) -> None:
        node = self.cursor_node
        if node is not None and node.data is not None:
            await self.screen.submit(Path(node.data.path))


def _tree_root(current: Path | None) -> Path:
    if current is not None:
        project = current.parent if current.name == "backlog" else current
        return project.parent
    return Path.cwd()


class OpenDirScreen(ModalScreen[None]):
    AUTO_FOCUS = "#path"
    BINDINGS: ClassVar[list[BindingType]] = [Binding("escape", "cancel", "Cancel")]

    def __init__(self, current: Path | None, recent: list[Path]) -> None:
        super().__init__()
        self.current = current
        self.recent = recent

    def compose(self) -> ComposeResult:
        start = ""
        if self.current is not None:
            start = str(self.current.parent if self.current.name == "backlog" else self.current)
        with Vertical(id="open-dialog", classes="dialog"):
            yield Static(
                highlight_fields(
                    _("Point to the {backlog} folder or to the {project} folder that contains it."),
                    backlog="backlog/",
                    project=_("project"),
                ),
                id="open-intro",
            )
            yield Input(
                value=start,
                placeholder=_("~/Projects/my-project"),
                suggester=PathSuggester(),
                id="path",
            )
            yield Static(id="path-status")
            with Horizontal(id="open-panes"):
                with Vertical(id="recent-pane"):
                    yield Static(_("Recent"), classes="pane-title")
                    yield OptionList(
                        *[Option(pretty_path(p), id=str(p)) for p in self.recent],
                        id="recent",
                    )
                with Vertical(id="tree-pane"):
                    yield Static(_("Browse"), classes="pane-title")
                    yield DirTree(str(_tree_root(self.current)), id="tree")
            yield Static(
                Text(
                    _(
                        "Enter opens · → completes the path · Tab switches panes"
                        " · in the tree: Enter expands, o opens · Esc cancels"
                    ),
                    style=P.COMMENT,
                ),
                id="open-hint",
            )

    def on_mount(self) -> None:
        _backlog_kind.cache_clear()
        self.query_one("#open-dialog").border_title = " " + _("Open backlog") + " "
        self._validate(self.query_one("#path", Input).value)

    # ---- validação ao vivo -------------------------------------------------------
    def _validate(self, value: str) -> None:
        status = self.query_one("#path-status", Static)
        if not value.strip():
            status.update(Text(_("type a path"), style=P.COMMENT))
            return
        try:
            found = resolve_backlog_dir(Path(value.strip()))
        except (BacklogNotFound, OSError):
            status.update(Text(_("✗ no backlog here"), style=P.RED))
            return
        status.update(
            Text.assemble(
                (_("✓ backlog found:") + " ", P.GREEN), (pretty_path(found), f"bold {P.GREEN}")
            )
        )

    @on(Input.Changed, "#path")
    def _path_changed(self, event: Input.Changed) -> None:
        self._validate(event.value)

    # ---- confirmação -------------------------------------------------------------
    @on(Input.Submitted, "#path")
    async def _path_submitted(self, event: Input.Submitted) -> None:
        if event.value.strip():
            await self.submit(Path(event.value.strip()))

    @on(OptionList.OptionSelected, "#recent")
    async def _recent_selected(self, event: OptionList.OptionSelected) -> None:
        await self.submit(Path(event.option.id))

    @on(DirectoryTree.DirectorySelected, "#tree")
    def _tree_selected(self, event: DirectoryTree.DirectorySelected) -> None:
        box = self.query_one("#path", Input)
        box.value = str(event.path)
        box.cursor_position = len(box.value)

    async def submit(self, path: Path) -> None:
        if await self.app.open_path(path):
            self.dismiss()

    def action_cancel(self) -> None:
        self.dismiss()
