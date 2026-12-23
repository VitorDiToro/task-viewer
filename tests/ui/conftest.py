import time
from pathlib import Path

import pytest

from task_viewer.recent import RecentDirs
from task_viewer.ui.app import TaskViewerApp

SIZE = (140, 45)


def text_of(widget) -> str:
    return str(widget.render())


async def wait_for(pilot, condition, timeout: float = 5.0) -> None:
    """Espera a condição valer; para o que o Textual monta depois da tela, como o rodapé."""
    deadline = time.monotonic() + timeout
    while not condition():
        assert time.monotonic() < deadline, "a condição não valeu a tempo"
        await pilot.pause(0.02)


@pytest.fixture
def make_app(tmp_path):
    def factory(start: Path | None, **kw) -> TaskViewerApp:
        kw.setdefault("recent", RecentDirs(tmp_path / "recent.json"))
        kw.setdefault("poll_interval", 0)
        return TaskViewerApp(start, **kw)

    return factory
