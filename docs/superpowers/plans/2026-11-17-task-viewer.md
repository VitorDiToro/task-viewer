# Task Viewer Implementation Plan

Backlog task: task-1

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A Textual TUI that reads `managing-backlog-tasks` backlogs, shows them as a 3-column board and opens stacked task-detail windows with keyboard/mouse navigation.

**Architecture:** Pure-logic modules (`model`, `parser`, `loader`, `sorting`, `board`, `focus`, `recent`) tested with plain pytest; a thin Textual layer (`ui/`) tested with `App.run_test()` + Pilot. Screens map 1:1 to the spec's windows; the Textual screen stack is the window stack.

**Tech Stack:** Python ≥ 3.11, Textual 8.x, PyYAML, pytest, pytest-asyncio, uv.

**Spec:** `docs/superpowers/specs/2026-11-17-task-viewer-design.md`

## Global Constraints

- Never write inside the backlog directory being read.
- UI strings pt-BR; field/column names as in the format: `ID`, `Title`, `Status`, `Child of`, `Dependencies`, `Related to`, `Description`, `Acceptance Criteria`, `Implementation Steps`, `To Do`, `In Progress`, `Done`.
- Dracula palette: bg `#282a36`, current-line `#44475a`, fg `#f8f8f2`, comment `#6272a4`, cyan `#8be9fd`, green `#50fa7b`, orange `#ffb86c`, pink `#ff79c6`, purple `#bd93f9`, red `#ff5555`, yellow `#f1fa8c`.
- Alert text: `Nenhuma estrutura de backlog e tasks foi encontrada em <caminho>`.
- Quit popup: `Deseja realmente sair?`, buttons `Sim`/`Não` with S and N underlined; keys `s`,`y` → yes; `n`,`escape` → no.
- Package `task_viewer` in `src/`, console script `task-viewer`.

## Review Focus

1. Malformed YAML / file without frontmatter in the backlog → skipped, counted as a warning, app still opens (test in Task 2).
2. Link to a task id that doesn't exist → chip marked "?", Enter shows a toast and opens nothing (test in Task 6).
3. Choosing an invalid directory while a project is open → alert, current board unchanged (test in Task 7).
4. Empty column / filter with no matches → arrows don't crash, Enter does nothing (test in Task 5).
5. Task whose status is unknown (`Blocked`) or with Windows line endings / BOM → To Do column, parsed fine (test in Task 2).

---

### Task 1: Scaffold + model + parser

**Files:** Create `pyproject.toml`, `src/task_viewer/__init__.py`, `src/task_viewer/model.py`, `src/task_viewer/parser.py`, `tests/conftest.py`, `tests/fixtures/backlog/*.md`, `tests/test_parser.py`, `.gitignore`.

**Interfaces — Produces:**
- `Status` (Enum: `TODO="To Do"`, `IN_PROGRESS="In Progress"`, `DONE="Done"`, `REFUSED="Refused"`, `UNKNOWN`), `Status.parse(str) -> Status` (case/space-insensitive).
- `Priority` (Enum `HIGH`, `MEDIUM`, `LOW`, `UNKNOWN`) with `.rank` (0,1,2,3), `Priority.parse`.
- `Column` (Enum `TODO`, `IN_PROGRESS`, `DONE`, titles "To Do", "In Progress", "Done"); `Task.column` maps DONE/REFUSED→DONE, UNKNOWN→TODO.
- `@dataclass(frozen=True) Task`: `id, title, status, raw_status, priority, assignee: tuple[str,...], created_date, labels, dependencies, child_of: str, related_to, sp_spec, sp_plans, sections: tuple[Section,...], path: Path`; properties `number: int` (from `task-N`, else large), `criteria_progress -> tuple[int,int]`, `section(name) -> Section | None`.
- `@dataclass(frozen=True) Section`: `title: str, body: str`.
- `parse_task(path: Path) -> Task`, `parse_task_text(text: str, path: Path) -> Task`; raises `ParseError(path, message)`.

