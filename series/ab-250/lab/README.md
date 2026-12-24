# AB-250 lab: seed script and fictional data

The lab kit for [DEVLADLOG Exam Prep: AB-250](../). It writes the fictional customers of **Contoso Care** into a Dynamics 365 Contact Center trial of your own. Every row it writes carries the description *Contoso Care lab data (fictional)*, so you can tell it apart from the trial's sample data.

| Path | What |
|---|---|
| `src/scripts/contoso_care_seed.py` | The seed script. It runs in three modes: `--dry-run` lists the writes without sending them, a normal run writes the rows, and `--csv <folder>` writes CSV files for an import in Power Apps with no tenant at all |
| `src/scripts/contoso_care_data.py` | The fictional data, used by episodes 2 to 7. The case topics match the routing rules of episode 4 |
| `src/scripts/dvlite.py` | A minimal Dataverse Web API client (standard library only) |
| `tests/` | Offline tests: an in-memory Dataverse, no tenant, no network |

## What the seed writes

| Table | Rows | Matched by (so a second run writes nothing) |
|---|---|---|
| Account | 12 fictional companies in Portugal, Spain and Andorra | Name |
| Contact | 40 fictional people, with e-mail addresses on `example.com` and phone numbers from the 555-0100 to 555-0199 range that is reserved for fiction | E-mail |
| Case | 60 cases on six topics (washing machines, refrigerators, two on orders, billing and warranty), if the environment has the Case table | Title |

The script prints counts only, never a URL, an id, a token, an e-mail address or a phone number.

## Run it

You need Python 3.10 or later and the Azure CLI, signed in as a user with the System Administrator role in your Contact Center trial.

```
pip install pytest
python -m pytest -q tests

az login
export DATAVERSE_URL=https://<your environment>.crm.dynamics.com
export DATAVERSE_ACCESS_TOKEN=$(az account get-access-token --resource $DATAVERSE_URL --query accessToken -o tsv)
python src/scripts/contoso_care_seed.py --dry-run
python src/scripts/contoso_care_seed.py
python src/scripts/contoso_care_seed.py            # again: nothing is written twice
```

In PowerShell, set the variables like this:

```
$env:DATAVERSE_URL = "https://<your environment>.crm.dynamics.com"
$env:DATAVERSE_ACCESS_TOKEN = az account get-access-token --resource $env:DATAVERSE_URL --query accessToken -o tsv
```

Copy the environment URL from the Power Platform admin center (**Environments** > your trial > **Environment URL**).

If you can't use the Azure CLI, write CSV files with `python src/scripts/contoso_care_seed.py --csv out` and import them in Power Apps. Import accounts first, then contacts, then cases.

The lab data is fictional (Contoso). Code is provided as shown in the episodes, under the licence at the root of this repository.
