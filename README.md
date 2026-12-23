# Task Viewer

**English** | [Português (Brasil)](README.pt-BR.md)

[![CI](https://github.com/VitorDiToro/task-viewer/actions/workflows/ci.yml/badge.svg)](https://github.com/VitorDiToro/task-viewer/actions/workflows/ci.yml)

A TUI (terminal) viewer for backlogs in the **managing-backlog-tasks** skill format: one task per `backlog/task-N-<slug>.md` file, with YAML frontmatter and the *Description*, *Acceptance Criteria* and *Implementation Steps* sections. The theme is inspired by [Dracula](https://draculatheme.com/).

The app is **read-only**: it never changes the backlog files.

## Installation

```bash
uv tool install -e ~/Projects/Task_viewer   # installs the `task-viewer` command
```

## Usage

```bash
task-viewer                             # current directory (or the last backlog opened)
task-viewer ~/Projects/KubaEq           # project folder…
task-viewer ~/Projects/KubaEq/backlog   # …or the backlog/ folder itself
```

Inside the app, `o` switches projects without closing it: type the path (`→` completes it), pick a recent one or browse the tree (folders with a backlog are marked with `◆`). If the directory has no backlog or tasks, an alert tells you so and the current board stays open.

## Language

The interface follows the system's display language: **English**, **Brazilian Portuguese** or **Spanish**. Any other language falls back to English. To use another language for a single run:

```bash
LANGUAGE=pt_BR task-viewer   # or es, en
```

On Linux and macOS the language comes from `LANGUAGE`, `LC_ALL`, `LC_MESSAGES` or `LANG`, in this order; on Windows, from the Windows display language when none of them is set. Terms of the task format (columns, statuses, priorities, fields and sections) are not translated, and the keys are the same in every language.

## Board

Three columns: **To Do**, **In Progress** and **Done**. *Refused* tasks go in Done, in red, and stand out more than the Done ones (which are dimmed). Unknown statuses (e.g. `Blocked`) go to To Do with a `⚠`. Each card shows the id, priority, title, acceptance criteria progress and labels.

| Key | Action |
|---|---|
| `← → ↑ ↓` / `h l k j` | navigate (each column remembers its position) |
| `Home` `End` `PgUp` `PgDn` | first, last, jump 5 |
| `Enter` / click | open the task |
| `s` | cycle the sort order: priority → name → id |
| `p` / `n` | sort by priority / by name |
| `r` | reverse the order |
| `/` | filter by id, title, label or assignee (`Enter` keeps it, `Esc` clears it) |
| `o` / `Ctrl+O` | open another directory |
| `F5` / `Ctrl+R` | reload (the app also reloads by itself when a `.md` file changes) |
| `?` | help |
| `q` / `Esc` | quit, with confirmation: `s`/`y` = Yes, `n`/`Esc` = No (or click) |

## Task details

Opens in a window over the board. The header shows, in this order: **ID, Title, Status, Child of, Dependencies, Related to** (the last three only when present), followed by priority, labels, dates and `SP-spec`/`SP-plans`, and then the task sections.

| Key | Action |
|---|---|
| `↑ ↓` / `k j` | scroll the text (as in `less`) |
| `PgUp PgDn` / `b Space`, `Home End` / `g G` | page, start, end |
| `Tab` / `Shift+Tab` | cycle through the fields: ID → Child of → Dependencies → Related to → Description → Acceptance Criteria → Implementation Steps → ID. Focus starts on ID without a highlight; the focused field gets a colored background |
| `← →` | in a link field, choose the linked task |
| `Enter` / click on a link | open the linked task on top (windows stack) |
| `q` / `Esc` | close the top window and go back to the previous one |

Links show the status of the target task (`✓` Done, `✗` Refused, `◐` In Progress, `○` To Do), or `?` when the task does not exist in the backlog. If the open task is edited on disk, the window updates and keeps the focus and scroll position.

## Robustness

- Files with invalid YAML or no `id` are skipped and listed in a warning (the top bar shows how many).
- Duplicate ids: the oldest file is kept; the others are listed in the warning.
- The backlog folder's `README.md` is ignored; CRLF and BOM are accepted.
- Recent directories are stored in `$XDG_CONFIG_HOME/task-viewer/recent.json`.

## Development

```bash
uv sync
uv run pytest -q -n auto      # tests (logic + interface via Textual Pilot)
uv run ruff check .           # lint
uv run ruff format .          # formatting
uv run task-viewer tests/fixtures/backlog
```

CI (GitHub Actions) runs on every pull request and on every push to `main`: linting and formatting with Ruff, an up-to-date `uv.lock`, and the test suite with a minimum coverage of 93% on Linux and Windows, on Python 3.11 and 3.14. The **CI OK** check summarizes the result and is the quality gate for merging.

Architecture: the pure logic (`model`, `parser`, `loader`, `sorting`, `board`, `focus`, `recent`, `i18n`) is independent of the interface; `ui/` holds the Textual screens. The design is in `docs/superpowers/specs/`, the plan in `docs/superpowers/plans/` and the tasks in `backlog/`.

### Translations

The source text is in English, in the code, inside `_()` or `ngettext()`. The translations are in `src/task_viewer/locale/<language>/LC_MESSAGES/task_viewer.po`. After changing a text:

```bash
uv run pybabel extract --add-location=file --sort-by-file -o messages.pot src/task_viewer
uv run pybabel update -i messages.pot -d src/task_viewer/locale -D task_viewer --no-fuzzy-matching --ignore-obsolete --width 100
# translate the new entries in the .po files, then:
uv run pybabel compile -d src/task_viewer/locale -D task_viewer
```

Commit the `.po` and `.mo` files. The tests fail if a translation is missing, left over or not compiled.

## License

Distributed under the [MIT](LICENSE) license.
