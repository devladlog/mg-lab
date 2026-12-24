# AB-410 lab: lab script

The lab kit for [DEVLADLOG Exam Prep: AB-410](../). The script loads the fictional supplier onboarding data of Contoso Facilities Group into the tables you build step by step in episode 3. It never creates schema.

| Path | What |
|---|---|
| `src/scripts/ab410_lab.py` | The lab script, with four commands (listed below) |
| `src/scripts/dvlite.py` | A minimal Dataverse Web API client (standard library only) |
| `tests/` | Tests against an in-memory Dataverse: no tenant, no network |

The four commands:

- `check`: read only. It reports the solution, the four tables and their row counts.
- `seed`: idempotent. It writes 10 accounts, 20 contacts, 8 categories, 12 policies, 60 applications and 150 documents, plus the category links once the many-to-many relationship exists.
- `teardown --confirm AB410`: deletes the seeded rows and every row of the four AB-410 tables, nothing else.
- `touch --name "<company>"`: re-sends one application's stage unchanged, for episode 8.

`seed` and `teardown` take `--dry-run`, which prints the requests without sending them.

## How the script finds your tables

It reads the table definitions to find the entity set names, primary columns, choice values, lookups and the many-to-many relationship. So a lookup that the data workspace named after its target table is found anyway. If something doesn't match, `check` reports it.

It does expect these names from episode 3:

- the logical names `<prefix>_supplierapplication`, `<prefix>_supplierdocument`, `<prefix>_supplierpolicy` and `<prefix>_suppliercategory`, plus the column names in the script's `COL` list;
- these choice labels:
  - **Stage:** Submitted, Document check, Risk review, Approved, Rejected;
  - **Contoso risk level:** Low, Medium, High;
  - **Document type:** Certificate of insurance, Tax certificate, Bank letter, ISO certificate, Signed NDA.

## Run it

You need Python 3.10 or later and the Azure CLI, signed in as a user with the System Administrator role in your environment.

```
pip install pytest
python -m pytest -q tests

az login
export DATAVERSE_URL=https://<your environment>.crm.dynamics.com
export DATAVERSE_ACCESS_TOKEN=$(az account get-access-token --resource $DATAVERSE_URL --query accessToken -o tsv)
export LAB_PREFIX=<your publisher prefix>        # default cpr
export LAB_SOLUTION=<unique name of your lab solution>   # default AB410Lab
python src/scripts/ab410_lab.py check --episode 3
python src/scripts/ab410_lab.py seed --dry-run
python src/scripts/ab410_lab.py seed
```

The script prints names and counts only, never a host, an id or a token. All data is fictional: e-mail addresses are on `fabrikam.example`, and the bank account numbers are made up.

The lab data is fictional (Contoso). Code is provided as shown in the episodes, under the licence at the root of this repository.
