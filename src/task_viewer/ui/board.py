"""Tela principal: quadro em três colunas."""

from __future__ import annotations

import asyncio
from dataclasses import replace
from pathlib import Path
from typing import ClassVar

from rich.text import Text
from textual import on
from textual.app import ComposeResult
from textual.binding import ActiveBinding, Binding, BindingType
from textual.containers import Horizontal
from textual.screen import Screen
from textual.widgets import Footer, Input, Static

from ..board import BoardModel
from ..i18n import N_, _, ngettext
from ..loader import Backlog
from ..model import Column
from ..sorting import SortKey
from . import palette as P
from .widgets import BoardColumn, TaskCard


def pretty_path(path: Path) -> str:
    try:
        return str(Path("~") / path.relative_to(Path.home()))
    except ValueError:
        return str(path)


class BoardScreen(Screen):
    AUTO_FOCUS = ""  # o teclado é do quadro; o filtro só recebe foco com '/'
    BINDINGS: ClassVar[list[BindingType]] = [
        Binding("up,k", "move(0,-1)", "↑", show=False),
        Binding("down,j", "move(0,1)", "↓", show=False),
        Binding("left,h", "move(-1,0)", "←", show=False),
        Binding("right,l", "move(1,0)", "→", show=False),
        Binding("pageup", "move(0,-5)", show=False),
        Binding("pagedown", "move(0,5)", show=False),
        Binding("home,g", "home", show=False),
        Binding("end,G", "end", show=False),
        Binding("enter", "open_selected", N_("Open")),
        Binding("o,ctrl+o", "app.open_dir", N_("Directory")),
        Binding("s", "cycle_sort", N_("Sort")),
        Binding("r", "reverse_sort", N_("Reverse")),
        Binding("p", "sort('PRIORITY')", "Priority", show=False),
        Binding("n", "sort('NAME')", "Name", show=False),
        Binding("slash", "filter", N_("Filter")),
        Binding("f5,ctrl+r", "app.reload", N_("Reload")),
        Binding("question_mark", "app.help", N_("Help")),
        Binding("q,escape", "app.confirm_quit", N_("Quit")),
    ]

    def __init__(self) -> None:
        super().__init__(id="board")
        self.model = BoardModel([])
        self.backlog: Backlog | None = None
        self.cards: dict[str, TaskCard] = {}
        self._filter_timer = None
        self._refresh_lock = asyncio.Lock()

    @property
    def active_bindings(self) -> dict[str, ActiveBinding]:
        """Atalhos com a descrição traduzida (é o que o rodapé mostra)."""
        return {
            key: active._replace(
                binding=replace(active.binding, description=_(active.binding.description))
            )
            for key, active in super().active_bindings.items()
        }

    def compose(self) -> ComposeResult:
        yield Static(id="topbar")
        yield Input(
            placeholder=_("filter by id, title, label…  (Enter keeps it, Esc clears it)"),
            id="filter",
        )
        with Horizontal(id="columns"):
            for column in Column:
                yield BoardColumn(column)
        yield Footer()

    async def on_mount(self) -> None:
        await self.refresh_board()

    # ---- dados ---------------------------------------------------------------
    def column_widget(self, column: Column) -> BoardColumn:
        return self.query_one(f"#col-{column.name.lower().replace('_', '-')}", BoardColumn)

    async def show_backlog(self, backlog: Backlog | None, keep_selection: bool = False) -> None:
        same_dir = (
            self.backlog is not None and backlog is not None and self.backlog.dir == backlog.dir
        )
        self.backlog = backlog
        tasks = backlog.tasks if backlog else ()
        if keep_selection and same_dir:
            self.model.set_tasks(tasks)
        else:
            self.model = BoardModel(
                tasks, self.model.key, self.model.reverse, self.model.filter_text
            )
        await self.refresh_board()

    async def refresh_board(self) -> None:
        """Sincroniza os cartões com o modelo sem remontar o que não mudou.

        Filtro só mostra/oculta; recarga atualiza cartões no lugar; só colunas
        cuja sequência de tasks mudou (ordem, inclusão, remoção) são remontadas.

        Um redesenho por vez: o app e a tela podem pedir juntos (ao iniciar, numa
        recarga) e, intercalados, montariam o mesmo cartão duas vezes.
        """
        async with self._refresh_lock:
            await self._refresh_board()

    async def _refresh_board(self) -> None:
        if not self.query(BoardColumn):
            return  # ainda não montada; on_mount desenha
        rebuild: list[Column] = []
        for column in Column:  # fase 1: remove antes de montar (ids únicos)
            widget = self.column_widget(column)
            wanted = [t.id for t in self.model.all_columns[column]]
            if [c.item.id for c in widget.cards] != wanted:
                await widget.list.remove_children()
                rebuild.append(column)
        for column in rebuild:  # fase 2: monta as colunas que mudaram
            cards = [TaskCard(t) for t in self.model.all_columns[column]]
            await self.column_widget(column).list.mount_all(cards)
        selected = self.model.selected
        visible = {t.id for tasks in self.model.columns.values() for t in tasks}
        self.cards = {}
        for column in Column:  # fase 3: conteúdo, visibilidade e seleção
            for card, task in zip(self.column_widget(column).cards, self.model.all_columns[column]):
                if card.item != task:
                    card.set_task(task)
                show = task.id in visible
                if card.display != show:
                    card.display = show
                is_selected = selected is not None and task.id == selected.id
                if card.has_class("selected") != is_selected:
                    card.set_class(is_selected, "selected")
                if show:
                    self.cards[task.id] = card
        self.update_chrome()
        self.call_after_refresh(self._scroll_selected)

    def update_chrome(self) -> None:
        for column in Column:
            self.column_widget(column).set_title(
                len(self.model.columns[column]),
                active=column is self.model.col and self.model.selected is not None,
            )
        bar = Text()
        bar.append(" ◆ Task Viewer ", style=f"bold {P.BACKGROUND} on {P.PURPLE}")
        bar.append("  ")
        if self.backlog is None:
            bar.append(_("no backlog open — press o to choose a directory"), style=P.COMMENT)
        else:
            bar.append(pretty_path(self.backlog.dir), style=f"bold {P.CYAN}")
            bar.append("   │  ", style=P.COMMENT)
            total = self.model.total
            if self.model.filter_text.strip():
                count = ngettext("{n} of {total} task", "{n} of {total} tasks", total)
                bar.append(count.format(n=self.model.visible, total=total), style=P.FOREGROUND)
                bar.append("  " + _("filter:") + " ", style=P.COMMENT)
                bar.append(self.model.filter_text, style=f"bold {P.YELLOW}")
            else:
                bar.append(
                    ngettext("{n} task", "{n} tasks", total).format(n=total), style=P.FOREGROUND
                )
            bar.append("  │  " + _("order:") + " ", style=P.COMMENT)
            arrow = "↓" if self.model.reverse else "↑"
            bar.append(f"{self.model.key.label} {arrow}", style=f"bold {P.GREEN}")
            if self.backlog.warnings:
                n = len(self.backlog.warnings)
                skipped = ngettext("{n} file skipped", "{n} files skipped", n).format(n=n)
                bar.append("  │  ⚠ " + skipped, style=P.ORANGE)
        self.query_one("#topbar", Static).update(bar)

    def _apply_selection(self, previous_id: str | None) -> None:
        current = self.model.selected
        if previous_id and previous_id in self.cards:
            self.cards[previous_id].remove_class("selected")
        if current and current.id in self.cards:
            self.cards[current.id].add_class("selected")
        self.update_chrome()
        self._scroll_selected()

    def _scroll_selected(self) -> None:
        current = self.model.selected
        if current and current.id in self.cards:
            self.cards[current.id].scroll_visible(animate=False)

    # ---- ações -----------------------------------------------------------------
    def action_move(self, dx: int, dy: int) -> None:
        before = self.model.selected
        self.model.move(dx, dy)
        self._apply_selection(before.id if before else None)

    def action_home(self) -> None:
        before = self.model.selected
        self.model.home()
        self._apply_selection(before.id if before else None)

    def action_end(self) -> None:
        before = self.model.selected
        self.model.end()
        self._apply_selection(before.id if before else None)

    def action_open_selected(self) -> None:
        task = self.model.selected
        if task is not None:
            self.app.open_task(task)

    async def action_cycle_sort(self) -> None:
        self.model.set_sort(self.model.key.next(), self.model.reverse)
        await self.refresh_board()

    async def action_reverse_sort(self) -> None:
        self.model.set_sort(self.model.key, not self.model.reverse)
        await self.refresh_board()

    async def action_sort(self, key: str) -> None:
        self.model.set_sort(SortKey[key], False)
        await self.refresh_board()

    def action_filter(self) -> None:
        box = self.query_one("#filter", Input)
        box.add_class("visible")
        box.focus()

    DEBOUNCE_OVER = 150  # tasks; acima disso o filtro espera a digitação parar
    DEBOUNCE_SECONDS = 0.2

    @on(Input.Changed, "#filter")
    async def _filter_changed(self, event: Input.Changed) -> None:
        if self._filter_timer is not None:
            self._filter_timer.stop()
            self._filter_timer = None
        if self.model.total > self.DEBOUNCE_OVER:
            self._filter_timer = self.set_timer(
                self.DEBOUNCE_SECONDS, lambda: self._apply_filter(event.value)
            )
        else:
            await self._apply_filter(event.value)

    async def _apply_filter(self, text: str) -> None:
        self._filter_timer = None
        self.model.set_filter(text)
        await self.refresh_board()

    @on(Input.Submitted, "#filter")
    def _filter_submitted(self) -> None:
        box = self.query_one("#filter", Input)
        if not box.value.strip():
            box.remove_class("visible")
        self.set_focus(None)

    async def on_key(self, event) -> None:
        box = self.query_one("#filter", Input)
        if event.key == "escape" and self.focused is box:
            event.stop()
            event.prevent_default()
            if self._filter_timer is not None:
                self._filter_timer.stop()
                self._filter_timer = None
            box.value = ""
            box.remove_class("visible")
            self.set_focus(None)
            self.model.set_filter("")
            await self.refresh_board()

    @on(TaskCard.Clicked)
    def _card_clicked(self, event: TaskCard.Clicked) -> None:
        before = self.model.selected
        if self.model.select_id(event.item.id):
            self._apply_selection(before.id if before else None)
            self.app.open_task(event.item)
