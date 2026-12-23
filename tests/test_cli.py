from pathlib import Path

import pytest

from task_viewer import __version__, cli


def test_version(capsys):
    with pytest.raises(SystemExit) as e:
        cli.main(["--version"])
    assert e.value.code == 0
    assert __version__ in capsys.readouterr().out


def test_runs_app_with_given_path(monkeypatch, tmp_path):
    seen = {}

    class FakeApp:
        def __init__(self, start, explicit):
            seen["start"], seen["explicit"] = start, explicit

        def run(self):
            seen["ran"] = True

    monkeypatch.setattr(cli, "TaskViewerApp", FakeApp)
    assert cli.main([str(tmp_path)]) == 0
    assert seen == {"start": tmp_path, "explicit": True, "ran": True}


def test_defaults_to_cwd(monkeypatch, tmp_path):
    seen = {}

    class FakeApp:
        def __init__(self, start, explicit):
            seen["start"], seen["explicit"] = start, explicit

        def run(self):
            pass

    monkeypatch.setattr(cli, "TaskViewerApp", FakeApp)
    monkeypatch.chdir(tmp_path)
    cli.main([])
    assert seen == {"start": Path.cwd(), "explicit": False}


def test_help_is_in_english_by_default(capsys):
    with pytest.raises(SystemExit):
        cli.main(["--help"])
    out = capsys.readouterr().out
    assert "TUI viewer for backlogs" in out and "[path]" in out
