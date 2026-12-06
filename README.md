<p align="center">
  <img src="assets/readme/hero.svg" width="100%" alt="tern-omp-todo, a Tern plugin for omp: omp's todo list docked above its status line, so you see where the agent is without a click. Shown in the Trail layout.">
</p>

<p align="center">
  <img src="assets/readme/demo.gif" width="100%" alt="A stand-in omp session in Tern: the docked list follows the agent as tasks finish, switches between the List, Trail and Card layouts, and minimizes to omp's own pill with Ctrl+Shift+U.">
</p>

In [Tern](https://stencil.so/tern), omp ([oh-my-pi](https://github.com/can1357/oh-my-pi)) draws its todo list as a small pill above the prompt box, and the list itself only shows in a popover after a click. This window plugin docks the list above omp's status line instead, so you can see where the agent is without clicking. The list pushes the conversation up. It never floats over it.

## Install

```sh
tern plugin install https://github.com/joaodutra88/tern-omp-todo
```

Tern loads it right away, with no restart. To update, run the same command with `--force`.

## Layouts

**List** is the default. It shows the last done, the current and the next task, on a rail.

<p align="center"><img src="assets/readme/list.png" width="600" alt="List layout: a done task struck through, the current task in bold and the next task, on a rail above omp's status line."></p>

**Trail** shows a bar with one segment per task, and the current task under it. Green segments are done, blue is the current task and gray is pending. A wider gap separates phases. Click the current-task line to open the whole list.

<p align="center"><img src="assets/readme/trail.png" width="600" alt="Trail layout: nine bar segments in three phases, five done, one current and three pending, with the current task under the bar."></p>

**Card** shows the current phase in a card, with the current and the next task.

<p align="center"><img src="assets/readme/card.png" width="600" alt="Card layout: the phase Fix the CSV parser, 3 of 5 done, with the current and the next task."></p>

Click the pill to open the whole list, docked in the same place. Click it again to close the list.

<p align="center"><img src="assets/readme/open.png" width="600" alt="The whole list open: three phases, nine tasks, docked above omp's status line."></p>

When every task is done, List and Card hide the docked list until omp clears the todo. Trail keeps the bar, all green.

## Use

| Command | Does |
| --- | --- |
| **omp todo: layout…** | Picks List, Trail or Card. Picking one also restores a minimized list. |
| **omp todo: minimize or restore** (`Ctrl+Shift+U`) | Minimized, the plugin installs no CSS, so you get omp's own pill, as without the plugin. |

Both choices are saved and apply to every omp session. Another open window picks a change up when Tern restarts.

## Limits

- It is CSS only. It restyles the `checklist` that omp already sends (`role="omp.hud.todo"`), and doesn't touch omp or its `todo` tool.
- Tern documents the `.sf-ck-*` classes it targets as "inner, may change". If a Tern update renames them, the selectors stop matching and you get omp's pill back. Nothing breaks.
- List and Card take the tasks around the current one from the current phase only. At the start or end of a phase they show fewer tasks.
- The web client runs no window entry, so it keeps omp's pill.

## Contributing

Bug reports and new layouts are welcome. [CONTRIBUTING.md](CONTRIBUTING.md) covers running it from a checkout, the checks and the release. If an AI agent does the work, have it read [AGENTS.md](AGENTS.md) first.

## License

[MIT](LICENSE)
