"""Alerta modal simples (fecha com Enter, Esc, q ou clique em OK)."""

from __future__ import annotations

from typing import ClassVar

from textual import on
from textual.app import ComposeResult
from textual.binding import Binding, BindingType
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Static


class AlertScreen(ModalScreen[None]):
    BINDINGS: ClassVar[list[BindingType]] = [Binding("escape,q,o", "close", "OK", show=False)]

    def __init__(self, message: str, title: str = "⚠  Atenção") -> None:
        super().__init__()
        self.message = message
        self.title_text = title

    def compose(self) -> ComposeResult:
        with Vertical(id="alert-dialog", classes="dialog"):
            yield Static(self.title_text, id="alert-title")
            yield Static(self.message, id="alert-message", markup=False)
            with Horizontal(id="alert-buttons"):
                yield Button("OK", id="alert-ok", variant="warning")

    def on_mount(self) -> None:
        self.query_one("#alert-ok", Button).focus()

    def action_close(self) -> None:
        self.dismiss()

    @on(Button.Pressed, "#alert-ok")
    def _ok(self) -> None:
        self.dismiss()
