# Contributing

Issues and pull requests are welcome: bugs, new layouts, better styling. If an AI agent is doing the work, have it read [AGENTS.md](AGENTS.md) first.

## Run it locally

```sh
git clone https://github.com/joaodutra88/tern-omp-todo
tern plugin link tern-omp-todo
```

Tern loads a linked plugin from your checkout and reloads it when a file changes. You can also run `tern plugin reload omp-todo`, then `tern plugin list` to see whether it loaded. The plugin is a window half only, and `tern plugin list` shows the host's catalog, so it says `ready` even when the window entry fails. A window failure shows as a toast, in Preferences › Plugins and in Tern's log.

## How it works

omp sends its todo list as a `checklist` node in `hud` mode, with `role="omp.hud.todo"`, inside its activity row, `role="omp.hud.activity"`. Tern draws that as `[data-role='omp.hud.activity'] > [data-role='omp.hud.todo']`, which holds the pill `.sf-ck-pill` and the popover `.sf-ck-pop`.

Inside the popover, each phase is a `.sf-ck-phase` with its header `.sf-ck-ph`. Each task is a `.sf-ck-item` with one state class: `.st-done`, `.st-active`, `.st-pending`, `.st-blocked` or `.st-dropped`. The todo gets `.open` while the whole list is open.

`window.luau` installs `css/base.css` as the sheet `base` and the chosen layout's `css/<id>.css` as the sheet `layout`, both with `tern.css`. `base.css` docks the popover in the activity row, and each layout file shapes it. Minimized, both sheets are empty.

Tern documents the `.sf-ck-*` classes as inner parts that may change between versions. The `data-role` attributes are stable hooks. `tern docs elements/work` has the checklist's full markup under `checklist`.

A new layout is a `css/<id>.css` plus an entry in `LAYOUTS` in `window.luau`.

## See the DOM you style

`tern ctl` drives the window you type it in when you run it in a Tern pane, with no endpoint to set up. Open an omp session that has a todo list, then run these in another pane of the same window:

```sh
tern ctl tree "[data-role='omp.hud.todo'] .sf-ck-item"
tern ctl css
```

`tree` prints the visible elements a selector matches, with their tag, classes, text and position. `css` lists the installed style sheets in cascade order; this plugin's are `plugin:local:omp-todo:base` and `plugin:local:omp-todo:layout`. `scripts/demo.py` does the same against a headless window: it starts `tern serve --control 0` and sends `tern ctl --control <port> tree <selector>`.

## Validate your change

Install the [Luau CLI](https://github.com/luau-lang/luau/releases/latest), with `luau-compile` on `PATH` or `LUAU_DIR` set to its folder, then:

```sh
python scripts/check.py          # manifest, changelog, Luau syntax, layouts, CSS rules, links in the docs
python scripts/check.py --tern   # also passes each sheet through Tern's parser, reloads the plugin in your Tern and reads its log
```

Each should end with `all checks passed`.

- The plain run needs no Tern. It checks that every layout in `LAYOUTS` has its CSS file and the other way round, that no sheet uses CSS on the list Tern rejects, that every selector starts with `[data-role='omp.hud.activity']` or `[data-role='omp.hud.todo']`, and that relative links and images in `README.md`, `CONTRIBUTING.md` and `AGENTS.md` point at files that exist.
- `--tern` first starts a headless `tern serve --control 0`, loads each sheet in `css/` with `tern ctl --control <port> css omp-todo-<id> <file>`, and fails on every error Tern's own parser reports, as `file:line:column: message`. Then it runs `tern plugin reload omp-todo`, checks that `tern plugin list --json` has `omp-todo` with status `ready`, and reports the warnings and errors in Tern's log that mention `omp-todo`. CI doesn't run it, because Tern's download sits behind a waitlist, so run it before you ask for a merge when you have Tern. Set `TERN_LOG` when your log is not at `%LOCALAPPDATA%\Tern\Logs\tern.log`.

## Demo and screenshots

After a CSS change, record the README demo and screenshots again:

```sh
python scripts/demo.py
```

It needs `tern` and `ffmpeg` on `PATH`. It runs a headless Tern with a stand-in omp session, `scripts/demo_fixture.py`, loads the files in `css/` and writes `demo.gif` and the PNGs to `assets/readme/`. `scripts/demo.css` only stands in for omp's own styles in that session. The check script leaves it alone.

## Release

1. Bump `version` in `plugin.toml`.
2. Add a `## <version>` section to `CHANGELOG.md`. The check fails without it.
3. Merge to `main`. CI publishes the GitHub release `v<version>`, with that section as the notes.

Users update with `tern plugin install https://github.com/joaodutra88/tern-omp-todo --force`. A linked checkout updates with `git pull`.

## What CI runs

On every pull request and every push to `main`, the `check` job runs `python scripts/check.py` on Linux. On `main`, the `release` job runs after it and publishes a GitHub release when `plugin.toml` names a version that has none yet. Luau is pinned in `.github/workflows/check.yml`. Dependabot keeps the actions current.

## Things Tern is strict about

- Tern's CSS engine is a subset, and a rule it rejects is an error in its log, not a silent no-op. Tern drops the declaration, or the whole rule for a selector it can't parse, and logs `plugin style sheet has errors` with the sheet name. Measured in Tern 0.9.43 with `tern ctl css`: the property `text-shadow`, the unit `rem`, the at-rules `@property` and `@starting-style`, and the function `linear()` are rejected. The sheets in `css/` rely on `:has()` and `rgb(from var(--accent) r g b / 22%)`, which the screenshots show working, and on `:nth-child(-n+3 of .x)` for a phase with no current task, which the parser accepts but no screenshot shows. The parser also takes `margin-block`, `margin-inline`, `padding-block` and `padding-inline` without an error, but no sheet here uses them, so check that one lays out before you rely on it. The plain check catches the rejected ones by text, listed in `BAD_CSS` in `scripts/check.py`. `--tern` passes each sheet through Tern's parser, which catches the rest, such as an unsupported pseudo-class like `:enabled`. `tern docs styles/css` documents the engine, but its "Coming from the web" list says there is no `:has()` and that logical properties log `unknown property`, which the 0.9.43 parser and the sheets here contradict. When the doc and `--tern` disagree, trust `--tern`.
- A plugin sheet applies to the whole window. That is why every selector starts with omp's `data-role`.
- The `.sf-ck-*` classes are Tern's inner parts. If a Tern update renames them, the selectors stop matching and users get omp's pill back. Check the DOM with `tern ctl tree` after a Tern update.
- Files are UTF-8 with LF line endings. `.gitattributes` makes Git store text files with LF.
