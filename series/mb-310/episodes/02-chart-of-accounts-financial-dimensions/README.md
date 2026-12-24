# Chart of Accounts and Financial Dimensions

MB-310 Exam Prep, episode 2 of 17. These are the seven skill lines of the first sub-group: design and configure the chart of accounts and financial dimensions. The episode builds a company from zero, Contoso Facilities Portugal (CFPT). It sets up the shared chart CF-COA, financial dimensions and operating units, two account structures and an advanced rule, legal entity overrides, financial tags, a derived dimension and a default template. Everything is validated in a journal, and nothing is posted.

- **Series plan, episode list and coverage table:** [MB-310 Exam Prep](../../)
- **Official study guide:** https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-310

## What is here

| Path | What |
|---|---|
| `src/data/cf-coa-main-accounts.csv` | The 33 main accounts of CF-COA, for a Data management import (entity *Main account*). See [src/data/README.md](src/data/README.md) |

## Goal

Design a chart of accounts and dimensions that report cleanly, decide what's valid with account structures and rules, and keep company exceptions local with overrides.

## Prerequisites

- A Dynamics 365 Finance trial environment (episode 1), and System administrator in it.
- For dimension activation, the environment must be in maintenance mode. In a Power Platform environment that's *administration mode*, which an admin turns on for a few minutes.

## Tasks

1. **Legal entity.** Create **CFPT**, Contoso Facilities Portugal, with country Portugal. The country of the primary address controls localization, and you can't change it in the application once financial transactions are posted. Leave consolidation and elimination off. Add a fictional address.
2. **Chart of accounts.** Create **CF-COA** and its first account yourself, in the form: 610100 *Facilities maintenance*, type Expense. Then import the other accounts from `src/data/cf-coa-main-accounts.csv` with Data management (entity *Main account*).
3. **One account in detail.** Open 630100 *Rent*. Read its type and normal balance, the legal entity overrides tab, and financial reporting: weighted average for P&L, current for balance sheet, often historical for equity.
4. **Category.** Create the main account category **CFFACILITY** (facilities operating expenses, type Expense) and link the six facility expense accounts. Default categories can be renamed but never deleted.
5. **Custom dimensions.** Create **CFSite** with a three-letter format mask and the values LIS, OPO and FAR. Create **TradingPartner** with the values CFPT, USMF and DEMF.
6. **Operating units.** Create the departments FAC, FIN and OPS and the cost centers CC100, CC200 and CC300. The entity-backed dimensions Department and Cost center take their values from them.
7. **Activate.** In maintenance or administration mode, choose *Activate all*: both custom dimensions become active.
8. **Account structures.**
   - **CF BS**: main account first, allowed values 100000 through 399999, and no other segment.
   - **CF PL**: main account 400000 through 999999, plus Department and Cost center, each allowing every value and blank.
   Activate both. *Validate* is limited; the full overlap check runs at activation.
9. **Advanced rule.** Create the rule structure **CF Site** with the CFSite segment, required (no blank), and activate it. Put CF PL back in draft and add the rule **CFSITE**: where the main account is between 610000 and 659999, add CF Site. Activate CF PL again.
10. **Ledger.** In CFPT, choose CF-COA and add CF BS and CF PL to the ledger page. The structures must be active and must not overlap.
11. **Alias and balance control.** Create the alias **RENT-LIS**: CF PL, CFPT, 630100-FAC-CC100-LIS, and choose its initial focus. Add 110190 *Petty cash Lisbon* as a balance control account.
12. **Overrides.** For CFPT only:
    - Suspend the value FAR.
    - Suspend the account 401400 *Facilities consulting*.
    - Give 690100 *Bank charges* the department FIN as a fixed default dimension.
