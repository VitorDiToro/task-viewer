"""Paleta Dracula (https://draculatheme.com/contribute#color-palette)."""

BACKGROUND = "#282a36"
CURRENT_LINE = "#44475a"
FOREGROUND = "#f8f8f2"
COMMENT = "#6272a4"
CYAN = "#8be9fd"
GREEN = "#50fa7b"
ORANGE = "#ffb86c"
PINK = "#ff79c6"
PURPLE = "#bd93f9"
RED = "#ff5555"
YELLOW = "#f1fa8c"

from ..model import Column, Priority, Status  # noqa: E402

COLUMN_COLOR = {Column.TODO: CYAN, Column.IN_PROGRESS: ORANGE, Column.DONE: GREEN}

PRIORITY_GLYPH = {
    Priority.HIGH: ("▲ high", RED),
    Priority.MEDIUM: ("● medium", YELLOW),
    Priority.LOW: ("▼ low", CYAN),
    Priority.UNKNOWN: ("◆ ?", COMMENT),
}

STATUS_GLYPH = {
    Status.TODO: ("○", CYAN),
    Status.IN_PROGRESS: ("◐", ORANGE),
    Status.DONE: ("✓", GREEN),
    Status.REFUSED: ("✗", RED),
    Status.UNKNOWN: ("⚠", YELLOW),
}
