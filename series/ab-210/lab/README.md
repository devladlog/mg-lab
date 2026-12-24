# AB-210 lab: lab script and seed data

The lab kit for [DEVLADLOG Exam Prep: AB-210](../). It sets up a Dynamics 365 Sales trial of your own with the fictional history of **Contoso Smart Buildings**. Every row the script creates starts its description with the marker **[AB210 lab]**, so a teardown removes exactly what the script created.

| Path | What |
|---|---|
| `src/scripts/ab210_lab.py` | The lab script, with four commands. `--dry-run` prints the requests without sending them |
| `src/scripts/dvlite.py` | A minimal Dataverse Web API client used by the lab script (standard library only) |
| `tests/` | Tests that run the lab script against an in-memory Dataverse: no tenant, no network |

The four commands:

- `bootstrap`: run once. It creates the publisher, the solution, the territories and the competitor.
- `seed`: run once. It's idempotent, so a second run writes nothing.
- `check`: read only.
- `teardown`: guarded by `--confirm AB210`.

## What the script creates

`bootstrap` creates:

- the publisher *Contoso Sales Lab*, with prefix `csl`;
- the empty unmanaged solution *AB210 Lab*, where every customization of the series goes;
- four territories: *Europe*, with *Iberia*, *DACH* and *Nordics* under it;
- the competitor *Tailwind Traders*.

`seed` creates:

- 8 accounts and 32 contacts;
- 300 leads: 110 qualified, 110 disqualified and 80 open;
- 200 opportunities: 70 won, 60 lost and 70 open.

The created dates are backdated from 5 January 2026, so predictive scoring gets the minimum history Learn asks for: 40 qualified and 40 disqualified leads, and 40 won and 40 lost opportunities. Three stories are planted in the data for later episodes:

- partner-referred transportation leads qualify more often;
- Tailwind Traders is the competitor on most lost Iberia deals of Q3 2026;
- DACH wins more than Iberia in the current quarter.

The script doesn't create business units, teams, roles, the product catalog or any customization. You build those step by step in the episodes. Every person, company and e-mail address is invented, and every address is on `example.com`. Nothing is ever e-mailed.

## Set up

You need Python 3.10 or later, the Azure CLI, and a Dynamics 365 Sales trial where your user has the System Administrator role.

```
pip install pytest
python -m pytest -q tests

# against your own trial environment
az login
export DATAVERSE_URL=https://<your environment>.crm.dynamics.com
export DATAVERSE_ACCESS_TOKEN=$(az account get-access-token --resource $DATAVERSE_URL --query accessToken -o tsv)
python src/scripts/ab210_lab.py bootstrap --dry-run
python src/scripts/ab210_lab.py bootstrap
python src/scripts/ab210_lab.py seed
python src/scripts/ab210_lab.py check --episode 2
```

The seed sends about 900 write requests, so give it some minutes. If the token expires, get a new one and run `seed` again: it skips what already exists. The script prints names and counts only, never a host, an id or a token.

`seed` writes `seed-day.txt` next to the script, holding the day it ran. Later, `check --episode 7` uses it to print the planted stories. When you've finished the series, run `teardown --confirm AB210`. It deletes the marked rows; the solution, the publisher and your own configuration stay.

The lab data is fictional (Contoso). Code is provided as shown in the episodes, under the licence at the root of this repository.
