# MB-820 lab: workspace builder and app ids

The lab kit for [DEVLADLOG Exam Prep: MB-820](../). The AL code of the series lives in each episode folder under `src/al`, as a delta: new or changed files, plus an optional `_remove.txt` listing relative paths to delete.

| Path | What |
|---|---|
| `Build-Mb820Workspace.ps1` | Copies the deltas of episodes 02 to `-UpTo`, in order, into one working folder. The result is the Contoso Equipment Rental solution as it stands at the end of that episode |
| `Set-ContosoAppIds.ps1` | Gives each app in the working folder its own `id`, and sets the same ids in `dependencies` and `internalsVisibleTo`. It keeps the ids in a file next to the working folder, so every later run reuses them |
| `tests/` | Tests that run both scripts on temporary folders (`python -m pytest -q tests`; needs PowerShell 7) |

## Use it

```
pwsh -File series/mb-820/lab/Build-Mb820Workspace.ps1 -UpTo 3 -Target ./mb820-ws
pwsh -File series/mb-820/lab/Set-ContosoAppIds.ps1 -Workspace ./mb820-ws
```

Then open the folder in Visual Studio Code with the AL Language extension. In each project's `.vscode/launch.json`, set `environmentName` to your own sandbox; the series names its sandbox `MB820-DEV`. Give each app its own `id` in `app.json`: the repository holds the all-zero placeholder. `Set-ContosoAppIds.ps1` does it for every app and every reference (from episode 3 on there are three apps that refer to each other), and stores the ids in `mb820-ws.app-ids.json`, next to the folder. Run it again after every build of the workspace. For episode 2's single app, `New-Guid` in PowerShell is enough. Finally, download the symbols. `-Clean` replaces an earlier copy and keeps the downloaded symbols in `.alpackages`.

Both scripts work in PowerShell 7 and Windows PowerShell 5.1. The builder reads only this repository and writes only the target folder; `Set-ContosoAppIds.ps1` changes only the `app.json` files in the working folder and writes its ids file.

The lab data is fictional (Contoso). Code is provided as shown in the episodes, under the licence at the root of this repository.
