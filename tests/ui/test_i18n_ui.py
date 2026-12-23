"""A interface em cada idioma: textos traduzidos, termos do formato e teclas iguais."""

import pytest

from task_viewer import cli, i18n
from task_viewer.ui.board import BoardScreen
from task_viewer.ui.confirm import ConfirmQuitScreen

from .conftest import SIZE, text_of, wait_for

EXPECTED = {
    "en": {
        "footer": ["Open", "Directory", "Sort", "Reverse", "Filter", "Reload", "Help", "Quit"],
        "topbar": ["6 tasks", "order: priority"],
        "quit": ("Do you really want to quit?", "Yes", "No"),
        "help": " Shortcuts ",
        "cli": "TUI viewer for backlogs",
    },
    "pt_BR": {
        "footer": [
            "Abrir",
            "Diretório",
            "Ordenar",
            "Inverter",
            "Filtrar",
            "Recarregar",
            "Ajuda",
            "Sair",
        ],
        "topbar": ["6 tasks", "ordem: prioridade"],
        "quit": ("Deseja realmente sair?", "Sim", "Não"),
        "help": " Atalhos ",
        "cli": "Visualizador TUI de backlogs",
    },
    "es": {
        "footer": [
            "Abrir",
            "Directorio",
            "Ordenar",
            "Invertir",
            "Filtrar",
            "Recargar",
            "Ayuda",
            "Salir",
        ],
        "topbar": ["6 tareas", "orden: prioridad"],
        "quit": ("¿Seguro que quieres salir?", "Sí", "No"),
        "help": " Atajos ",
        "cli": "Visor TUI de backlogs",
    },
}


@pytest.fixture(params=EXPECTED)
def language(request):
    i18n.activate(request.param)
    return request.param


async def test_screens_follow_the_language(make_app, project, language):
    expected = EXPECTED[language]
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        await wait_for(pilot, lambda: app.screen.query("FooterKey"))
        footer = [key.description for key in app.screen.query("FooterKey")]
        assert footer == expected["footer"]
        top = text_of(app.screen.query_one("#topbar"))
        assert all(text in top for text in expected["topbar"])

        await pilot.press("question_mark")
        assert app.screen.query_one("#help-dialog").border_title == expected["help"]
        await pilot.press("escape", "q")
        question, yes, no = expected["quit"]
        assert text_of(app.screen.query_one("#quit-question")) == question
        assert app.screen.query_one("#yes").label.plain == yes
        assert app.screen.query_one("#no").label.plain == no


async def test_format_terms_are_the_same_in_every_language(make_app, project, language):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        titles = [text_of(w) for w in app.screen.query(".column-title")]
        assert titles == ["To Do (3)", "In Progress (1)", "Done (2)"]
        await pilot.press("enter")
        await pilot.pause()
        labels = [text_of(w) for w in app.screen.query(".header-label")]
        assert labels == ["ID", "Title", "Status", "Child of", "Dependencies", "Related to"]
        sections = [text_of(w) for w in app.screen.query(".section-title")]
        assert sections[:3] == ["Description", "Acceptance Criteria", "Implementation Steps"]


@pytest.mark.parametrize(("key", "quits"), [("s", True), ("y", True), ("n", False)])
async def test_quit_keys_are_the_same_in_every_language(make_app, project, language, key, quits):
    app = make_app(project)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        await pilot.press("q")
        assert isinstance(app.screen, ConfirmQuitScreen)
        await pilot.press(key)
        await pilot.pause()
        if not quits:
            assert isinstance(app.screen, BoardScreen)
    assert app.return_value == ("quit" if quits else None)


async def test_counts_use_the_singular(make_app, tmp_path, language):
    d = tmp_path / "backlog"
    d.mkdir()
    (d / "task-1-x.md").write_text("---\nid: task-1\n---\n", encoding="utf-8")
    app = make_app(d)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()
        singular = "1 tarea " if language == "es" else "1 task "
        assert singular in text_of(app.screen.query_one("#topbar"))


def test_command_help_follows_the_system_language(monkeypatch, capsys, language):
    monkeypatch.setenv("LANGUAGE", language)
    with pytest.raises(SystemExit):
        cli.main(["--help"])
    assert EXPECTED[language]["cli"] in " ".join(capsys.readouterr().out.split())
