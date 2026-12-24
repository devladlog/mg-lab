# Ledgers, Currencies, Calendars and Allocations

MB-310 Exam Prep, episode 3 of 17. These are the six skill lines of the sub-group *configure ledgers and currencies*, which the study guide's change log marks as a major change. In Contoso Facilities Portugal (CFPT), the company from episode 2, you set up exchange rate types and rates, the revaluation accounts and a currency revaluation posting profile, and a US dollar reporting currency. You also create a fiscal calendar with module access per period, use posting layers and process a ledger allocation rule. Then CFPT posts its first vouchers.

- **Series plan, episode list and coverage table:** [MB-310 Exam Prep](../../)
- **Official study guide:** https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-310

## Goal

Know where each of the three amounts on a voucher comes from (transaction, accounting and reporting currency), and where exchange differences land. Close a period for one module without closing it for everyone. Keep a management adjustment out of the statutory books, and spread a shared cost across sites with a rule.

## Prerequisites

- Your Dynamics 365 Finance trial environment and the company **CFPT** from [episode 2](../02-chart-of-accounts-financial-dimensions/): the chart CF-COA (with 230100, 610100, 630100, 650100 and 801100 to 801400), the dimensions CFSite, Department and Cost center, the alias RENT-LIS and a journal name for general journals (for example CFGEN). Nothing may be posted in CFPT yet.
- The ledger page needs an exchange rate type and a fiscal calendar before it saves. The episode assumes the exchange rate type **CF-DAILY** and a temporary fiscal calendar on CFPT's ledger. If you don't have them, create CF-DAILY under **General ledger** > **Currencies** > **Exchange rate types** and pick any existing calendar for now: task 8 replaces it before anything is posted.
- System administrator in the environment.

All rates and amounts below are illustrative numbers for the lab, not market rates.

## Tasks

1. **Exchange rate types.** On **Exchange rate types**, CF-DAILY is already there. Add **CF-BUDGET**. A type is a named table of rates, and it's shared: many companies can use it.
2. **Rates.** On **Currency exchange rates**, for CF-DAILY add the currency pair EUR to USD with three rates: 1.0850 from 1 December 2026, 1.0920 from 31 December 2026 and 1.1000 from 31 January 2027. A rate applies from its start date until the next one starts. For CF-BUDGET, add one rate: 1.1000 from 1 January 2027.
3. **Import (read only).** Open **Import currency exchange rates** and read the options without running it: a provider (Learn lists OANDA and the European Central Bank, among others), as of today or a date range, create missing currency pairs, override existing rates, skip national holidays, and the central bank's rate from the previous working day. In production it runs as a batch job.
4. **Revaluation accounts.** On CFPT's **Ledger** page, fill the **Accounts for currency revaluation** FastTab: realized gain 801300, realized loss 801400, unrealized gain 801100, unrealized loss 801200. Then open main account 230100 *Accrued expenses* and turn on **Foreign currency revaluation**: Learn says the general ledger revalues only main accounts marked for it. Balance sheet accounts are revalued on the balance from the start of the fiscal year; profit and loss accounts only on the date interval.
5. **A currency revaluation posting profile.** Create a profile (for example **CF-REVAL**). It has a tab per module: General ledger, Accounts payable, Accounts receivable and Bank. Each line combines a currency code (*All* or one currency) with an account code (*All*, *Group* or *Table*). For the general ledger, a group is a main account category and a table is one ledger account. For receivables and payables, they're customer or vendor groups and single accounts. Add one line per tab with currency *All*, account code *All* and the 801xxx accounts. Unrealized gain and loss exist on every tab, realized gain and loss only on the payables and receivables tabs.
6. **The reporting currency.** Back on CFPT's **Ledger** page: the accounting currency stays EUR with the exchange rate type CF-DAILY. Set the reporting currency to **USD**, also with CF-DAILY, and the budget exchange rate type to **CF-BUDGET**. Do this before the first posting: adding or changing a currency after transactions exist is a support scenario of its own on Learn.
7. **A fiscal calendar.** On **Fiscal calendars**, select **New**: **CF-FY**, a calendar year starting 1 January 2026 with monthly periods. The new year builds twelve operating periods, plus an opening and a closing period. Add the year 2027, which copies the structure. In the list, the closing period has the same dates as December.
8. **The ledger calendar.** On CFPT's **Ledger** page, replace the temporary calendar with **CF-FY**. Nothing is posted, so there's nothing to recalculate. Open **Ledger calendar**: every period has a status and, next to it, access per module (General ledger, Bank, Customer, Vendor, Inventory, Fixed assets and more).
9. **The gotcha, live.** On **Ledger calendars**, choose CF-FY and period 11 of 2026 (November), tick CFPT and update the module access: General ledger, **None**. The period is still open. Create a general journal dated 30 November 2026 with one line of 100.00 EUR on 610100 (department FAC, site LIS) against 230100, and post it: it's refused, because the ledger module has no access in that period. Delete the journal. CFPT starts trading in December 2026, so put periods 1 to 11 of 2026 **On hold**, which you can undo, not *Permanently closed*, which you can't.
10. **First postings, two currencies.** In a general journal, enter two vouchers dated 15 December 2026, both against 230100 *Accrued expenses*:
    - **2,000.00 USD** of maintenance by a US contractor on 610100, department FAC, site LIS (the cost center fills in from the department). On the line's **General** tab, look at both rates: the accounting currency rate and the reporting currency rate. Learn notes you can override the reporting rate on a journal line.
    - **12,000.00 EUR** of shared building services on 650100 *Shared facilities cost*, department FAC, site LIS.

    Validate and post.