13. **Financial tags.** Turn on the feature. Define the tag delimiter first (a vertical bar): it can't be changed afterwards. Then create the tags **WorkOrder** and **SupplierReference** (text) for CFPT, and activate them.
14. **Derived dimension.** Department drives Cost center: FAC → CC100, FIN → CC200, OPS → CC300. Leave *prevent changes* and *replace existing values* off.
15. **Default template.** Create **CF-SITES**: 60% LIS and 40% OPO, adding up to 100%. Leave out FAR, which is suspended.
16. **Validate, don't post.** Create a journal name (for example **CFGEN**, with a voucher series; journal names are episode 4). Enter five lines and validate them:
    - A facility cost with a site: the cost center fills in from the department.
    - The same cost without a site: the rule refuses it.
    - A cost on FAR: suspended.
    - A line on 401400: suspended in CFPT.
    - A line that uses the alias, with a work order in the tag.
    Then delete the journal.

## Checks

- On line 1 the cost center is derived, and the rule refuses line 2.
- FAR and 401400 are blocked in CFPT only, and the alias fills four segments at once.
- The gotcha: account structure criteria compare as **strings**, not numbers. A seven-digit 1000000 falls inside 100000..399999. Keep one length, or use leading zeros.
- Tags vs dimensions:
  - Dimensions are for reporting, are validated, and can't change after posting. Never use one for document numbers.
  - Tags are light references, editable after posting, with up to 20 per legal entity.

## Microsoft Learn pages used

- [MB-310 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-310)
- Chart of accounts: [plan the chart of accounts](https://learn.microsoft.com/dynamics365/finance/general-ledger/plan-chart-of-accounts) · [create a main account](https://learn.microsoft.com/dynamics365/finance/general-ledger/tasks/create-main-account) · [main account types](https://learn.microsoft.com/dynamics365/finance/general-ledger/main-account-types) · [main account categories](https://learn.microsoft.com/dynamics365/finance/general-ledger/tasks/set-up-main-account-categories) · [ledger account alias](https://learn.microsoft.com/dynamics365/finance/general-ledger/tasks/set-up-ledger-account-alias) · [balance control accounts](https://learn.microsoft.com/training/modules/general-ledger-daily-procedures-dyn365-finance/2-balance-control-accounts) · [configure the ledger](https://learn.microsoft.com/dynamics365/finance/general-ledger/configure-ledger)
- Structures: [configure account structures](https://learn.microsoft.com/dynamics365/finance/general-ledger/configure-account-structures) · [advanced rule structures](https://learn.microsoft.com/dynamics365/finance/general-ledger/tasks/create-assign-advanced-rule-structures) · [advanced rules for journals](https://learn.microsoft.com/dynamics365/finance/general-ledger/tasks/create-advanced-rules-journals)
- Dimensions: [financial dimensions](https://learn.microsoft.com/dynamics365/finance/general-ledger/financial-dimensions) · [define financial dimensions](https://learn.microsoft.com/dynamics365/finance/general-ledger/tasks/define-financial-dimensions) · [activate dimensions](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/financial/activate-financial-dimensions) · [maintenance mode](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/sysadmin/maintenance-mode) · [derived dimensions](https://learn.microsoft.com/dynamics365/finance/general-ledger/derived-dimensions) · [default templates](https://learn.microsoft.com/dynamics365/finance/general-ledger/tasks/maintain-financial-dimension-default-templates) · [default dimensions](https://learn.microsoft.com/dynamics365/finance/general-ledger/default-dimensions)
- Tags: [financial tags](https://learn.microsoft.com/dynamics365/finance/general-ledger/financial-tag) · [tags vs dimensions](https://learn.microsoft.com/dynamics365/finance/general-ledger/financial-tag-financial-dimension)
- Organization: [create a legal entity](https://learn.microsoft.com/dynamics365/fin-ops-core/fin-ops/organization-administration/tasks/create-legal-entity) · [create an operating unit](https://learn.microsoft.com/dynamics365/fin-ops-core/fin-ops/organization-administration/tasks/create-operating-unit) · [channels and legal entities](https://learn.microsoft.com/dynamics365/commerce/channels-legal-entities)

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
