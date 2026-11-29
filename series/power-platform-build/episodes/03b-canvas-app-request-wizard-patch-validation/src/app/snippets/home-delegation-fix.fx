// Part 3A's home list, fixed at the start of part 3B (takes home-tabs, home-delegation). The canonical source is part 3A's
// src/app/Src/App.pa.yaml (TabStatuses) and src/app/Src/HomeScreen.pa.yaml (galRequests.Items); tests/python checks that
// every line here is still a line there.
TabStatuses = Switch(tabStatus.Selected.Value,
    "Open", OpenStatuses,
    "Approved", ApprovedStatuses,
    "Done", DoneStatuses,
    Table(OpenStatuses, ApprovedStatuses, DoneStatuses)
);
=SortByColumns(
    Filter(MyRequests,
        cpr_status in TabStatuses &&
        (StartsWith(cpr_requestnumber, txtSearch.Text) || StartsWith(cpr_title, txtSearch.Text))),
    "createdon", SortOrder.Descending)
