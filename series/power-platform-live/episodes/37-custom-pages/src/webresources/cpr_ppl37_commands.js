/*
 * PPL-37 Custom pages in model-driven apps: command scripts for PPL37 Request Desk.
 * Web resource cpr_/ppl37/commands.js (JavaScript) in your solution, publisher Contoso Facilities Group (cpr).
 *
 * Two modern commands on the Purchase request main form call these functions with the parameter PrimaryControl
 * (the form context), as the command designer's Run JavaScript action passes it:
 *   Quick approve  -> Cpr.Ppl37.openQuickApprove   (custom page as a centered dialog, Xrm.Navigation.navigateTo)
 *   Budget         -> Cpr.Ppl37.openBudgetPane     (custom page in an app side pane, Xrm.App.sidePanes)
 *
 * Learn: "Navigate to a custom page by using client API" and "Create side panes in model-driven apps".
 * The page names are the logical Name of each page in the solution (Solutions > your solution > Pages > Name column):
 * the platform adds a random suffix, so copy them from the solution after the pages exist.
 */
var Cpr = (typeof window !== "undefined" && window.Cpr) || {};
Cpr.Ppl37 = (function () {
  "use strict";

  var PAGES = {
    quickApprove: "cpr_ppl37quickapprove_xxxxx",
    budgetPane: "cpr_ppl37budgetpane_xxxxx"
  };
  var BUDGET_PANE_ID = "ppl37budget";
  var GUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;

  // Form ids come back as "{00AA...}". Learn: the recordId passed to a custom page must be a GUID.
  function cleanId(id) {
    var value = String(id || "").replace(/[{}]/g, "").toLowerCase();
    if (!GUID.test(value)) {
      throw new Error("Not a record id: '" + id + "'");
    }
    return value;
  }

  // A record that was never saved has no id, and unsaved edits would not be visible to the page (it reads Dataverse).
  function savedRecord(formContext) {
    var entity = formContext.data.entity;
    var id = entity.getId();
    if (!id) {
      return { ok: false, message: "Save the request first: a new record has no id yet." };
    }
    if (entity.getIsDirty()) {
      return { ok: false, message: "Save your changes first: the page reads the saved record." };
    }
    return { ok: true, entityName: entity.getEntityName(), recordId: cleanId(id) };
  }

  function quickApproveNavigation(record) {
    return {
      pageInput: {
        pageType: "custom",
        name: PAGES.quickApprove,
        entityName: record.entityName,
        recordId: record.recordId
      },
      navigationOptions: {
        target: 2,                              // dialog
        position: 1,                            // centered
        width: { value: 50, unit: "%" },
        height: { value: 60, unit: "%" },
        title: "Quick approve"
      }
    };
  }

  function budgetPaneOptions() {
    // Learn: pages in a side pane must fit the 300 pixel minimum width.
    return { title: "Budget", paneId: BUDGET_PANE_ID, canClose: true, width: 360 };
  }

  function budgetPaneInput(record) {
    return { pageType: "custom", name: PAGES.budgetPane, entityName: record.entityName, recordId: record.recordId };
  }

  function alertUser(message) {
    return Xrm.Navigation.openAlertDialog({ text: message });
  }

  // Command: Quick approve. Opens the dialog; when it closes, the form refreshes to show the new status.
  function openQuickApprove(primaryControl) {
    var formContext = primaryControl;
    var record = savedRecord(formContext);
    if (!record.ok) {
      return alertUser(record.message);
    }
    var nav = quickApproveNavigation(record);
    return Xrm.Navigation.navigateTo(nav.pageInput, nav.navigationOptions)
      .then(function () { return formContext.data.refresh(false); })
      .catch(function (error) { return alertUser("Quick approve did not open: " + error.message); });
  }

  // Command: Budget. One pane, reused: a second click on another request navigates the same pane again,
  // because an open pane does not follow the form by itself.
  function openBudgetPane(primaryControl) {
    var record = savedRecord(primaryControl);
    if (!record.ok) {
      return alertUser(record.message);
    }
    var existing = Xrm.App.sidePanes.getPane(BUDGET_PANE_ID);
    var ready = existing ? Promise.resolve(existing) : Xrm.App.sidePanes.createPane(budgetPaneOptions());
    return ready.then(function (pane) {
      Xrm.App.sidePanes.state = 1;            // expanded
      return pane.navigate(budgetPaneInput(record));
    });
  }

  return {
    PAGES: PAGES,
    BUDGET_PANE_ID: BUDGET_PANE_ID,
    cleanId: cleanId,
    savedRecord: savedRecord,
    quickApproveNavigation: quickApproveNavigation,
    budgetPaneOptions: budgetPaneOptions,
    budgetPaneInput: budgetPaneInput,
    openQuickApprove: openQuickApprove,
    openBudgetPane: openBudgetPane
  };
})();

if (typeof module !== "undefined" && module.exports) {
  module.exports = Cpr.Ppl37;
}
