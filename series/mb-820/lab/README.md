# MB-820 lab: workspace builder

The lab kit for [DEVLADLOG Exam Prep: MB-820](../). The AL code of the series lives in each episode folder under `src/al`, as a delta: new or changed files, plus an optional `_remove.txt` listing relative paths to delete.

| Path | What |
|---|---|
| `Build-Mb820Workspace.ps1` | Copies the deltas of episodes 02 to `-UpTo`, in order, into one working folder. The result is the Contoso Equipment Rental solution as it stands at the end of that episode |

## Use it

```
pwsh -File series/mb-820/lab/Build-Mb820Workspace.ps1 -UpTo 2 -Target ./mb820-ws
```

Then open the folder in Visual Studio Code with the AL Language extension. In each project's `.vscode/launch.json`, set `environmentName` to your own sandbox; the series names its sandbox `MB820-DEV`. Give each app its own `id` in `app.json`: the repository holds the all-zero placeholder, so generate one with `New-Guid` in PowerShell. Finally, download the symbols. `-Clean` replaces an earlier copy and keeps the downloaded symbols in `.alpackages`.

The script works in PowerShell 7 and Windows PowerShell 5.1, reads only this repository and writes only the target folder.

The lab data is fictional (Contoso). Code is provided as shown in the episodes, under the licence at the root of this repository.
