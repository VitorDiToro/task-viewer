import asyncio
from pathlib import Path

from task_viewer.model import Column
from task_viewer.sorting import SortKey
from task_viewer.ui.board import BoardScreen

from .conftest import SIZE, text_of


def col_ids(board, col):
    return [c.item.id for c in board.column_widget(col).cards]


async def test_three_columns_with_counts(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        board = app.screen
        assert isinstance(board, BoardScreen)
        assert text_of(board.query_one("#title-todo")) == "To Do (3)"
        assert text_of(board.query_one("#title-in-progress")) == "In Progress (1)"
        assert text_of(board.query_one("#title-done")) == "Done (2)"
        assert col_ids(board, Column.TODO) == ["task-3", "task-10", "task-5"]
        assert col_ids(board, Column.DONE) == ["task-1", "task-4"]


async def test_done_and_refused_classes(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        board = app.screen
        assert board.cards["task-1"].has_class("done")
        assert not board.cards["task-1"].has_class("refused")
        assert board.cards["task-4"].has_class("refused")
        assert not board.cards["task-4"].has_class("done")


async def test_arrow_navigation_moves_selected_class(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        board = app.screen
        assert board.cards["task-3"].has_class("selected")
        await pilot.press("down")
        assert board.cards["task-10"].has_class("selected")
        assert not board.cards["task-3"].has_class("selected")
        await pilot.press("right")
        assert board.cards["task-2"].has_class("selected")
        await pilot.press("l", "j")
        assert board.cards["task-4"].has_class("selected")
        await pilot.press("h", "h")
        assert board.cards["task-10"].has_class("selected")
        await pilot.press("end")
        assert board.cards["task-5"].has_class("selected")
        await pilot.press("home")
        assert board.cards["task-3"].has_class("selected")


async def test_sort_keys(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        board = app.screen
        await pilot.press("n")
        assert board.model.key is SortKey.NAME
        assert col_ids(board, Column.TODO) == ["task-10", "task-5", "task-3"]
        assert "name" in text_of(board.query_one("#topbar"))
        await pilot.press("r")
        assert col_ids(board, Column.TODO) == ["task-3", "task-5", "task-10"]
        await pilot.press("p")
        assert board.model.key is SortKey.PRIORITY and board.model.reverse is False
        await pilot.press("s")
        assert board.model.key is SortKey.NAME
        await pilot.press("s")
        assert board.model.key is SortKey.ID
        assert col_ids(board, Column.TODO) == ["task-3", "task-5", "task-10"]


async def test_selection_kept_when_sorting(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        board = app.screen
        await pilot.press("down", "down")
        assert board.model.selected.id == "task-5"
        await pilot.press("n")
        assert board.cards["task-5"].has_class("selected")


async def test_topbar_shows_path_and_count(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        top = text_of(app.screen.query_one("#topbar"))
        assert str(Path("proj", "backlog")) in top
        assert "6 tasks" in top


async def test_filter_with_no_match_and_enter_does_nothing(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        board = app.screen
        await pilot.press("slash")
        await pilot.press(*"zzz")
        await pilot.press("enter")
        assert board.model.visible == 0
        await pilot.press("down", "left", "right", "enter")
        assert app.screen is board
        await pilot.press("slash", "ctrl+u", *"gui", "enter")
        assert board.model.visible == 1
        assert list(board.cards) == ["task-3"]


async def test_escape_in_filter_clears_it(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        board = app.screen
        await pilot.press("slash", *"gui")
        assert board.model.visible == 1
        await pilot.press("escape")
        assert board.model.visible == 6
        assert app.screen is board


async def test_warning_notification_for_broken_files(make_app, fixture_backlog):
    app = make_app(fixture_backlog)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        assert any("task-6-quebrada.md" in n.message for n in app._notifications)


async def test_ids_that_sanitize_alike_do_not_crash(make_app, tmp_path):
    from task_viewer.ui.widgets import safe_id

    assert (
        len({safe_id(x) for x in ["tarefa-ç", "tarefa-é", "task-1.1", "task-1_1", "task-1_2e_1"]})
        == 5
    )
    d = tmp_path / "backlog"
    d.mkdir()
    (d / "a.md").write_text("---\nid: tarefa-ç\n---\n", encoding="utf-8")
    (d / "b.md").write_text("---\nid: tarefa-é\n---\n", encoding="utf-8")
    app = make_app(d)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        assert set(app.board.cards) == {"tarefa-ç", "tarefa-é"}


async def test_vanished_backlog_reports_once(make_app, project):
    import shutil

    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        shutil.rmtree(project / "backlog")
        for _ in range(3):
            await app.check_reload()
        await pilot.pause()
        errors = [n for n in app._notifications if n.severity == "error"]
        assert len(errors) == 1


async def test_filter_and_reload_reuse_card_widgets(make_app, project):
    import os
    import time

    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        board = app.board
        before = dict(board.cards)
        await pilot.press("slash", *"gui")
        await pilot.press("escape")
        await pilot.pause()
        assert all(board.cards[k] is v for k, v in before.items())
        f = project / "backlog" / "task-10-arvore.md"
        f.write_text(f.read_text(encoding="utf-8").replace("Árvore", "Floresta"), encoding="utf-8")
        t = time.time() + 10
        os.utime(f, (t, t))
        await app.check_reload()
        await pilot.pause()
        assert board.cards["task-2"] is before["task-2"]
        assert "Floresta" in text_of(board.cards["task-10"])


async def test_filtered_out_cards_are_hidden(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        await pilot.press("slash", *"gui", "enter")
        await pilot.pause()
        board = app.board
        visible = [k for k, c in board.cards.items() if c.display]
        assert visible == ["task-3"]
        assert text_of(board.query_one("#title-todo")) == "To Do (1)"


async def test_filter_is_debounced_on_large_backlogs(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        board = app.board
        board.DEBOUNCE_OVER = 0  # trata o backlog como grande
        await pilot.press("slash", *"gui")
        assert board.model.visible == 6
        await pilot.pause(0.4)
        assert board.model.visible == 1


async def test_overlapping_refreshes_mount_each_card_once(make_app, project):
    """Ao iniciar, o app e a tela desenham o quadro ao mesmo tempo."""
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        board = app.screen
        for column in Column:
            await board.column_widget(column).list.remove_children()
        await asyncio.gather(board.refresh_board(), board.refresh_board())
        assert col_ids(board, Column.TODO) == ["task-3", "task-10", "task-5"]
        assert col_ids(board, Column.IN_PROGRESS) == ["task-2"]
        assert col_ids(board, Column.DONE) == ["task-1", "task-4"]
