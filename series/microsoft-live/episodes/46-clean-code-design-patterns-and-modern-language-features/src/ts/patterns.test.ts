import { test } from "node:test";
import assert from "node:assert/strict";
import { discountFor, InvoiceEvents } from "./patterns.ts";
import { parseAmount } from "./errors.ts";
import { parseOrderRef } from "./regex.ts";

test("strategies", () => {
  assert.equal(discountFor("gold")(1200), 180);
  assert.equal(discountFor("silver")(800), 0);
  assert.equal(discountFor("staff")(1000), 300);
});

test("unsubscribe stops events", () => {
  const events = new InvoiceEvents();
  const seen: number[] = [];
  const stop = events.subscribe((e) => seen.push(e.total));
  events.publish({ tier: "gold", total: 1 });
  stop();
  events.publish({ tier: "gold", total: 2 });
  assert.deepEqual(seen, [1]);
});

test("results and order references", () => {
  assert.deepEqual(parseAmount("12.5"), { ok: true, value: 12.5 });
  assert.equal(parseAmount("n/a").ok, false);
  assert.equal(parseAmount("").ok, false);
  assert.deepEqual(parseOrderRef("CNT-2026-000123"), { prefix: "CNT", year: 2026, number: 123 });
  assert.equal(parseOrderRef("CNT-26-000123"), undefined);
});
