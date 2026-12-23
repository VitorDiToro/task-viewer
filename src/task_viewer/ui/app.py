"""Aplicação Textual."""

from __future__ import annotations

from pathlib import Path

from textual.app import App

from ..i18n import _, ngettext
from ..loader import Backlog, BacklogNotFound, load_backlog, snapshot
from ..model import Task
from ..recent import RecentDirs, default_recent_file
from .alert import AlertScreen
from .board import BoardScreen
from .confirm import ConfirmQuitScreen
from .detail import TaskDetailScreen
from .help import HelpScreen
from .opendir import OpenDirScreen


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
        await self._open_start()
        if self.poll_interval > 0:
            self.set_interval(self.poll_interval, self.check_reload)

    async def _open_start(self) -> None:
        """Abre o caminho inicial; sem ele, tenta os recentes; senão, o seletor com o alerta."""
        if self.start is None:
            return
        if await self.open_path(self.start, alert=False):
            return
        if not self.explicit:
            for candidate in self.recent.items:
                if await self.open_path(candidate, alert=False):
                    return
        self.action_open_dir()
        self.alert_not_found(self.start)

    # ---- backlog ---------------------------------------------------------------
    async def open_path(self, path: Path, alert: bool = True) -> bool:
        """Carrega o backlog de `path` (pasta backlog/ ou do projeto). Falhou → alerta."""
        try:
            backlog = load_backlog(Path(path))
        except BacklogNotFound:
            if alert:
                self.alert_not_found(path)
            return False
        await self._set_backlog(backlog, keep_selection=False)
        self.recent.add(backlog.dir)
        return True

    async def _set_backlog(self, backlog: Backlog, keep_selection: bool) -> None:
        changed_dir = self.backlog is None or self.backlog.dir != backlog.dir
        self.backlog = backlog
        self._snapshot = snapshot(backlog.dir)
        await self.board.show_backlog(backlog, keep_selection=keep_selection)
        if keep_selection:
            for screen in self.screen_stack:
                if isinstance(screen, TaskDetailScreen):
                    await screen.update_from(backlog)
        if backlog.warnings and (changed_dir or not keep_selection):
            lines = "\n".join(backlog.warnings[:5])
            if len(backlog.warnings) > 5:
                lines += "\n" + _("… and {n} more").format(n=len(backlog.warnings) - 5)
            self.notify(lines, title=_("Skipped files"), severity="warning", timeout=8)

    async def reload(self, quiet: bool = False) -> None:
        if self.backlog is None:
            return
        try:
            backlog = load_backlog(self.backlog.dir)
        except BacklogNotFound:
            self._snapshot = snapshot(self.backlog.dir)  # avisa uma vez só
            self.notify(_("The backlog no longer has readable tasks."), severity="error")
            return
        await self._set_backlog(backlog, keep_selection=True)
        if not quiet:
            n = len(backlog.tasks)
            message = ngettext("{n} task reloaded.", "{n} tasks reloaded.", n)
            self.notify(message.format(n=n), timeout=2)

    async def check_reload(self) -> None:
        if self.backlog is not None and snapshot(self.backlog.dir) != self._snapshot:
            await self.reload(quiet=True)

    def alert_not_found(self, path: Path) -> None:
        self.push_screen(
            AlertScreen(
                _("No backlog structure with tasks was found in {path}").format(
                    path=Path(path).expanduser()
                ),
                title=_("⚠  Backlog not found"),
            )
        )

    # ---- ações -----------------------------------------------------------------
    def action_open_dir(self) -> None:
        current = self.backlog.dir if self.backlog else None
        self.push_screen(OpenDirScreen(current, self.recent.items))

    def action_help(self) -> None:
        self.push_screen(HelpScreen())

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