11. **An Operations layer journal.** Create the journal name **CF-OPS** (*Management adjustments*) with the posting layer **Operations**. Journal names are episode 4; today only the layer matters. In a CF-OPS journal, enter one line dated 31 December 2026: 1,500.00 EUR of imputed rent for the Lisbon headquarters on the alias RENT-LIS, against 230100. Post it.
12. **Trial balances per layer.** Open the trial balance list page for December 2026. In the **Current** layer, rent has no balance: the statutory picture. Switch to **Operations**: the imputed rent of 1,500.00 EUR appears, with the accrual on the other side. Select both layers for the management view. The US dollar reporting currency columns appear next to the euro ones.
13. **An allocation journal name.** Create the journal name **CF-ALLOC** with the journal type **Allocation**.
14. **A ledger allocation rule.** Create **CF-SHARED**. It has four parts:
    - General: method **Fixed percentage**, journal name CF-ALLOC.
    - Source: data source **Ledger**, so the rule reads actual balances, with the criteria main account 650100 and CFSite LIS.
    - Destination: the same account, **60% LIS and 40% OPO**, keeping the department and the cost center from the source.
    - Offset: the source itself, so Lisbon's original balance is credited in full.

    Allocations work on the transaction currency amount, so exchange gain and loss entries, which have no transaction amount, are never allocated.
15. **Process the allocation.** Run **Process allocation request** for CF-SHARED with the as-of date 31 December 2026 (it decides which ledger balances count). Set *Zero source* to **Stop**, so an empty source raises a message instead of an empty journal, and choose **Proposal only**. On **Allocation journals**, review the proposal: 12,000.00 EUR credited to LIS, 7,200.00 EUR debited back to LIS and 4,800.00 EUR to OPO. Post it. In a real close this request runs as a periodic task, in batch.
16. **Read the vouchers.** In **Voucher transactions**, open the dollar accrual: 2,000.00 USD in the transaction currency, about 1,843 EUR in the accounting currency at 1.0850, and exactly 2,000.00 USD in the reporting currency. Dual currency translates both amounts from the transaction currency, and dollars to dollars needs no rate. The December trial balance by site shows the shared building services split 7,200.00 EUR for LIS and 4,800.00 EUR for OPO.

## Checks

- CFPT's ledger shows EUR with CF-DAILY, USD with CF-DAILY, the budget type CF-BUDGET, the calendar CF-FY and the four revaluation accounts.
- The 30 November journal was refused although period 11 was open.
- Periods 1 to 11 of 2026 are *On hold* and December is *Open*.
- The imputed rent appears only in the Operations layer.
- The posted allocation journal moved 4,800.00 EUR of shared facilities cost from LIS to OPO.
- Quick check:
  - A period is open, but one team can't post. What do you check first? The module access of that period in the ledger calendar.
  - A Canadian dollar invoice in CFPT: which rates do you need? CAD to EUR and CAD to USD, because both amounts are translated from the transaction currency.
  - Which status can never be reopened? *Permanently closed*: it takes no adjustments, so Learn says to wait until audits are complete.

## Decision tables

### Where revaluation differences land

