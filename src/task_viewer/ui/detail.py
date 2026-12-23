"""Janela interna com os detalhes de uma task (empilhável)."""

from __future__ import annotations

import re
from typing import ClassVar

from rich.text import Text
from textual.app import ComposeResult
from textual.binding import Binding, BindingType
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.message import Message
from textual.screen import ModalScreen
from textual.widgets import Markdown, Static

from ..focus import LINK_FIELDS, FieldId, FocusRing
from ..i18n import _
from ..loader import Backlog
from ..model import Status, Task
from . import palette as P

_CHECKBOX = re.compile(r"^(\s*[-*+]\s+)\[([ xX])\]", re.MULTILINE)

LINK_LABELS = {
    FieldId.CHILD_OF: "Child of",
    FieldId.DEPENDENCIES: "Dependencies",
    FieldId.RELATED_TO: "Related to",
}
SECTION_FIELDS = {
    FieldId.DESCRIPTION: "Description",
    FieldId.ACCEPTANCE: "Acceptance Criteria",
    FieldId.STEPS: "Implementation Steps",
}


def render_checkboxes(markdown: str) -> str:
    return _CHECKBOX.sub(lambda m: m.group(1) + ("✓" if m.group(2) in "xX" else "☐"), markdown)


def status_text(task: Task) -> Text:
    glyph, color = P.STATUS_GLYPH[task.status]
    label = task.raw_status if task.status is Status.UNKNOWN else task.status.value
    return Text.assemble((f"{glyph} {label}", f"bold {color}"))


class LinkChip(Static):
    """Uma task vinculada, clicável."""

    class Clicked(Message):
        def __init__(self, chip: LinkChip) -> None:
            super().__init__()
            self.chip = chip

    def __init__(self, target: str, field: FieldId, index: int, linked: Task | None) -> None:
        classes = "chip" if linked else "chip missing"
        super().__init__(self._label(target, linked), classes=classes)
        self.target = target
        self.field = field
        self.index = index
        self.linked = linked

    def set_chosen(self, chosen: bool) -> None:
        if chosen != self.has_class("chosen"):
            self.set_class(chosen, "chosen")
            self.update(self._label(self.target, self.linked, chosen))

    @staticmethod
    def _label(target: str, linked: Task | None, chosen: bool = False) -> Text:
        if chosen:
            if linked is None:
                return Text.assemble(("? ", "bold"), (target, "bold"), ("  " + _("not found"), ""))
            glyph = P.STATUS_GLYPH[linked.status][0]
            title = linked.title if len(linked.title) <= 60 else linked.title[:59] + "…"
            return Text.assemble((f"{glyph} ", ""), (target, "bold"), ("  " + title, ""))
        if linked is None:
            return Text.assemble(
                ("? ", f"bold {P.RED}"),
                (target, f"bold {P.RED}"),
                ("  " + _("not found"), P.COMMENT),
            )
        glyph, color = P.STATUS_GLYPH[linked.status]
        title = linked.title if len(linked.title) <= 60 else linked.title[:59] + "…"
        return Text.assemble(
            (f"{glyph} ", color), (target, f"bold {P.PINK}"), ("  " + title, P.FOREGROUND)
        )

    def on_click(self, event) -> None:
        event.stop()
        self.post_message(self.Clicked(self))


class FieldClicked(Message):
    def __init__(self, field: FieldId) -> None:
        super().__init__()
        self.field = field


class HeaderRow(Horizontal):
    def __init__(self, label: str, *, field: FieldId | None = None, **kw) -> None:
        classes = "header-row field" if field else "header-row"
        super().__init__(classes=classes, **kw)
        self.label = label
        self.field_id = field

    def on_click(self) -> None:
        if self.field_id:
            self.post_message(FieldClicked(self.field_id))


class SectionBlock(Vertical):
    def __init__(self, title: str, body: str, *, field: FieldId | None = None, **kw) -> None:
        classes = "section field" if field else "section extra"
        if title.casefold() == "reason for refusal":
            classes += " refusal"
        super().__init__(classes=classes, **kw)
        self.title = title
        self.markdown_source = render_checkboxes(body) if body.strip() else ""
        self.field_id = field

    def compose(self) -> ComposeResult:
        yield Static(self.title, classes="section-title")
        if self.markdown_source:
            yield Markdown(self.markdown_source, classes="section-body", open_links=False)
        else:
            yield Static(_("(empty)"), classes="section-body empty")

    def on_click(self) -> None:
        if self.field_id:
            self.post_message(FieldClicked(self.field_id))


