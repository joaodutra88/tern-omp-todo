# Changelog

Every version `plugin.toml` names has a section here. When that version reaches `main`, CI publishes the section as the notes of its GitHub release.

## 0.1.0

- First release. The plugin docks omp's todo list above its status line, so you see where the agent is without opening the pill. The list pushes the conversation up and never floats over it.
- Three layouts. **List**, the default, shows the last done, the current and the next task on a rail. **Trail** shows a bar with one segment per task and the current task under it. **Card** shows the current phase in a card, with the current and the next task.
- Click the pill to open the whole list in the same place. Click it again to close it.
- **omp todo: layout…** picks the layout. **omp todo: minimize or restore** (`Ctrl+Shift+U`) installs no CSS at all, so you get omp's own pill back. Both choices are saved and apply to every omp session.