| Setup | Effect |
|---|---|
| No posting profile | Every revaluation posts to the four accounts on the ledger page |
| Currency revaluation accounts | Different accounts per currency |
| Currency revaluation posting profile | Per module (GL, AP, AR, Bank), per currency (*All* or one) and per account (*All*, *Group*, *Table*) |
| Two lines could apply | The lowest level of defaulting decides whether the currency or the account wins |

Realized gains and losses come from completed transactions, such as an invoice settled by a payment, and exist only for receivables and payables. Unrealized gains and losses come from revaluing items that are still open. Receivables and payables revaluation also asks which posting profile to use, the transaction's own or one you select (episodes 8 and 12).

### Three currencies on every entry

| Amount | Comes from |
|---|---|
| Transaction currency | The document or journal line |
| Accounting currency | Translated from the transaction currency with the ledger's accounting rate type |
| Reporting currency | Also translated from the transaction currency, with the reporting rate type (or the accounting one if blank) |

Learn calls this dual currency: the reporting currency works as a second accounting currency, and you can't turn that off. To correct the reporting amounts alone, the reporting currency adjustment journal posts only reporting currency amounts, only to ledger accounts, and never intercompany.

### Period status and module access

| Setting | Values | Remember |
|---|---|---|
| Period status | Open, On hold, Permanently closed | On hold blocks posting and can be reopened; permanently closed never reopens |
| Module access per period | All, None, a user group | An open period with *None* takes no postings from that module |

Learn's scenario for user groups: at the start of a month, one group finishes posting in the previous period while everyone else works in the new one.

### Posting layers

| Layer | Who posts there |
|---|---|
| Current | Documents (invoices, orders) post only here: the statutory books |
| Operations, Tax, seven custom layers | Journals whose journal name carries the layer |

Each legal entity has one ledger with up to ten posting layers. Reports and inquiries read one layer or several combined.

### Three ways to allocate

| Way | How |
|---|---|
| Manual | Split on accounting distributions, or a default template such as CF-SITES from episode 2 |
| Automatic | Allocation terms on a main account, whenever a posting meets the source criteria |
| Periodic | Ledger allocation rules processed through allocation journals |

A rule's method is *Basis* (actual ledger balances, such as each department's sales), *Fixed percentage*, *Fixed weight* or *Equally*.

## Microsoft Learn pages used

- [MB-310 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-310)
- Ledger and currencies: [configure the ledger](https://learn.microsoft.com/dynamics365/finance/general-ledger/configure-ledger) · [dual currency](https://learn.microsoft.com/dynamics365/finance/general-ledger/dual-currency) · [import exchange rates](https://learn.microsoft.com/dynamics365/finance/general-ledger/import-currency-exchange-rates) · [currency revaluation posting profile](https://learn.microsoft.com/dynamics365/finance/general-ledger/currency-revalue-posting-profile) · [foreign currency revaluation for the general ledger](https://learn.microsoft.com/dynamics365/finance/general-ledger/foreign-currency-revaluation-general-ledger) · [revaluation for payables and receivables](https://learn.microsoft.com/dynamics365/finance/cash-bank-management/foreign-currency-revaluation-accounts-payable-accounts-receivable) · [reporting currency in financial reporting](https://learn.microsoft.com/dynamics365/finance/dev-itpro/financial-reporting-currency-capability)
- Calendars: [fiscal calendars, years and periods](https://learn.microsoft.com/dynamics365/finance/budgeting/fiscal-calendars-fiscal-years-periods) · [mass financial period close](https://learn.microsoft.com/dynamics365/finance/general-ledger/tasks/mass-financial-period-close)
- Layers and allocations: [ledger and subledger](https://learn.microsoft.com/dynamics365/finance/general-ledger/ledger-subledger) · [posting layers](https://learn.microsoft.com/dynamics365/finance/fixed-assets/post-fixed-asset-transactions-posting-layers) · [ledger allocation rules](https://learn.microsoft.com/dynamics365/finance/general-ledger/ledger-allocation-rules) · [process a ledger allocation journal](https://learn.microsoft.com/dynamics365/finance/general-ledger/tasks/process-ledger-allocation-journal) · [process allocations](https://learn.microsoft.com/dynamics365/finance/general-ledger/process-allocations) · [journal types](https://learn.microsoft.com/dynamics365/finance/general-ledger/ledger-journal-types)

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
