from task_viewer.focus import FieldId
from task_viewer.ui.board import BoardScreen
from task_viewer.ui.detail import TaskDetailScreen

from .conftest import SIZE, text_of

FIELD_IDS = [
    "f-id",
    "f-child-of",
    "f-dependencies",
    "f-related-to",
    "f-description",
    "f-acceptance",
    "f-steps",
]


def focused_ids(screen):
    return [w.id for w in screen.query(".field.focused")]


async def open_task3(pilot, app):
    """task-3 é a primeira do To Do (prioridade): Enter abre."""
    await pilot.pause()
    await pilot.press("enter")
    await pilot.pause()
    screen = app.screen
    assert isinstance(screen, TaskDetailScreen)
    assert screen.item.id == "task-3"
    return screen


async def test_enter_opens_detail(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await open_task3(pilot, app)


async def test_click_on_card_opens_detail(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        await pilot.click("#card-task-2")
        await pilot.pause()
        assert isinstance(app.screen, TaskDetailScreen)
        assert app.screen.item.id == "task-2"
        assert app.board.model.selected.id == "task-2"


async def test_header_order(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        screen = await open_task3(pilot, app)
        labels = [text_of(w) for w in screen.query(".header-label")]
        assert labels == ["ID", "Title", "Status", "Child of", "Dependencies", "Related to"]
        assert "Fase 2: GUI" in text_of(screen.query_one("#v-title"))
        assert "To Do" in text_of(screen.query_one("#v-status"))


async def test_absent_link_rows_not_rendered(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        await pilot.click("#card-task-4")
        await pilot.pause()
        screen = app.screen
        labels = [text_of(w) for w in screen.query(".header-label")]
        assert labels == ["ID", "Title", "Status"]
        assert len(screen.query("#f-child-of")) == 0
        sections = [text_of(w) for w in screen.query(".section-title")]
        assert sections == [
            "Description",
            "Acceptance Criteria",
            "Implementation Steps",
            "Reason for refusal",
        ]


async def test_initial_focus_not_highlighted(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        screen = await open_task3(pilot, app)
        assert screen.ring.current is FieldId.ID
        assert focused_ids(screen) == []


async def test_tab_cycle_and_wrap(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        screen = await open_task3(pilot, app)
        seen = []
        for _ in FIELD_IDS:
            await pilot.press("tab")
            seen.append(focused_ids(screen))
        assert seen == [[f] for f in FIELD_IDS[1:]] + [["f-id"]]


async def test_shift_tab_reverse(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        screen = await open_task3(pilot, app)
        await pilot.press("shift+tab")
        assert focused_ids(screen) == ["f-steps"]
        await pilot.press("shift+tab")
        assert focused_ids(screen) == ["f-acceptance"]


async def test_up_down_scroll_text(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        screen = await open_task3(pilot, app)
        body = screen.query_one("#detail-body")
        assert body.max_scroll_y > 10
        await pilot.press("down", "down", "down")
        await pilot.pause()
        assert body.scroll_y == 3
        await pilot.press("up")
        await pilot.pause()
        assert body.scroll_y == 2
        await pilot.press("end")
        await pilot.pause()
        assert body.scroll_y == body.max_scroll_y
        await pilot.press("home")
        await pilot.pause()
        assert body.scroll_y == 0


async def test_left_right_choose_link(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        screen = await open_task3(pilot, app)
        await pilot.press("tab", "tab")
        assert screen.ring.current is FieldId.DEPENDENCIES
        chosen = lambda: [c.target for c in screen.query(".chip.chosen")]
        assert chosen() == ["task-1"]
        await pilot.press("right")
        assert chosen() == ["task-99"]
        await pilot.press("left")
        assert chosen() == ["task-1"]


async def test_no_chip_chosen_outside_link_fields(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        screen = await open_task3(pilot, app)
        assert list(screen.query(".chip.chosen")) == []


async def test_enter_on_link_stacks_and_q_esc_pop_one_by_one(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await open_task3(pilot, app)
        await pilot.press("tab", "enter")  # child_of → task-1
        await pilot.pause()
        assert app.screen.item.id == "task-1"
        await pilot.press("tab", "enter")  # task-1 related_to → task-3
        await pilot.pause()
        assert app.screen.item.id == "task-3"
        assert len(app.screen_stack) == 4
        await pilot.press("q")
        await pilot.pause()
        assert app.screen.item.id == "task-1"
        await pilot.press("escape")
        await pilot.pause()
        assert app.screen.item.id == "task-3"
        await pilot.press("q")
        await pilot.pause()
        assert isinstance(app.screen, BoardScreen)


async def test_missing_link_notifies_and_does_not_open(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        screen = await open_task3(pilot, app)
        await pilot.press("tab", "tab", "right")
        await pilot.press("enter")
        await pilot.pause()
        assert app.screen is screen
        assert any("task-99" in n.message for n in app._notifications)
        chip = screen.query_one(".chip.missing")
        assert chip.target == "task-99"


async def test_click_on_chip_opens(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        screen = await open_task3(pilot, app)
        chip = next(c for c in screen.query(".chip") if c.target == "task-2")
        await pilot.click(chip)
        await pilot.pause()
        assert app.screen.item.id == "task-2"


async def test_checkboxes_rendered_as_glyphs(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        await pilot.click("#card-task-2")
        await pilot.pause()
        source = app.screen.query_one("#f-acceptance").markdown_source
        assert "[x]" not in source and "[ ]" not in source
        assert source.count("✓") == 2 and source.count("☐") == 1


async def test_focusing_link_field_keeps_header_visible(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        screen = await open_task3(pilot, app)
        body = screen.query_one("#detail-body")
        await pilot.press("tab", "tab", "tab", "tab")  # Description
        await pilot.pause()
        assert body.scroll_y > 0
        await pilot.press("shift+tab")  # Related to
        await pilot.pause()
        assert body.scroll_y == 0


async def test_open_detail_refreshes_on_reload_and_keeps_focus(make_app, project):
    import os
    import time

    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        screen = await open_task3(pilot, app)
        await pilot.press("tab", "tab", "right")  # Dependencies, task-99
        f = project / "backlog" / "task-3-fase-2-gui.md"
        f.write_text(
            f.read_text(encoding="utf-8").replace(
                "title: 'Fase 2: GUI'", "title: 'Fase 2: GUI nova'"
            ),
            encoding="utf-8",
        )
        t = time.time() + 10
        os.utime(f, (t, t))
        await app.check_reload()
        await pilot.pause()
        assert app.screen is screen
        assert screen.item.title == "Fase 2: GUI nova"
        assert "Fase 2: GUI nova" in text_of(screen.query_one("#v-title"))
        assert focused_ids(screen) == ["f-dependencies"]
        assert [c.target for c in screen.query(".chip.chosen")] == ["task-99"]


async def test_open_detail_survives_task_removal(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        screen = await open_task3(pilot, app)
        (project / "backlog" / "task-3-fase-2-gui.md").unlink()
        await app.check_reload()
        await pilot.pause()
        assert app.screen is screen
        assert screen.item.title == "Fase 2: GUI"
        assert any("removida" in n.message for n in app._notifications)


def test_chosen_chip_label_has_no_inline_colors(fixture_backlog):
    from task_viewer.parser import parse_task
    from task_viewer.ui.detail import LinkChip

    t = parse_task(fixture_backlog / "task-1-fase-1-nucleo.md")
    for linked in (t, None):
        label = LinkChip._label("task-1", linked, chosen=True)
        assert all(s.style.color is None for s in label.spans if hasattr(s.style, "color")), (
            label.spans
        )