- [ ] Step 1: tests — `test_parses_full_task` (fixture copied from the real format: id, title with colon, lists, sections in order), `test_defaults_for_missing_fields`, `test_status_case_insensitive`, `test_unknown_status_goes_to_todo_column`, `test_refused_goes_to_done_column`, `test_single_string_dependency_becomes_tuple`, `test_criteria_progress` (2 of 3 ticked → (2,3)), `test_crlf_and_bom`, `test_no_frontmatter_raises`, `test_bad_yaml_raises`, `test_missing_id_raises`.
- [ ] Step 2: run, expect import failure.
- [ ] Step 3: implement. Frontmatter = text between first `---\n` line and next `---` line; `yaml.safe_load`; sections split on `^## (.+)$`.
- [ ] Step 4: `uv run pytest -q` passes. Commit.

### Task 2: Loader

**Files:** `src/task_viewer/loader.py`, `tests/test_loader.py`.

**Interfaces — Produces:** `class BacklogNotFound(Exception)` with `.path`; `resolve_backlog_dir(path: Path) -> Path`; `@dataclass Backlog(dir: Path, tasks: tuple[Task,...], warnings: tuple[str,...])` with `by_id(id) -> Task | None`; `load_backlog(path: Path) -> Backlog`; `snapshot(dir: Path) -> dict[str, float]` (name → mtime of `*.md`).

- [ ] Tests: pointing at backlog dir; pointing at project dir; pointing at dir without tasks → `BacklogNotFound`; empty `backlog/` → `BacklogNotFound`; nonexistent path / a file path → `BacklogNotFound`; `README.md` ignored; malformed file → in `warnings`, others loaded; `~` expanded; snapshot changes when a file is touched.
- [ ] Implement: a dir "has tasks" if any `*.md` (not README) parses or at least has a `---` frontmatter with `id:`; candidate order: path, path/"backlog".
- [ ] Pass, commit.

### Task 3: Sorting + board model

**Files:** `src/task_viewer/sorting.py`, `src/task_viewer/board.py`, `tests/test_sorting.py`, `tests/test_board.py`.

**Interfaces — Produces:**
- `SortKey` Enum `PRIORITY`, `NAME`, `ID` (labels "prioridade", "nome", "id"); `SortKey.next()` cycles PRIORITY→NAME→ID→PRIORITY; `sort_tasks(tasks, key, reverse=False) -> list[Task]`.
- `BoardModel(tasks, key=SortKey.PRIORITY, reverse=False, filter_text="")`: `.columns: dict[Column, list[Task]]`, `.col: Column`, `.row: int`, `.selected -> Task | None`, `move(dx, dy)`, `home()`, `end()`, `select_id(id) -> bool`, `set_tasks(tasks)`, `set_sort(key, reverse)`, `set_filter(text)` — all preserve the selected id when it still exists.
- [ ] Tests: priority order high,medium,low,unknown with id tiebreak (task-2 < task-10); name order ignores accents/case ("Ávore" between "abc" and "bcd"); reverse; move clamps rows; moving to an empty column keeps row None/selected None and moving back works; selection preserved on resort and reload; filter matches id/title/labels case-insensitive.
- [ ] Implement, pass, commit.

### Task 4: Focus ring + recent dirs

**Files:** `src/task_viewer/focus.py`, `src/task_viewer/recent.py`, tests.

