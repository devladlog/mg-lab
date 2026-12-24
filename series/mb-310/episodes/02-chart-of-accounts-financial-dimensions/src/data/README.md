# MB-310 episode 2 lab data (fictional, Contoso Facilities Portugal)

- `cf-coa-main-accounts.csv`: the 33 main accounts of the shared chart of accounts **CF-COA**. Create the chart and
  its first account (610100 Facilities maintenance) in the form, then import the rest with Data management, entity
  **Main account**. The columns use the entity's field names (ChartOfAccounts, MainAccountId, Name, MainAccountType).
  Check the mapping in the import project (*View map*) before you run it, and remove 610100 from the file if you
  already created it in the form.
- Ranges used by the account structures: balance sheet 100000..399999, profit and loss 400000..999999. Both are six
  digits, so string comparison and numeric order agree. Facility expenses that need a site: 610000..659999.
- No account number contains the segment delimiter (hyphen). All names are fictional.
