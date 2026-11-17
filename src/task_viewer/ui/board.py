"""Tela principal: quadro em três colunas."""

from __future__ import annotations

from pathlib import Path

from rich.text import Text
from textual import on
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal
from textual.screen import Screen
from textual.widgets import Footer, Input, Static

from ..board import BoardModel
from ..loader import Backlog
from ..model import Column
from ..sorting import SortKey
from . import palette as P
from .widgets import BoardColumn, TaskCard


def pretty_path(path: Path) -> str:
    try:
        return "~/" + str(path.relative_to(Path.home()))
    except ValueError:
        return str(path)


class BoardScreen(Screen):
    AUTO_FOCUS = ""  # o teclado é do quadro; o filtro só recebe foco com '/'
    BINDINGS = [
        Binding("up,k", "move(0,-1)", "↑", show=False),
        Binding("down,j", "move(0,1)", "↓", show=False),
        Binding("left,h", "move(-1,0)", "←", show=False),
        Binding("right,l", "move(1,0)", "→", show=False),
        Binding("pageup", "move(0,-5)", show=False),
        Binding("pagedown", "move(0,5)", show=False),
        Binding("home,g", "home", show=False),
        Binding("end,G", "end", show=False),
        Binding("enter", "open_selected", "Abrir"),
        Binding("o,ctrl+o", "app.open_dir", "Diretório"),
        Binding("s", "cycle_sort", "Ordenar"),
        Binding("r", "reverse_sort", "Inverter"),
        Binding("p", "sort('PRIORITY')", "Prioridade", show=False),
        Binding("n", "sort('NAME')", "Nome", show=False),
        Binding("slash", "filter", "Filtrar"),
        Binding("f5,ctrl+r", "app.reload", "Recarregar"),
        Binding("question_mark", "app.help", "Ajuda"),
        Binding("q,escape", "app.confirm_quit", "Sair"),
    ]

    def __init__(self) -> None:
        super().__init__(id="board")
        self.model = BoardModel([])
        self.backlog: Backlog | None = None
        self.cards: dict[str, TaskCard] = {}

    def compose(self) -> ComposeResult:
        yield Static(id="topbar")
        yield Input(placeholder="filtrar por id, título, label…  (Enter mantém, Esc limpa)", id="filter")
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
        same_dir = self.backlog is not None and backlog is not None and self.backlog.dir == backlog.dir
        self.backlog = backlog
        tasks = backlog.tasks if backlog else ()
        if keep_selection and same_dir:
            self.model.set_tasks(tasks)
        else:
            self.model = BoardModel(tasks, self.model.key, self.model.reverse, self.model.filter_text)
        await self.refresh_board()

    async def refresh_board(self) -> None:
        if not self.query(BoardColumn):
            return  # ainda não montada; on_mount desenha
        selected = self.model.selected
        self.cards = {}
        for column in Column:
            widget = self.column_widget(column)
            cards = [TaskCard(t, selected=(t is selected)) for t in self.model.columns[column]]
            await widget.list.remove_children()
            await widget.list.mount_all(cards)
            for card in cards:
                self.cards[card.item.id] = card
        self.update_chrome()
        self.call_after_refresh(self._scroll_selected)

    def update_chrome(self) -> None:
        for column in Column:
            self.column_widget(column).set_title(
                len(self.model.columns[column]), active=column is self.model.col and self.model.selected is not None
            )
        bar = Text()
        bar.append(" ◆ Task Viewer ", style=f"bold {P.BACKGROUND} on {P.PURPLE}")
        bar.append("  ")
        if self.backlog is None:
            bar.append("nenhum backlog aberto — pressione o para escolher um diretório", style=P.COMMENT)
        else:
            bar.append(pretty_path(self.backlog.dir), style=f"bold {P.CYAN}")
            bar.append("   │  ", style=P.COMMENT)
            total = self.model.total
            if self.model.filter_text.strip():
                bar.append(f"{self.model.visible} de {total} tasks", style=P.FOREGROUND)
                bar.append("  filtro: ", style=P.COMMENT)
                bar.append(self.model.filter_text, style=f"bold {P.YELLOW}")
            else:
                bar.append(f"{total} tasks", style=P.FOREGROUND)
            bar.append("  │  ordem: ", style=P.COMMENT)
            arrow = "↓" if self.model.reverse else "↑"
            bar.append(f"{self.model.key.label} {arrow}", style=f"bold {P.GREEN}")
            if self.backlog.warnings:
                n = len(self.backlog.warnings)
                bar.append(f"  │  ⚠ {n} arquivo{'s' if n > 1 else ''} ignorado{'s' if n > 1 else ''}", style=P.ORANGE)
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

    @on(Input.Changed, "#filter")
    async def _filter_changed(self, event: Input.Changed) -> None:
        self.model.set_filter(event.value)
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
            box.value = ""
            box.remove_class("visible")
            self.set_focus(None)
            self.model.set_filter("")
            await self.refresh_board()

    @on(TaskCard.Clicked)
    def _card_clicked(self, event: TaskCard.Clicked) -> None:
        before = self.model.selected
        if self.model.select_id(event.task.id):
            self._apply_selection(before.id if before else None)
            self.app.open_task(event.task)
