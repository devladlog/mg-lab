// First attempt at the Open tab (typed on camera in take s18, then replaced): compare the status label as text.
// Studio underlines it and warns: Learn lists casting a column with Text() as not delegable to Dataverse,
// so only the first 500 rows (the data row limit) would ever be checked.
Filter(MyRequests,
    Text(cpr_status) in ["Draft", "Submitted", "Manager approval",
        "Finance approval", "Rejected"])
