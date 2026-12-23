import json

from task_viewer.recent import MAX_RECENT, RecentDirs, default_recent_file


def test_add_dedupes_newest_first_and_persists(tmp_path):
    f = tmp_path / "cfg" / "recent.json"
    r = RecentDirs(f)
    r.add(tmp_path / "a")
    r.add(tmp_path / "b")
    r.add(tmp_path / "a")
    assert r.items == [tmp_path / "a", tmp_path / "b"]
    assert RecentDirs(f).items == [tmp_path / "a", tmp_path / "b"]


def test_max_entries(tmp_path):
    r = RecentDirs(tmp_path / "r.json")
    for i in range(MAX_RECENT + 5):
        r.add(tmp_path / str(i))
    assert len(r.items) == MAX_RECENT == 10
    assert r.items[0] == tmp_path / str(MAX_RECENT + 4)


def test_corrupt_file_is_ignored(tmp_path):
    f = tmp_path / "r.json"
    f.write_text("{não é json", encoding="utf-8")
    assert RecentDirs(f).items == []
    f.write_text(json.dumps({"x": 1}), encoding="utf-8")
    assert RecentDirs(f).items == []


def test_unwritable_location_is_ignored(tmp_path):
    blocker = tmp_path / "arquivo"
    blocker.write_text("x", encoding="utf-8")
    r = RecentDirs(blocker / "sub" / "r.json")
    r.add(tmp_path)
    assert r.items == [tmp_path]


def test_none_path_is_memory_only(tmp_path):
    r = RecentDirs(None)
    r.add(tmp_path)
    assert r.items == [tmp_path]


def test_default_file_uses_xdg(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    assert default_recent_file() == tmp_path / "task-viewer" / "recent.json"
