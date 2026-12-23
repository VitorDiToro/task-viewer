import os
import time
from pathlib import Path

import pytest

from task_viewer.loader import BacklogNotFound, load_backlog, resolve_backlog_dir, snapshot


def test_pointing_at_backlog_dir(project):
    assert resolve_backlog_dir(project / "backlog") == project / "backlog"


def test_pointing_at_project_dir(project):
    assert resolve_backlog_dir(project) == project / "backlog"


def test_dir_without_tasks(tmp_path):
    (tmp_path / "notas.md").write_text("# nada\n", encoding="utf-8")
    with pytest.raises(BacklogNotFound) as e:
        resolve_backlog_dir(tmp_path)
    assert e.value.path == tmp_path


def test_empty_backlog_dir(tmp_path):
    (tmp_path / "backlog").mkdir()
    (tmp_path / "backlog" / "README.md").write_text("---\nid: x\n---\n", encoding="utf-8")
    with pytest.raises(BacklogNotFound):
        resolve_backlog_dir(tmp_path)


@pytest.mark.parametrize("name", ["nao-existe", "arquivo.txt"])
def test_nonexistent_or_file(tmp_path, name):
    p = tmp_path / name
    if name.endswith(".txt"):
        p.write_text("x", encoding="utf-8")
    with pytest.raises(BacklogNotFound):
        load_backlog(p)


def test_load_backlog_skips_readme_and_collects_warnings(fixture_backlog):
    b = load_backlog(fixture_backlog)
    ids = sorted(t.id for t in b.tasks)
    assert ids == ["task-1", "task-10", "task-2", "task-3", "task-4", "task-5"]
    assert len(b.warnings) == 1
    assert "task-6-quebrada.md" in b.warnings[0]
    assert b.dir == fixture_backlog


def test_only_broken_files_still_found_with_warnings(tmp_path):
    (tmp_path / "task-1-x.md").write_text("---\nid: task-1\ntitle: [x\n---\n", encoding="utf-8")
    b = load_backlog(tmp_path)
    assert b.tasks == () and len(b.warnings) == 1


def test_by_id(project):
    b = load_backlog(project)
    assert b.by_id("task-3").title == "Fase 2: GUI"
    assert b.by_id("TASK-3").title == "Fase 2: GUI"
    assert b.by_id("task-99") is None


def test_tilde_expanded(project, monkeypatch):
    monkeypatch.setenv("HOME", str(project.parent))
    monkeypatch.setenv("USERPROFILE", str(project.parent))  # expanduser no Windows
    assert load_backlog(Path("~/proj")).dir == project / "backlog"


def test_snapshot_changes_on_touch(project):
    d = project / "backlog"
    before = snapshot(d)
    f = d / "task-1-fase-1-nucleo.md"
    t = time.time() + 5
    os.utime(f, (t, t))
    assert snapshot(d) != before
    (d / "task-11-nova.md").write_text("---\nid: task-11\n---\n", encoding="utf-8")
    assert "task-11-nova.md" in snapshot(d)


def test_snapshot_of_missing_dir_is_empty(tmp_path):
    assert snapshot(tmp_path / "x") == {}


def test_duplicate_ids_keep_first_and_warn(project):
    d = project / "backlog"
    (d / "task-1-copia.md").write_text("---\nid: task-1\ntitle: Cópia\n---\n", encoding="utf-8")
    b = load_backlog(project)
    assert [t.title for t in b.tasks if t.id == "task-1"] == ["Fase 1: núcleo e CLI"]
    assert any("task-1-copia.md" in w and "duplicado" in w for w in b.warnings)


def test_project_backlog_wins_over_root_docs_with_id(project):
    (project / "doc.md").write_text("---\nid: intro\ntitle: Docs\n---\n", encoding="utf-8")
    assert resolve_backlog_dir(project) == project / "backlog"
