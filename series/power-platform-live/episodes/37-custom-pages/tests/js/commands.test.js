// PPL-37: node --test tests/js/commands.test.js   (Node built-in test runner, no tenant, no packages)
const test = require("node:test");
const assert = require("node:assert/strict");
const path = require("node:path");

const lib = require(path.join(__dirname, "..", "..", "src", "webresources", "cpr_ppl37_commands.js"));
const ID = "{00000000-0000-0000-0000-000000000000}";

function fakeForm({ id = ID, dirty = false } = {}) {
  const calls = { refresh: 0 };
  return {
    calls,
    data: {
      entity: { getId: () => id, getIsDirty: () => dirty, getEntityName: () => "cpr_purchaserequest" },
      refresh: () => { calls.refresh += 1; return Promise.resolve(); }
    }
  };
}

function fakeXrm({ existingPane = null, failNavigate = false } = {}) {
  const log = { navigateTo: [], alerts: [], created: [], paneNavigate: [] };
  const pane = { navigate: (input) => { log.paneNavigate.push(input); return Promise.resolve(); } };
  global.Xrm = {
    Navigation: {
      navigateTo: (input, options) => {
        log.navigateTo.push({ input, options });
        return failNavigate ? Promise.reject(new Error("page not found")) : Promise.resolve();
      },
      openAlertDialog: ({ text }) => { log.alerts.push(text); return Promise.resolve(); }
    },
    App: {
      sidePanes: {
        state: 0,
        getPane: () => existingPane,
        createPane: (options) => { log.created.push(options); return Promise.resolve(pane); }
      }
    }
  };
  return log;
}

test("cleanId strips braces and lower-cases a GUID", () => {
  assert.equal(lib.cleanId(ID), "00000000-0000-0000-0000-000000000000");
});

test("cleanId refuses anything that is not a GUID", () => {
  assert.throws(() => lib.cleanId("PR-00042"), /Not a record id/);
  assert.throws(() => lib.cleanId(""), /Not a record id/);
});

test("page names keep the publisher prefix", () => {
  for (const name of Object.values(lib.PAGES)) assert.match(name, /^cpr_[a-z0-9_]+$/);
});

test("quick approve opens a centered dialog with the record context", () => {
  const nav = lib.quickApproveNavigation({ entityName: "cpr_purchaserequest", recordId: "abc" });
  assert.deepEqual(nav.pageInput, {
    pageType: "custom", name: lib.PAGES.quickApprove, entityName: "cpr_purchaserequest", recordId: "abc"
  });
  assert.equal(nav.navigationOptions.target, 2);
  assert.equal(nav.navigationOptions.position, 1);
});

test("a new record shows an alert and opens nothing", async () => {
  const log = fakeXrm();
  await lib.openQuickApprove(fakeForm({ id: "" }));
  assert.equal(log.navigateTo.length, 0);
  assert.match(log.alerts[0], /Save the request first/);
});

test("unsaved changes show an alert and open nothing", async () => {
  const log = fakeXrm();
  await lib.openQuickApprove(fakeForm({ dirty: true }));
  assert.equal(log.navigateTo.length, 0);
  assert.match(log.alerts[0], /Save your changes first/);
});

test("closing the dialog refreshes the form", async () => {
  const log = fakeXrm();
  const form = fakeForm();
  await lib.openQuickApprove(form);
  assert.equal(log.navigateTo.length, 1);
  assert.equal(log.navigateTo[0].input.recordId, "00000000-0000-0000-0000-000000000000");
  assert.equal(form.calls.refresh, 1);
});

test("a page that does not open becomes an alert, not a silent failure", async () => {
  const log = fakeXrm({ failNavigate: true });
  await lib.openQuickApprove(fakeForm());
  assert.match(log.alerts[0], /did not open: page not found/);
});

test("budget pane is created once, at least 300 pixels wide", async () => {
  const log = fakeXrm();
  await lib.openBudgetPane(fakeForm());
  assert.equal(log.created.length, 1);
  assert.ok(log.created[0].width >= 300);
  assert.equal(log.paneNavigate[0].pageType, "custom");
  assert.equal(global.Xrm.App.sidePanes.state, 1);
});

test("an open budget pane is navigated again, not created twice", async () => {
  const existing = { navigate: (input) => { existing.last = input; return Promise.resolve(); } };
  const log = fakeXrm({ existingPane: existing });
  await lib.openBudgetPane(fakeForm());
  assert.equal(log.created.length, 0);
  assert.equal(existing.last.recordId, "00000000-0000-0000-0000-000000000000");
});
