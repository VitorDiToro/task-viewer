"""Diretórios abertos recentemente (persistidos em JSON; falhas são ignoradas)."""

from __future__ import annotations

import json
import os
from pathlib import Path

MAX_RECENT = 10


def default_recent_file() -> Path:
    base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "task-viewer" / "recent.json"


class RecentDirs:
    def __init__(self, path: Path | None) -> None:
        self.path = path
        self._items: list[Path] = self._load()

    def _load(self) -> list[Path]:
        if self.path is None:
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return []
        if not isinstance(data, list):
            return []
        return [Path(x) for x in data if isinstance(x, str)][:MAX_RECENT]

    @property
    def items(self) -> list[Path]:
        return list(self._items)

    def add(self, directory: Path) -> None:
        directory = Path(directory)
        self._items = [directory] + [p for p in self._items if p != directory]
        self._items = self._items[:MAX_RECENT]
        if self.path is None:
            return
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(
                json.dumps([str(p) for p in self._items], indent=2), encoding="utf-8"
            )
        except OSError:
            pass
