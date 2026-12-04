# tern-omp-todo

In [Tern](https://stencil.so/tern), omp draws its todo list as a small pill above the composer, and the list itself only shows in a popover after a click. This window plugin docks the list above omp's status line instead, so you can see where the agent is without clicking. The list pushes the conversation up; it never floats over it.

## Layouts

**List** (default): the last done, the current and the next task, on a rail.

![List](assets/list.png)

**Trail**: a bar with one segment per task (green done, blue current, gray pending; a wider gap between phases) and the current task under it. Click that line to open the whole list.

![Trail](assets/trail.png)

**Card**: the current phase in a card, with the current and the next task.

![Card](assets/card.png)

Click the pill (in Trail, the current-task line) to open the whole list, docked in the same place; click again to close it.

![The whole list, open](assets/open.png)

When every task is done, the docked list hides until omp clears the todo.

## Use

| Command | Does |
| --- | --- |
| **omp todo: layout…** | Picks List, Trail or Card. Picking one also restores a minimized list. |
| **omp todo: minimize or restore** (`Ctrl+Shift+U`) | Minimized, the plugin installs no CSS, so you get omp's own pill, as without the plugin. |

Both choices are saved and apply to every omp session. Another open window picks a change up when Tern restarts.

## Install

```sh
tern plugin install https://github.com/joaodutra88/tern-omp-todo
```

## Limits

- It is CSS only: it restyles the `checklist` that omp already sends (`role="omp.hud.todo"`), and doesn't touch omp or its `todo` tool.
- Tern documents the `.sf-ck-*` classes it targets as "inner, may change". If a Tern update renames them, the selectors stop matching and you get omp's pill back; nothing breaks.
- The web client runs no window entry, so it keeps omp's pill.

## License

MIT
