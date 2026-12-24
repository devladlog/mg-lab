# AS autonomous agents lab: lab script, documents and flow specifications

Everything the series builds, as text you can follow step by step in your own trial and sandbox. Fictional Contoso data only. AS-2 to AS-6 are episodes 2 to 6.

| Folder | What |
|---|---|
| `asauto_lab.py` | The lab script: `check`, `apply`, `reset` and `teardown` for the maintenance table (40 seed tickets), the SharePoint library and list, and the practice run's starting state; `--dry-run` prints the plan |
| [`episode-02/`](episode-02/) | Agent instructions v1 and the six knowledge documents: priority matrix, SLA targets, after-hours emergency procedure, contractor access rules, site directory, on-call rota |
| [`episode-03/`](episode-03/) | Instructions v2 (tools) and the specifications of AF1 *Create maintenance ticket* and AF2 *Get ticket status* |
| [`episode-04/`](episode-04/) | Instructions v3 (events), AF3 *Escalate critical ticket*, AF4 *Overdue tickets digest*, and every event trigger with its payload instructions |
| [`episode-05/`](episode-05/) | Instructions v4 (errors), AF1 v2 with Try and Catch, AF3 v2 with *Request for information*, and the topic *Report an emergency* with its Adaptive Card |
| [`episode-06/`](episode-06/) | The practice run: an original scenario (Contoso Fleet Desk) with its brief and documents, and a reference build with a self-check. Read the brief first and build before you look at the reference |

## Set up

The script uses the Python standard library only (Python 3.10 or later).

```
export DATAVERSE_URL=https://<your environment>.crm.dynamics.com
export DATAVERSE_ACCESS_TOKEN=$(az account get-access-token --resource $DATAVERSE_URL --query accessToken -o tsv)
export SHAREPOINT_HOST=<your tenant>.sharepoint.com
export SHAREPOINT_SITE=/sites/<your site>
export GRAPH_ACCESS_TOKEN=$(az account get-access-token --resource https://graph.microsoft.com --query accessToken -o tsv)

python asauto_lab.py apply maintenance --dry-run
python asauto_lab.py check maintenance
```

Create the solution *AS Autonomous Lab* (unique name `ASAutonomousLab`) with your publisher in the maker portal first; the script adds the table to it. The SharePoint library takes `.docx` files: save the Markdown documents of `episode-02/knowledge` as Word documents (for example with Word or pandoc) and pass the folder with `--docs`. The script expects a publisher with the prefix `cpr` (Contoso Facilities Group); with another prefix, change `PUBLISHER_PREFIX` at the top of the script. Choice values depend on your publisher's prefix: use the values `check` prints.

The script never prints a URL, a GUID or an e-mail address. `teardown` deletes only what the series created.

The lab data is fictional (Contoso). Code is provided as shown in the episodes, under the licence at the root of this repository.
