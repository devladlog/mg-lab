# MB-230 lab kit: `mb230_lab.py`

One script for the whole series. It fills your Dynamics 365 Customer Service trial environment with the fictional **Contoso Bikes Service Desk** data that the episodes use, checks it, and removes it again. Python 3.9 or later, standard library only: nothing to install.

- **Series plan and episode list:** [MB-230 Exam Prep](../)

## What `seed` creates

| Rows | Count | Used in |
|---|---|---|
| Subjects Warranty, Repairs, E-bike electrical, Orders | 4 | case subjects, article subjects, episode 8 skills |
| Products Contoso City 3, Contoso E-Bike X1, Contoso Kids 20 (unit group *Default Unit*, published) | 3 | cases, case summaries (episode 5) |
| Accounts Contoso Retail, Contoso Cycle Hire | 2 | everywhere |
| Contacts (5 with `.example` addresses, plus **Casey Morgan**, the test sender) | 6 | episode 2 e-mail to case, episode 11 surveys |
| Knowledge articles, English, published | 12 | episode 3 search, episode 5 Copilot |
| Translations, Portuguese (Portugal), published: warranty registration, order status, tyre pressure | 3 | episode 3 language filters, episode 5 language rule |
| Draft article *Brake squeal in wet weather* | 1 | episode 3: review and publish |
| Open cases with call notes | 10 | episodes 2 to 9 |
| Resolved historical cases, 15 per skill, descriptions over 40 words (field `skill` in the JSON) | 60 | episode 8 intelligent skill finder, similar cases |

*Battery won't charge after a firmware update* is deliberately **not** translated: you create its Portuguese version in episode 3 (`episodes/03-knowledge-search-translations-sources/src/knowledge/battery-pt-PT.md`).

**Casey Morgan** gets your own e-mail address, read with WhoAmI at seed time and never printed. In episode 2 you send the test e-mail from your own mailbox. Learn's sender resolution order puts a row that the queue owner owns before the system user, so the incoming e-mail resolves to Casey and the record creation rule finds a customer. Run the kit as the user who creates the queue, so that user owns both. If you already created Casey Morgan yourself in episode 2, the kit finds the contact by name and leaves it alone.

Every seeded row carries `importsequencenumber = 230230` (the translations are found by title). `teardown` deletes those rows only: anything you create in the episodes stays.

## Commands

```text
python3 mb230_lab.py plan                 # no network: what seed would create
python3 mb230_lab.py seed                 # dry run against your environment: reads, plans, writes nothing
python3 mb230_lab.py seed --apply         # create the missing rows (idempotent: a second run creates nothing)
python3 mb230_lab.py check                # counts, test sender, published articles; exit 1 if anything is missing
python3 mb230_lab.py kb-check             # episode 3: state, language, words and Copilot-ready per article
                                          # (Copilot-ready = Published, with content, in a language Copilot supports:
                                          #  Learn's table, checked 23 Dec 2026, has no Portuguese (Portugal) for Ask a question)
python3 mb230_lab.py sla --case "TITLE"   # episode 6: the SLA KPI instances of one case
python3 mb230_lab.py teardown [--apply]   # delete seeded rows only (dry run by default)
python3 mb230_lab.py export-historical    # regenerate data/historical-cases.json from historical.py
```

## Connection

- `DATAVERSE_URL`: your environment URL, for example `https://<your environment>.crm.dynamics.com`. Set it in the shell. The kit never prints it.
- The token: `DATAVERSE_ACCESS_TOKEN` if you set it. Otherwise the kit asks your own Azure CLI session with `az account get-access-token --resource <environment URL>`, so run `az login` first. The kit never signs in, and never prints or stores the token. If the session has expired, it stops and says so.
- Your user needs the System Administrator role in the environment.

## Before the first seed

1. A Customer Service trial environment with the Dynamics 365 apps, your licence and the System Administrator role.
2. Run `python3 mb230_lab.py seed` (the dry run) and read the plan. Then run `seed --apply`: about 190 Web API writes, a few minutes.
3. `python3 mb230_lab.py check` must end with `Lab ready.`
4. Turn on Dataverse search for the environment in the Power Platform admin center. Knowledge search filters and Copilot over the knowledge base both depend on it (episodes 3 and 5).

## Tests (offline)

`python3 -m pytest -q tests` runs 9 tests with an in-memory fake of the Web API: seed counts and idempotency, check, kb-check, teardown scope, dry runs that send nothing, and the data rules (15 cases per skill, more than 40 words per historical description, article descriptions of 155 characters or fewer, `.example` addresses only, no GUIDs).

## Assumptions

The kit assumes four things about a Customer Service trial. If one doesn't hold in your environment, the error names the call that failed:

- `importsequencenumber` is accepted on create for every table used. If it isn't, remove it for that table and tear down by name.
- The unit group *Default Unit* exists. If it doesn't, the kit skips the products and creates the cases without a product.
- `CreateKnowledgeArticleTranslation` works with the pt-PT language, and articles are published with `statecode 3 / statuscode 7`.
- `CloseIncident` accepts status 5 (Problem Solved) and 1000 (Information Provided).

All data is fictional (Contoso). Not affiliated with or endorsed by Microsoft.
