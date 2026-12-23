"""Pop-up de confirmação de saída."""

from __future__ import annotations

from typing import ClassVar

from rich.text import Text
from textual import on
from textual.app import ComposeResult
from textual.binding import Binding, BindingType
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Static

from ..i18n import _


def hotkey_label(label: str) -> Text:
    """Rótulo com a primeira letra sublinhada (indica o atalho de teclado)."""
    return Text.assemble((label[0], "underline"), label[1:])


class ConfirmQuitScreen(ModalScreen[bool]):
    BINDINGS: ClassVar[list[BindingType]] = [
        Binding("s,y", "answer(True)", "Yes", show=False),
        Binding("n,escape", "answer(False)", "No", show=False),
        Binding("left,h", "app.focus_previous", show=False),
        Binding("right,l", "app.focus_next", show=False),
    ]

    def compose(self) -> ComposeResult:
        with Vertical(id="quit-dialog", classes="dialog"):
            yield Static(_("Do you really want to quit?"), id="quit-question")
            with Horizontal(id="quit-buttons"):
                yield Button(hotkey_label(_("Yes")), id="yes", variant="error")
                yield Button(hotkey_label(_("No")), id="no", variant="primary")
            yield Static(_("s / y = yes     n / Esc = no"), id="quit-hint")

    def on_mount(self) -> None:
        self.query_one("#no", Button).focus()

    def action_answer(self, yes: bool) -> None:
        self.dismiss(yes)

    @on(Button.Pressed)
    def _pressed(self, event: Button.Pressed) -> None:
        self.dismiss(event.button.id == "yes")
