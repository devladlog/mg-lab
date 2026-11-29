// Relabels the system column statecode ("Status") of every table that also has a custom column called "Status".
// Found in the lab (23 Nov 2026): with two columns labelled "Status" on Equipment, the canvas app of episode 2
// compiled without errors but the Equipment data source returned no rows in Power Apps Studio. After the system
// column was relabelled "Record status", the gallery showed the rows and 'Status (Equipment)'.Available kept working.
// Idempotent. Run after provision.ts:
//   DATAVERSE_URL=... DATAVERSE_TOKEN=... node provision/fix-status-label.ts
import * as model from "../model/equipmentDesk.ts";
import { DataverseClient, odataString, type FetchLike } from "./dataverse.ts";
import { label, logicalName } from "./metadata.ts";

export const SYSTEM_STATUS_LABEL = "Record status";

export async function fixStatusLabels(dv: DataverseClient, log: (s: string) => void = console.log): Promise<number> {
  let changed = 0;
  for (const table of model.tables) {
    if (!table.columns.some((c) => c.displayName === "Status")) continue;
    const t = logicalName(table.schemaName);
    const path = `EntityDefinitions(LogicalName=${odataString(t)})/Attributes(LogicalName='statecode')`;
    const attr = (await dv.request("GET", `${path}/Microsoft.Dynamics.CRM.StateAttributeMetadata?$select=LogicalName,SchemaName,DisplayName,MetadataId`)).body;
    if (attr?.DisplayName?.UserLocalizedLabel?.Label === SYSTEM_STATUS_LABEL) {
      log(`exists   ${t}.statecode label '${SYSTEM_STATUS_LABEL}'`);
      continue;
    }
    delete attr["@odata.context"];
    await dv.request("PUT", path, { ...attr, "@odata.type": "Microsoft.Dynamics.CRM.StateAttributeMetadata", AttributeType: "State", DisplayName: label(SYSTEM_STATUS_LABEL) }, { "MSCRM.MergeLabels": "true" });
    await dv.request("POST", "PublishXml", { ParameterXml: `<importexportxml><entities><entity>${t}</entity></entities></importexportxml>` });
    log(`updated  ${t}.statecode label '${SYSTEM_STATUS_LABEL}'`);
    changed++;
  }
  return changed;
}

if (process.argv[1]?.endsWith("fix-status-label.ts")) {
  const url = process.env.DATAVERSE_URL, token = process.env.DATAVERSE_TOKEN;
  if (!url || !token) throw new Error("Set DATAVERSE_URL and DATAVERSE_TOKEN");
  const dv = new DataverseClient(url, token, fetch as unknown as FetchLike);
  await fixStatusLabels(dv);
}
