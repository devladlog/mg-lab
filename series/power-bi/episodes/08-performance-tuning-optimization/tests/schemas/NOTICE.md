The JSON schemas under `fabric/` are copied unchanged from [microsoft/json-schemas](https://github.com/microsoft/json-schemas) (branch `main`, checked on 24 December 2026). Their paths and versions match the repository and the published URLs under `https://developer.microsoft.com/json-schemas/`:

| Schema | Version |
|---|---|
| `fabric/pbip/pbipProperties` | 1.0.0 |
| `fabric/item/report/definitionProperties` | 2.0.0 |
| `fabric/item/semanticModel/definitionProperties` | 1.0.0 |
| `fabric/item/report/definition/versionMetadata` | 1.0.0 |
| `fabric/item/report/definition/report` | 3.1.0 |
| `fabric/item/report/definition/pagesMetadata` | 1.1.0 |
| `fabric/item/report/definition/page` | 2.1.0 |
| `fabric/item/report/definition/visualContainer` | 2.4.0 |
| `fabric/item/report/definition/visualConfiguration` (`schema-embedded.json`) | 2.2.0 |
| `fabric/item/report/definition/filterConfiguration` (`schema-embedded.json`) | 1.2.0, 1.3.0 |
| `fabric/item/report/definition/semanticQuery` | 1.3.0, 1.4.0 |
| `fabric/item/report/definition/formattingObjectDefinitions` | 1.4.0, 1.5.0 |

MIT License, Copyright (c) Microsoft Corporation. The full text is in [`LICENSE-microsoft-json-schemas.txt`](LICENSE-microsoft-json-schemas.txt).

`fetch_schemas.py` (ours) downloads the same files again, with every schema they reference, so the tests run offline.
