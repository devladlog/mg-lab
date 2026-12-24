# AS canvas apps lab: task cards and lab scripts

The lab kit for [DEVLADLOG Applied Skills: canvas apps](../). Fictional Contoso data only.

| Path | What |
|---|---|
| [`practice/task-cards.md`](practice/task-cards.md) | The practice run of episode 5: an original scenario, 16 task cards, a 45-minute time budget and a self-check |
| `src/scripts/as_canvas_lab.py` | The lab script: `check` (read only: catalog, solution, apps, ASC- rows, SKU key), `teardown` (deletes only catalog items whose SKU starts with ASC-), `practice-setup` (creates the table *Site visit* in your solution and seeds 12 rows), `practice-check` (read only), `practice-teardown` (deletes only that table); `--dry-run` where it applies |
| `src/scripts/dvlite.py` | A minimal Dataverse Web API client |
| `tests/` | Tests against an in-memory fake Dataverse, no tenant needed |

## Set up

The build episodes (2 to 4) use the Contoso Procure **Catalog items** table of the [Power Platform build-along](../../power-platform-build/episodes/01b-dataverse-model-real-data/) (SKU with an alternate key, category, unit price, unit, active, preferred vendor). Every row the series writes has a SKU starting with **ASC-**.

```
pip install pytest
python -m pytest -q tests

export DATAVERSE_URL=https://<your environment>.crm.dynamics.com
export DATAVERSE_ACCESS_TOKEN=$(az account get-access-token --resource $DATAVERSE_URL --query accessToken -o tsv)
export LAB_SOLUTION=<unique name of your lab solution>
python src/scripts/as_canvas_lab.py check
python src/scripts/as_canvas_lab.py practice-setup
```

The script never prints the URL or the token, and never touches rows or tables it didn't create.

The lab data is fictional (Contoso). Code is provided as shown in the episodes, under the licence at the root of this repository.
