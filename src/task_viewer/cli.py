"""Ponto de entrada: `task-viewer [CAMINHO]`."""

from __future__ import annotations

import argparse
from pathlib import Path

from . import __version__, i18n
from .i18n import _
from .ui.app import TaskViewerApp


def main(argv: list[str] | None = None) -> int:
    i18n.activate()
    parser = argparse.ArgumentParser(
        prog="task-viewer",
        description=_("TUI viewer for backlogs in the managing-backlog-tasks format."),
    )
    parser.add_argument(
        "path",
        nargs="?",
        metavar=_("path"),
        help=_(
            "backlog/ folder or the project folder that contains it (default: current directory)"
        ),
    )
    parser.add_argument("--version", action="version", version=f"task-viewer {__version__}")
    args = parser.parse_args(argv)
    explicit = args.path is not None
    start = Path(args.path).expanduser() if explicit else Path.cwd()
    TaskViewerApp(start, explicit=explicit).run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
