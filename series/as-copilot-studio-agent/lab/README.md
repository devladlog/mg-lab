# AS-CS lab: lab script, policies and document builder

The lab kit for [DEVLADLOG Applied Skills: Build an Agent in Microsoft Copilot Studio](../). Everything is fictional Contoso data.

| Path | What |
|---|---|
| `src/scripts/asa_lab.py` | The lab script, with five commands (listed below) |
| `src/scripts/dvlite.py` | A minimal Dataverse Web API client used by the lab script (standard library only) |
| `src/knowledge/` | The four fictional Contoso vendor policies, in Markdown with a short front matter: onboarding and approval tiers, payment terms, security requirements, renewals and offboarding |
| `src/kbpack/` | The document builder that turns the Markdown into Word files: headings, paragraphs, bullets and tables |
| `tests/` | Tests against an in-memory Dataverse: no tenant, no network |

The lab script's commands:

- `kb`: builds the four policy files as `.docx`, locally, with no sign-in. Ready-built copies are in [episode 2](../episodes/02-agent-setup-model-knowledge/src/knowledge/).
- `setup`: creates the publisher *Contoso Lab* (prefix `contoso`, choice value prefix 72700) and the unmanaged solution *Contoso Vendor Desk Lab*, only if they're missing.
- `seed`: writes five fictional Vendor Request rows, VR-0001 to VR-0005. It's used from episode 3 on and needs the Vendor Request table.
- `check`: read only.
- `teardown`: removes the solution and the publisher, but only once they hold nothing.

Every write command takes `--dry-run`, which prints the requests without sending them.

The lab in the videos uses its own publisher and solution names; this script uses Contoso ones. What matters for the assessment task is the same: the agent's solution is chosen **before the first save**.

## Run it

You need Python 3.10 or later. The `kb` command and its test also need `python-docx` and `PyYAML`. For the Dataverse commands you need the Azure CLI, signed in as a user with the System Administrator role in your practice environment.

```
pip install pytest python-docx pyyaml
python -m pytest -q tests

python src/scripts/asa_lab.py kb --out out/kb        # out/kb/Policies: the four .docx files

az login
export DATAVERSE_URL=https://<your environment>.crm.dynamics.com
export DATAVERSE_ACCESS_TOKEN=$(az account get-access-token --resource $DATAVERSE_URL --query accessToken -o tsv)
python src/scripts/asa_lab.py setup --dry-run
python src/scripts/asa_lab.py setup
python src/scripts/asa_lab.py check
```

The script prints names and counts only, never a host, an id or a token. None of its commands uses Copilot Credits. Credits are used in Copilot Studio itself, as each episode explains.

The lab data is fictional (Contoso). Code is provided as shown in the episodes, under the licence at the root of this repository.
