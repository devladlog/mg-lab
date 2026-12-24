# AS-PA lab: lab script and practice material

The lab kit for [DEVLADLOG Applied Skills: Power Automate](../). Everything is fictional Contoso data and everything the scripts create starts with **ASPA**, so a teardown removes exactly what the series created.

| Path | What |
|---|---|
| `src/scripts/aspa_lab.py` | The lab script: `check` (read only), `prepare-quotes`, `prepare-list`, `prepare-practice`, `flows-off`, `teardown`; `--dry-run` prints the requests without sending them |
| `src/scripts/dvlite.py` | A minimal Dataverse Web API client used by the lab script |
| `src/seed/equipment-requests.csv` | 10 equipment requests for the list *ASPA Equipment requests* (episode 2) |
| `src/seed/maintenance-tickets.csv` | 8 tickets for *ASPA Maintenance tickets* (practice run, episode 6) |
| `src/seed/make_aspa_files.py` | Builds the files deterministically: *ASPA-Stock.xlsx* (600 items, more than the 256 rows *List rows present in a table* returns without pagination), *ASPA-Assets.xlsx* (practice run) and a one-page supplier quote PDF |
| `src/flows/ASPA04NewRequestTriage.json` | The triage flow of episode 4 (trigger conditions, conditions, run after) |
| `src/samples/triage-items.json` | Sample items for the trigger-condition truth table |
| `src/tools/aspa_truth.py` | Runs the triage flow offline: what the trigger conditions let through, and which actions run when the Teams post fails |
| `src/tools/flowsim.py` | The offline flow simulator |
| `src/practice/inbox.html` | The practice run: a 45-minute timer and twelve emails from the facilities lead, an **original scenario** that doesn't imitate the real assessment. Open it in a browser from your computer |
| `tests/` | Tests for all of the above (no tenant needed) |

## Set up

```
pip install pytest openpyxl
python -m pytest -q tests

# files for the episodes (Excel workbooks and the quote PDF)
python src/seed/make_aspa_files.py out

# against your own tenant
export SHAREPOINT_HOST=<your tenant>.sharepoint.com
export GRAPH_ACCESS_TOKEN=$(az account get-access-token --resource https://graph.microsoft.com --query accessToken -o tsv)
export DATAVERSE_URL=https://<your environment>.crm.dynamics.com
export DATAVERSE_ACCESS_TOKEN=$(az account get-access-token --resource $DATAVERSE_URL --query accessToken -o tsv)
python src/scripts/aspa_lab.py check --site /sites/<your site>
python src/scripts/aspa_lab.py prepare-list --site /sites/<your site> --dry-run
```

The script prints names and counts only, never a host, an id, an address or a token. In `src/flows/ASPA04NewRequestTriage.json`, replace the SharePoint site address and the recipient with your own before you import or compare.

The lab data is fictional (Contoso). Code is provided as shown in the episodes, under the licence at the root of this repository.
