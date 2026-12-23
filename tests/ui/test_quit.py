import pytest

from task_viewer.ui.board import BoardScreen
from task_viewer.ui.confirm import ConfirmQuitScreen

from .conftest import SIZE


@pytest.mark.parametrize("open_key", ["q", "escape"])
@pytest.mark.parametrize("answer", ["s", "y"])
async def test_yes_keys_exit(make_app, project, open_key, answer):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        await pilot.press(open_key)
        assert isinstance(app.screen, ConfirmQuitScreen)
        await pilot.press(answer)
        await pilot.pause()
    assert app.return_value == "quit"


@pytest.mark.parametrize("answer", ["n", "escape"])
async def test_no_keys_close_popup(make_app, project, answer):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        await pilot.press("q")
        await pilot.press(answer)
        await pilot.pause()
        assert isinstance(app.screen, BoardScreen)
    assert app.return_value is None


async def test_click_no_then_click_yes(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        await pilot.press("q")
        await pilot.click("#no")
        await pilot.pause()
        assert isinstance(app.screen, BoardScreen)
        await pilot.press("q")
        await pilot.click("#yes")
        await pilot.pause()
    assert app.return_value == "quit"


async def test_buttons_underline_first_letter_and_no_is_default(make_app, project):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        await pilot.press("q")
        screen = app.screen
        yes, no = screen.query_one("#yes"), screen.query_one("#no")
        assert yes.label.plain == "Yes" and no.label.plain == "No"
        for button in (yes, no):
            (span,) = button.label.spans
            assert (span.start, span.end) == (0, 1)
            assert "underline" in str(span.style)
        assert app.focused is no
        assert "Do you really want to quit?" in str(screen.query_one("#quit-question").render())
        await pilot.press("left")
        assert app.focused is yes
        await pilot.press("right")
        assert app.focused is no
        await pilot.press("enter")
        await pilot.pause()
        assert isinstance(app.screen, BoardScreen)
