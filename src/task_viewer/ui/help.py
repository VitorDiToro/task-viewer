"""Tela de ajuda com os atalhos."""

from __future__ import annotations

from typing import ClassVar

from rich.table import Table
from rich.text import Text
from textual.app import ComposeResult
from textual.binding import Binding, BindingType
from textual.containers import Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import Static

from . import palette as P

SECTIONS = [
    (
        "Quadro",
        [
            ("← → ↑ ↓  /  h l k j", "navegar entre colunas e tasks"),
            ("Home / End  ·  PgUp / PgDn", "primeira / última task, pular 5"),
            ("Enter  ou  clique", "abrir a task"),
            ("s", "alternar a ordem: prioridade → nome → id"),
            ("p  /  n", "ordenar por prioridade / por nome"),
            ("r", "inverter a ordem"),
            ("/", "filtrar (Enter mantém, Esc limpa)"),
            ("o  ou  Ctrl+O", "abrir outro diretório/projeto"),
            ("F5  ou  Ctrl+R", "recarregar (também recarrega sozinho ao salvar)"),
            ("q  ou  Esc", "sair (pede confirmação)"),
        ],
    ),
    (
        "Detalhes da task",
        [
            ("↑ ↓  /  k j", "rolar o texto uma linha"),
            ("PgUp PgDn  /  b Espaço", "rolar uma página"),
            ("Home End  /  g G", "início / fim"),
            ("Tab  /  Shift+Tab", "próximo / campo anterior (circular)"),
            ("← →", "escolher a task vinculada no campo focado"),
            ("Enter  ou  clique", "abrir a task vinculada por cima"),
            ("q  ou  Esc", "fechar esta janela e voltar à anterior"),
        ],
    ),
    (
        "Confirmação de saída",
        [("s  y", "Sim"), ("n  Esc", "Não")],
    ),
]


def help_table() -> Table:
    table = Table.grid(padding=(0, 3))
    table.add_column(style=f"bold {P.PINK}", no_wrap=True)
    table.add_column(style=P.FOREGROUND)
    for i, (title, rows) in enumerate(SECTIONS):
        if i:
            table.add_row("", "")
        table.add_row(Text(title, style=f"bold {P.GREEN}"), "")
        for keys, what in rows:
            table.add_row(keys, what)
    return table


class HelpScreen(ModalScreen[None]):
    BINDINGS: ClassVar[list[BindingType]] = [
        Binding("escape,q,question_mark", "close", "Fechar", priority=True)
    ]

    def compose(self) -> ComposeResult:
        with Vertical(id="help-dialog", classes="dialog"):
            with VerticalScroll(id="help-body"):
                yield Static(help_table())
            yield Static(Text("q / Esc / ? fecha", style=P.COMMENT), id="help-hint")

    def on_mount(self) -> None:
        self.query_one("#help-dialog").border_title = " Atalhos "

    def action_close(self) -> None:
        self.dismiss()
