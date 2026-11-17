"""Aplicação Textual."""

from __future__ import annotations

from pathlib import Path

from textual.app import App

from ..loader import Backlog, BacklogNotFound, load_backlog, snapshot
from ..model import Task
from ..recent import RecentDirs, default_recent_file
from .board import BoardScreen
from .confirm import ConfirmQuitScreen
from .detail import TaskDetailScreen


class TaskViewerApp(App):
    CSS_PATH = "app.tcss"
    TITLE = "Task Viewer"
    ENABLE_COMMAND_PALETTE = False

    def __init__(
        self,
        start: Path | None = None,
        explicit: bool = True,
        recent: RecentDirs | None = None,
        poll_interval: float = 2.0,
    ) -> None:
        super().__init__()
        self.start = start
        self.explicit = explicit
        self.recent = recent if recent is not None else RecentDirs(default_recent_file())
        self.poll_interval = poll_interval
        self.backlog: Backlog | None = None
        self._snapshot: dict[str, float] = {}
        self.board = BoardScreen()

    def get_default_screen(self) -> BoardScreen:
        return self.board

    async def on_mount(self) -> None:
        self.theme = "dracula"
        if self.start is not None:
            await self.open_path(self.start)
        if self.poll_interval > 0:
            self.set_interval(self.poll_interval, self.check_reload)

    # ---- backlog ---------------------------------------------------------------
    async def open_path(self, path: Path) -> bool:
        try:
            backlog = load_backlog(Path(path))
        except BacklogNotFound:
            return False
        await self._set_backlog(backlog, keep_selection=False)
        self.recent.add(backlog.dir)
        return True

    async def _set_backlog(self, backlog: Backlog, keep_selection: bool) -> None:
        changed_dir = self.backlog is None or self.backlog.dir != backlog.dir
        self.backlog = backlog
        self._snapshot = snapshot(backlog.dir)
        await self.board.show_backlog(backlog, keep_selection=keep_selection)
        if backlog.warnings and (changed_dir or not keep_selection):
            lines = "\n".join(backlog.warnings[:5])
            more = f"\n… e mais {len(backlog.warnings) - 5}" if len(backlog.warnings) > 5 else ""
            self.notify(lines + more, title="Arquivos ignorados", severity="warning", timeout=8)

    async def reload(self, quiet: bool = False) -> None:
        if self.backlog is None:
            return
        try:
            backlog = load_backlog(self.backlog.dir)
        except BacklogNotFound:
            self.notify("O backlog não tem mais tasks legíveis.", severity="error")
            return
        await self._set_backlog(backlog, keep_selection=True)
        if not quiet:
            self.notify(f"{len(backlog.tasks)} tasks recarregadas.", timeout=2)

    async def check_reload(self) -> None:
        if self.backlog is not None and snapshot(self.backlog.dir) != self._snapshot:
            await self.reload(quiet=True)

    # ---- ações -----------------------------------------------------------------
    async def action_reload(self) -> None:
        await self.reload()

    def open_task(self, task: Task) -> None:
        """Abre a task numa janela interna sobre a atual (pilha)."""
        self.push_screen(TaskDetailScreen(task, self.backlog))

    def action_confirm_quit(self) -> None:
        def done(yes: bool | None) -> None:
            if yes:
                self.exit("quit")

        self.push_screen(ConfirmQuitScreen(), done)
