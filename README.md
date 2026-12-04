# tern-omp-todo

In [Tern](https://stencil.so/tern), omp ([oh-my-pi](https://github.com/can1357/oh-my-pi)) draws its todo list as a small pill above the composer, and the list itself only shows in a popover after a click. This window plugin docks the list above omp's status line instead, so you can see where the agent is without clicking. The list pushes the conversation up. It never floats over it.

![omp's todo list docked in Tern, in the List, Trail and Card layouts, then minimized with Ctrl+Shift+U](assets/demo.gif)

## Install

```sh
tern plugin install https://github.com/joaodutra88/tern-omp-todo
```

## Layouts

**List** (default) shows the last done, the current and the next task, on a rail.

![List](assets/list.png)

**Trail** shows a bar with one segment per task, and the current task under it. Green segments are done, blue is the current task and gray is pending. A wider gap separates phases. Click the current-task line to open the whole list.

![Trail](assets/trail.png)

**Card** shows the current phase in a card, with the current and the next task.

![Card](assets/card.png)

Click the pill to open the whole list, docked in the same place. Click it again to close the list.

![The whole list, open](assets/open.png)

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

## Screenshots

`python scripts/demo.py` writes `assets/demo.gif` and the PNGs above. It records a headless Tern that runs a stand-in omp session (`scripts/demo_fixture.py`) and loads the files in `css/`, so run it again after a CSS change. It needs `tern` and `ffmpeg` on `PATH`.

## License

MIT