class TaskDetailScreen(ModalScreen):
    AUTO_FOCUS = ""
    BINDINGS: ClassVar[list[BindingType]] = [
        Binding("tab", "focus_field(1)", "Next field", priority=True),
        Binding("shift+tab", "focus_field(-1)", "Previous field", priority=True),
        Binding("up,k", "scroll(-1)", show=False, priority=True),
        Binding("down,j", "scroll(1)", show=False, priority=True),
        Binding("pageup,b", "page(-1)", show=False, priority=True),
        Binding("pagedown,space", "page(1)", show=False, priority=True),
        Binding("home,g", "scroll_edge(0)", show=False, priority=True),
        Binding("end,G", "scroll_edge(1)", show=False, priority=True),
        Binding("left,h", "link(-1)", show=False, priority=True),
        Binding("right,l", "link(1)", show=False, priority=True),
        Binding("enter", "open_link", "Open link", priority=True),
        Binding("q,escape", "close", "Close", priority=True),
    ]

    def __init__(self, task: Task, backlog: Backlog | None) -> None:
        super().__init__(classes="detail-screen")
        self.item = task
        self.backlog = backlog
        self.ring = FocusRing.for_task(task)

    # ---- composição ----------------------------------------------------------
    def _lookup(self, task_id: str) -> Task | None:
        return self.backlog.by_id(task_id) if self.backlog else None

    def compose(self) -> ComposeResult:
        t = self.item
        with Vertical(id="detail-dialog", classes="dialog"):
            with VerticalScroll(id="detail-body", can_focus=False):
                with HeaderRow("ID", field=FieldId.ID, id="f-id"):
                    yield Static("ID", classes="header-label")
                    yield Static(
                        Text(t.id, style=f"bold {P.PINK}"), id="v-id", classes="header-value"
                    )
                with HeaderRow("Title"):
                    yield Static("Title", classes="header-label")
                    yield Static(
                        Text(t.title or _("(untitled)"), style=f"bold {P.FOREGROUND}"),
                        id="v-title",
                        classes="header-value",
                    )
                with HeaderRow("Status"):
                    yield Static("Status", classes="header-label")
                    yield Static(status_text(t), id="v-status", classes="header-value")
                for field in LINK_FIELDS:
                    links = self.ring.links_for(field)
                    if not links:
                        continue
                    with HeaderRow(LINK_LABELS[field], field=field, id=f"f-{field.value}"):
                        yield Static(LINK_LABELS[field], classes="header-label")
                        with Vertical(classes="chips"):
                            for i, target in enumerate(links):
                                yield LinkChip(target, field, i, self._lookup(target))
                yield Static(self._meta(), id="meta")
                for field, name in SECTION_FIELDS.items():
                    sec = t.section(name)
                    yield SectionBlock(
                        name, sec.body if sec else "", field=field, id=f"f-{field.value}"
                    )
                known = {n.casefold() for n in SECTION_FIELDS.values()}
                for sec in t.sections:
                    if sec.title.casefold() not in known:
                        yield SectionBlock(sec.title, sec.body)
            hint = _(
                "↑↓ scroll · PgUp/PgDn page · Tab/Shift+Tab fields · ←→ links · Enter open · q/Esc close"
            )
            yield Static(Text(hint, style=P.COMMENT), id="detail-hint")

    def _meta(self) -> Text:
        t = self.item
        out = Text()

        def item(label: str, value: str | Text, style: str = P.FOREGROUND) -> None:
            if out:
                out.append("   ")
            out.append(f"{label} ", style=P.COMMENT)
            out.append(value if isinstance(value, Text) else Text(value, style=style))

        glyph, color = P.PRIORITY_GLYPH[t.priority]
        if t.priority.name == "UNKNOWN":
            glyph = f"◆ {t.raw_priority}"
        item("priority", glyph, color)
        if t.assignee:
            item("assignee", ", ".join(t.assignee), P.ORANGE)
        if t.labels:
            item("labels", "  ".join(f"#{lb}" for lb in t.labels), P.CYAN)
        if t.created_date:
            item("created", t.created_date)
        done, total = t.criteria_progress
        if total:
            item("criteria", f"{done}/{total}", P.GREEN if done == total else P.PURPLE)
        extra = []
        if t.sp_spec:
            extra.append(("SP-spec ", t.sp_spec))
        for plan in t.sp_plans:
            extra.append(("SP-plan ", plan))
        for label, value in extra:
            out.append("\n")
            out.append(label, style=P.COMMENT)
            out.append(value, style=P.YELLOW)
        out.append("\n")
        out.append(str(t.path.name), style=f"italic {P.COMMENT}")
        return out

    def on_mount(self) -> None:
        dialog = self.query_one("#detail-dialog")
        dialog.border_title = f" {self.item.id} "
        dialog.border_subtitle = f" {self.item.column.title} "
        self._sync()

    # ---- foco ----------------------------------------------------------------
    def _field_widget(self, field: FieldId):
        return self.query_one(f"#f-{field.value}")

    def _sync(self, scroll: bool = False) -> None:
        for widget in self.query(".field"):
            widget.remove_class("focused")
        for chip in self.query(LinkChip):
            chip.set_chosen(False)
        if not self.ring.highlighted:
            return
        current = self._field_widget(self.ring.current)
        current.add_class("focused")
        if self.ring.current in LINK_FIELDS:
            for chip in current.query(LinkChip):
                chip.set_chosen(chip.index == self.ring.link_index)
        if scroll:
            body = self.query_one("#detail-body", VerticalScroll)
            if self.ring.current is FieldId.ID or self.ring.current in LINK_FIELDS:
                body.scroll_home(animate=False)
            else:
                body.scroll_to_widget(current, animate=False, top=True)

    def action_focus_field(self, step: int) -> None:
        self.ring.next() if step > 0 else self.ring.prev()
        self._sync(scroll=True)

    def action_link(self, step: int) -> None:
        self.ring.right() if step > 0 else self.ring.left()
        self._sync()

    def on_field_clicked(self, event: FieldClicked) -> None:
        self.ring.focus(event.field)
        self._sync()

    def on_link_chip_clicked(self, event: LinkChip.Clicked) -> None:
        self.ring.focus(event.chip.field, event.chip.index)
        self._sync()
        self._open(event.chip.target)

    # ---- rolagem (estilo less) -------------------------------------------------
    @property
    def body(self) -> VerticalScroll:
        return self.query_one("#detail-body", VerticalScroll)

    def action_scroll(self, lines: int) -> None:
        self.body.scroll_relative(y=lines, animate=False)

    def action_page(self, direction: int) -> None:
        body = self.body
        body.scroll_relative(
            y=direction * max(1, body.scrollable_content_region.height - 1), animate=False
        )

    def action_scroll_edge(self, end: int) -> None:
        self.body.scroll_end(animate=False) if end else self.body.scroll_home(animate=False)

    # ---- vínculos ----------------------------------------------------------------
    def action_open_link(self) -> None:
        target = self.ring.selected_link
        if target is not None:
            self._open(target)

    def _open(self, target: str) -> None:
        linked = self._lookup(target)
        if linked is None:
            self.notify(
                _("{id} was not found in this backlog.").format(id=target),
                title=_("Link"),
                severity="warning",
            )
            return
        self.app.open_task(linked)

    def action_close(self) -> None:
        self.dismiss()

    # ---- recarga -------------------------------------------------------------------
    async def update_from(self, backlog: Backlog) -> None:
        """Redesenha com a versão nova da task, mantendo foco e rolagem."""
        fresh = backlog.by_id(self.item.id)
        if fresh is None:
            self.backlog = backlog
            self.notify(
                _("{id} was removed from the backlog; showing the last version read.").format(
                    id=self.item.id
                ),
                severity="warning",
            )
            return
        old_ring, old_scroll = self.ring, self.body.scroll_y
        self.item, self.backlog = fresh, backlog
        self.ring = FocusRing.for_task(fresh)
        if old_ring.highlighted and old_ring.current in self.ring.fields:
            self.ring.focus(old_ring.current, old_ring.link_index)
        await self.recompose()
        self.on_mount()
        self.body.scroll_to(y=old_scroll, animate=False, immediate=True)
