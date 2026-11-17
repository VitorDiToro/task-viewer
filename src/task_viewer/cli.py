"""Ponto de entrada: `task-viewer [CAMINHO]`."""

from __future__ import annotations

import argparse
from pathlib import Path

from . import __version__
from .ui.app import TaskViewerApp


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="task-viewer",
        description="Visualizador TUI de backlogs no formato managing-backlog-tasks.",
    )
    parser.add_argument(
        "caminho",
        nargs="?",
        help="pasta backlog/ ou a pasta do projeto que a contém (padrão: diretório atual)",
    )
    parser.add_argument("--version", action="version", version=f"task-viewer {__version__}")
    args = parser.parse_args(argv)
    explicit = args.caminho is not None
    start = Path(args.caminho).expanduser() if explicit else Path.cwd()
    TaskViewerApp(start, explicit=explicit).run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