**Interfaces — Produces:**
- `FieldId` Enum: `ID, CHILD_OF, DEPENDENCIES, RELATED_TO, DESCRIPTION, ACCEPTANCE, STEPS`; `LINK_FIELDS`.
- `FocusRing(fields: list[FieldId], links: dict[FieldId, list[str]])`: `.current: FieldId` (starts ID), `.highlighted: bool` (False until first next/prev), `next()`, `prev()`, `left()`, `right()` (only on link fields, clamped), `.link_index`, `.selected_link -> str | None`. `FocusRing.for_task(task)` builds fields in order ID, CHILD_OF?, DEPENDENCIES?, RELATED_TO?, DESCRIPTION, ACCEPTANCE, STEPS (link fields only when non-empty). Entering a link field resets link_index to 0.
- `RecentDirs(path: Path | None = None)`: `.items -> list[Path]`, `add(p)` (dedupe, newest first, max 10, persists), I/O errors ignored; default file `$XDG_CONFIG_HOME/task-viewer/recent.json`.
- [ ] Tests: initial ID not highlighted; full cycle with all links and wrap STEPS→ID highlighted; prev from ID → STEPS; fields skip absent links; left/right clamp; left/right no-op on non-link; recent dedupe/max/persist/corrupt file.
- [ ] Implement, pass, commit.

### Task 5: App shell, theme, board screen, quit confirm

**Files:** `src/task_viewer/ui/app.py`, `ui/board.py`, `ui/widgets.py`, `ui/confirm.py`, `ui/app.tcss`, `src/task_viewer/cli.py`, `tests/ui/test_board_ui.py`, `tests/ui/test_quit.py`.

**Interfaces — Produces:** `TaskViewerApp(start: Path | None, recent: RecentDirs | None = None)` with `.backlog: Backlog | None`, `open_path(path) -> bool`; `BoardScreen` with `.model: BoardModel`; `TaskCard(task)` widget (id `card-<task.id>`); `ConfirmQuitScreen(ModalScreen[bool])`; `cli.main(argv=None) -> int`.

- [ ] Tests (Pilot): three columns with right counts and titles; Refused card has class `refused`, Done class `done`; arrows move selection (class `selected`); `s`/`p`/`n`/`r` reorder; `q` and `escape` open confirm; `s`,`y` exit; `n`,`escape` close popup; clicking `#yes`/`#no`; `Sim`/`Não` labels underline first letter; empty filter result + Enter does nothing.
- [ ] Implement (theme `dracula`; Textual Button label via `Text` with underline on first char), pass, commit.

### Task 6: Task detail screen

**Files:** `ui/detail.py`, `tests/ui/test_detail.py`.

**Interfaces — Produces:** `TaskDetailScreen(task: Task, backlog: Backlog)` with `.ring: FocusRing`; field widgets ids `f-id`, `f-child-of`, `f-dependencies`, `f-related-to`, `f-description`, `f-acceptance`, `f-steps`; focused field has class `focused`; chips `LinkChip(task_id, target)` with class `chosen`.
- [ ] Tests: Enter and click on card push detail; header order Id/Title/Status/Child of/Dependencies/Related to (absent ones not rendered); initial no `focused` class; tab cycle classes incl. wrap to ID with `focused`; shift+tab reverse; up/down change `scroll_y` of the body; right/left change chosen chip; Enter on chip pushes a second detail; q closes top only (stack length); escape too; missing link → toast, no push; click on chip pushes.
- [ ] Implement, pass, commit.

### Task 7: Open directory, alert, reload, filter, help

**Files:** `ui/opendir.py`, `ui/alert.py`, `ui/help.py`, tests.

- [ ] Tests: `o` opens `OpenDirScreen`; typing a valid project path + Enter switches backlog (header path changes); invalid path → `AlertScreen` with the exact text, board unchanged, Enter closes alert; recent list shows dirs and selecting one opens it; external file change → board reloads within poll (call `app.check_reload()` directly in test); `/` filter input filters cards; `?` opens help, `q` closes.
- [ ] Implement, pass, commit.

### Task 8: Polish, real-data check, README, install

- [ ] Run against `~/Projects/KubaEq` and this repo; screenshots (SVG→PNG) inspected; fix visual issues.
- [ ] README (pt-BR) with keys; `uv tool install -e .`; backlog task-1 Done with ticked criteria.
- [ ] Final review by a fresh reviewer; fix findings; commit.
