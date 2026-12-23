import os
import shutil
import time
from pathlib import Path

from task_viewer.recent import RecentDirs
from task_viewer.ui.alert import AlertScreen
from task_viewer.ui.board import BoardScreen
from task_viewer.ui.help import HelpScreen
from task_viewer.ui.opendir import OpenDirScreen, PathSuggester

from .conftest import SIZE, text_of


def other_project(project):
    """Segundo projeto com uma task só, ao lado do primeiro."""
    other = project.parent / "outro"
    (other / "backlog").mkdir(parents=True)
    (other / "backlog" / "task-1-unica.md").write_text(
        "---\nid: task-1\ntitle: Única\nstatus: In Progress\n---\n", encoding="utf-8"
    )
    return other


async def open_picker(pilot, app):
    await pilot.pause()
    await pilot.press("o")
    await pilot.pause()
    assert isinstance(app.screen, OpenDirScreen)
    return app.screen


async def submit_path(pilot, screen, path):
    screen.query_one("#path").value = str(path)
    await pilot.pause()
    await pilot.press("enter")
    await pilot.pause()


async def test_valid_project_switches_backlog(make_app, project):
    other = other_project(project)
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        screen = await open_picker(pilot, app)
        await submit_path(pilot, screen, other)
        assert isinstance(app.screen, BoardScreen)
        assert app.backlog.dir == other / "backlog"
        assert str(Path("outro", "backlog")) in text_of(app.board.query_one("#topbar"))
        assert list(app.board.cards) == ["task-1"]
        assert app.recent.items[0] == other / "backlog"


async def test_backlog_dir_itself_is_accepted(make_app, project):
    other = other_project(project)
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        screen = await open_picker(pilot, app)
        await submit_path(pilot, screen, other / "backlog")
        assert app.backlog.dir == other / "backlog"


async def test_invalid_dir_alerts_and_keeps_board(make_app, project, tmp_path):
    empty = tmp_path / "vazio"
    empty.mkdir()
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        screen = await open_picker(pilot, app)
        await submit_path(pilot, screen, empty)
        alert = app.screen
        assert isinstance(alert, AlertScreen)
        assert text_of(alert.query_one("#alert-message")) == (
            f"No backlog structure with tasks was found in {empty}"
        )
        await pilot.press("enter")
        await pilot.pause()
        assert app.screen is screen
        await pilot.press("escape")
        await pilot.pause()
        assert isinstance(app.screen, BoardScreen)
        assert app.backlog.dir == project / "backlog"
        assert len(app.board.cards) == 6


async def test_alert_shows_braces_in_the_path_as_is(make_app, project, tmp_path):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        screen = await open_picker(pilot, app)
        await submit_path(pilot, screen, tmp_path / "{path} {x}")
        assert "{path} {x}" in text_of(app.screen.query_one("#alert-message"))


async def test_alert_closes_with_escape_and_click(make_app, project, tmp_path):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        screen = await open_picker(pilot, app)
        await submit_path(pilot, screen, tmp_path / "nao-existe")
        await pilot.press("escape")
        await pilot.pause()
        assert app.screen is screen
        await submit_path(pilot, screen, tmp_path / "nao-existe")
        await pilot.click("#alert-ok")
        await pilot.pause()
        assert app.screen is screen


async def test_path_status_validates_live(make_app, project, tmp_path):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        screen = await open_picker(pilot, app)
        screen.query_one("#path").value = str(project)
        await pilot.pause()
        assert "✓" in text_of(screen.query_one("#path-status"))
        screen.query_one("#path").value = str(tmp_path)
        await pilot.pause()
        assert "✗" in text_of(screen.query_one("#path-status"))


async def test_recent_list_opens_selected(make_app, project, tmp_path):
    other = other_project(project)
    recent = RecentDirs(tmp_path / "r.json")
    recent.add(other / "backlog")
    app = make_app(project, recent=recent)
    async with app.run_test(size=SIZE) as pilot:
        screen = await open_picker(pilot, app)
        options = screen.query_one("#recent")
        assert options.option_count == 2  # o projeto atual entrou nos recentes ao abrir
        options.focus()
        await pilot.press("down", "enter")
        await pilot.pause()
        assert app.backlog.dir == other / "backlog"


async def test_escape_cancels_picker(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await open_picker(pilot, app)
        await pilot.press("escape")
        await pilot.pause()
        assert isinstance(app.screen, BoardScreen)


async def test_path_suggester(project):
    other_project(project)
    s = PathSuggester()
    assert await s.get_suggestion(str(project.parent) + "/ou") == str(project.parent) + "/outro/"
    assert await s.get_suggestion(str(project) + "/back") == str(project) + "/backlog/"
    assert await s.get_suggestion(str(project) + "/zzz") is None


async def test_start_explicit_invalid_shows_picker_and_alert(make_app, tmp_path):
    app = make_app(tmp_path, explicit=True)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        assert isinstance(app.screen, AlertScreen)
        assert isinstance(app.screen_stack[-2], OpenDirScreen)


async def test_start_cwd_invalid_falls_back_to_recent(make_app, project, tmp_path):
    recent = RecentDirs(tmp_path / "r.json")
    recent.add(tmp_path / "sumiu")
    recent.add(project / "backlog")
    app = make_app(tmp_path, explicit=False, recent=recent)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        assert isinstance(app.screen, BoardScreen)
        assert app.backlog.dir == project / "backlog"


async def test_reload_picks_up_external_changes(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        f = project / "backlog" / "task-10-arvore.md"
        f.write_text(
            f.read_text(encoding="utf-8").replace("status: to do", "status: Done"), encoding="utf-8"
        )
        t = time.time() + 10
        os.utime(f, (t, t))
        (project / "backlog" / "task-11-nova.md").write_text(
            "---\nid: task-11\ntitle: Nova\n---\n", encoding="utf-8"
        )
        await app.check_reload()
        await pilot.pause()
        assert app.board.cards["task-10"].has_class("done")
        assert "task-11" in app.board.cards


async def test_reload_keeps_selection(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        await pilot.press("right")
        assert app.board.model.selected.id == "task-2"
        shutil.copy(
            project / "backlog" / "task-1-fase-1-nucleo.md", project / "backlog" / "task-1-copia.md"
        )
        await pilot.press("f5")
        await pilot.pause()
        assert app.board.model.selected.id == "task-2"
        assert app.board.cards["task-2"].has_class("selected")


async def test_help_opens_and_closes(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        await pilot.press("question_mark")
        await pilot.pause()
        assert isinstance(app.screen, HelpScreen)
        await pilot.press("q")
        await pilot.pause()
        assert isinstance(app.screen, BoardScreen)


def test_backlog_marker(project, tmp_path):
    from rich.text import Text

    from task_viewer.ui.opendir import decorate_label

    assert "backlog" in decorate_label(Text("proj"), project).plain
    assert "backlog" in decorate_label(Text("backlog"), project / "backlog").plain
    plain = tmp_path / "nada"
    plain.mkdir()
    assert decorate_label(Text("nada"), plain).plain == "nada"
