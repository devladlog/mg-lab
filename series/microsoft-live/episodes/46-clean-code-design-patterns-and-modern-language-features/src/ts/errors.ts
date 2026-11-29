// Exceptions for bugs, results for expected failures, in TypeScript.
export type Result<T> = { ok: true; value: T } | { ok: false; error: string };

export function parseAmount(text: string): Result<number> {
  const n = Number(text);
  return Number.isFinite(n) && n >= 0 && text.trim() !== ""
    ? { ok: true, value: n }
    : { ok: false, error: `not an amount: '${text}'` };
}

export class NotifierError extends Error {
  override name = "NotifierError";
}

export function notify(invoiceId: string): never {
  throw new NotifierError(`could not notify ${invoiceId}`, { cause: new Error("smtp relay did not answer in 5 s") });
}

if (import.meta.filename === process.argv[1]) {
  for (const t of ["12.50", "n/a", "-3"]) {
    const r = parseAmount(t);
    console.log(t.padEnd(6), r.ok ? `ok ${r.value}` : r.error);
  }
  try {
    notify("INV-2042");
  } catch (e) {
    if (e instanceof NotifierError) console.log(JSON.stringify({ level: "error", msg: e.message, cause: String(e.cause) }));
  }
}
