# Notes for AI coding agents

You are helping someone use, change or report a problem with **tern-omp-todo**, a [Tern](https://stencil.so/tern) window plugin that docks omp's todo list above omp's status line instead of hiding it in a pill. It is CSS only: it restyles the `checklist` omp already sends. Read this file before touching the code.

## Map

| File | What lives there |
|---|---|
| `plugin.toml` | Manifest. `id = "omp-todo"`; a window entry only, no host entry and no `styles`. Commands are `plugin.omp-todo.minimize` and `plugin.omp-todo.layout`. |
| `window.luau` | The window entry: `LAYOUTS` and `DEFAULT_LAYOUT`, the two palette commands, and `apply()`, which installs the sheets `base` and `layout` with `tern.css`, or empties both when minimized. |
| `css/base.css` | Shared by every layout: docks the popover in omp's activity row so it pushes the conversation up, keeps it open, and hides it when no task is left open. |
| `css/list.css`, `css/trail.css`, `css/card.css` | One file per layout, named after its id in `LAYOUTS`. |
| `scripts/check.py` | The gate: plain, and `--tern`. CI runs the plain one on every pull request and push to `main`. |
| `scripts/demo.py` | Records `assets/readme/demo.gif` and the layout PNGs in a headless Tern, with the files in `css/`. |
| `scripts/demo_fixture.py`, `scripts/demo.css` | The stand-in omp session the demo records, and the CSS that stands in for omp's own styles there. Not part of the plugin. |
| `assets/readme/` | README images: the hero and logos, the demo and the screenshots. |
| `CHANGELOG.md` | One `## <version>` section per version; CI publishes it as the release notes. |

## Rules that are easy to break

- **CSS only.** The plugin restyles the DOM Tern draws for omp's `checklist`. It never builds its own view and never changes omp or its `todo` tool.
- **Scope every selector.** A plugin sheet applies to the whole window. Every selector starts with `[data-role='omp.hud.activity']` or `[data-role='omp.hud.todo']`, so no other checklist changes. `scripts/check.py` fails a sheet that breaks this.
- **Tern's CSS is a subset.** Measured in Tern 0.9.43 with `tern ctl css`: the property `text-shadow`, the unit `rem`, the at-rules `@property` and `@starting-style`, and the function `linear()` are rejected. The sheets rely on `:has()` and relative colors like `rgb(from var(--accent) r g b / 22%)`, which work. The parser also takes the logical margins and paddings without an error, but no sheet uses them yet, so check their layout first. The plain check catches the rejected ones by text, listed in `BAD_CSS`. `--tern` passes each sheet through Tern's own parser and fails on any error it reports. In a user's Tern, an error shows in the log as `plugin style sheet has errors`. `tern docs styles/css` documents the engine, but its "Coming from the web" list says there is no `:has()` and no logical property, which 0.9.43 contradicts, so trust `--tern` over it.
- **Inner classes may change.** Tern documents `.sf-ck-pill`, `.sf-ck-pop`, `.sf-ck-phase`, `.sf-ck-ph`, `.sf-ck-item` and the `.st-*` state classes as inner parts. If a Tern update renames them, the selectors stop matching and the user sees omp's pill again. Check the live DOM with `tern ctl tree "[data-role='omp.hud.todo'] .sf-ck-item"` in a Tern pane before you change a selector.
- **Minimized installs no CSS at all.** Both sheets are set to empty, so the user gets omp's own pill exactly as without the plugin. Don't add a "minimized" style.
- **Two kv keys.** `tern.kv` holds `layout`, a layout id, and `minimized`, a boolean. A saved id that is no longer in `LAYOUTS` falls back to `DEFAULT_LAYOUT`. Renaming a layout id resets everyone who picked it, so say so in the changelog.
- **A layout is a file plus an entry.** A new layout is a `css/<id>.css` and a `LAYOUTS` entry with the same id. The check fails when one is missing.
- **No process and no network.** The plugin runs nothing and fetches nothing. Keep it that way; `SECURITY.md` promises it.
- **Window calls have 50 ms.** `apply()` reads two small files; keep work out of the commands.

## What the user can configure

The palette: **omp todo: layout…** picks List, Trail or Card and also restores a minimized list. **omp todo: minimize or restore** (`Ctrl+Shift+U`) toggles between the docked list and omp's own pill. Both choices live in `tern.kv` and apply to every omp session. Another open window picks a change up when Tern restarts. Nothing else is configurable; a different look is a new layout or a change to a layout file.

## Before you propose a change

```sh
python scripts/check.py          # manifest, changelog, Luau syntax, layouts, CSS rules, links in the docs
python scripts/check.py --tern   # also passes each sheet through Tern's parser, reloads the plugin and reads the log, when Tern is installed
```

Both must end with `all checks passed`. The plain run needs `luau-compile` on `PATH` or `LUAU_DIR`. After a CSS change, run `python scripts/demo.py` to record the README demo and screenshots again; it needs `tern` and `ffmpeg` on `PATH`. A change users will notice gets a line under the next version in `CHANGELOG.md`.

## When the user hits a bug

Collect these and offer to open the issue for them. Show the text first, and only file it after they agree:

1. `tern plugin list --json`, just the `omp-todo` entry.
2. Lines with `omp-todo` from Tern's log, `%LOCALAPPDATA%\Tern\Logs\tern.log` on Windows. A window failure and CSS errors show only there, not in `tern plugin list`.
3. `tern --version` and `omp --version`.
4. The layout in use, and a screenshot of the docked list against what they expected.
5. Optional: `tern ctl tree "[data-role='omp.hud.todo'] .sf-ck-item"` run in a Tern pane of that window, which shows the classes Tern draws now.

```sh
gh issue create --repo joaodutra88/tern-omp-todo --template bug_report.yml
```

If `gh` can't use the template non-interactively, pass `--title` and `--body` with the same sections as `.github/ISSUE_TEMPLATE/bug_report.yml`.
