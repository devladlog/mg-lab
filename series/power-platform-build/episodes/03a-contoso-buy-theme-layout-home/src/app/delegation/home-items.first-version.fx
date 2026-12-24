// galRequests.Items as typed during the part 3A demo. Search() is not delegable to Dataverse, so the gallery only ever
// searched the first 500 rows (the data row limit). Part 3B opens by proving that and replacing it with the delegable
// Filter + StartsWith pattern now in Src/HomeScreen.pa.yaml (see App.Formulas TabStatuses).
=SortByColumns(
    Search(
        Switch(tabStatus.Selected.Value,
            "Open", Filter(MyRequests, cpr_status in OpenStatuses),
            "Approved", Filter(MyRequests, cpr_status in ApprovedStatuses),
            "Done", Filter(MyRequests, cpr_status in DoneStatuses),
            MyRequests),
        txtSearch.Text, cpr_requestnumber, cpr_title),
    "createdon", SortOrder.Descending)
