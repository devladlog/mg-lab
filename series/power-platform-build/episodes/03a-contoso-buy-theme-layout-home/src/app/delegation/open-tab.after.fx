// The fix (take s19): compare the choice itself with `in` and a table of choice values. Learn lists `in` (membership)
// as delegable for choices, so Dataverse does the filtering on all 1,500 rows.
Filter(MyRequests, cpr_status in OpenStatuses)
