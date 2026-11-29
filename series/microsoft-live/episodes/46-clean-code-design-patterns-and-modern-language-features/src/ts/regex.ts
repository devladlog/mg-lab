// Order references in TypeScript: named groups; a pattern built from commented parts, since JS has no verbose flag.
const ORDER_REF = new RegExp(
  [
    String.raw`^(?<prefix>CNT|FAB)`, // company code
    String.raw`-(?<year>20\d{2})`, //   four-digit year
    String.raw`-(?<number>\d{6})$`, //  six-digit order number
  ].join(""),
);

export function parseOrderRef(text: string) {
  const g = ORDER_REF.exec(text)?.groups;
  return g ? { prefix: g.prefix, year: Number(g.year), number: Number(g.number) } : undefined;
}

if (import.meta.filename === process.argv[1]) {
  for (const t of ["CNT-2026-000123", "FAB-2025-004711", "CNT-26-000123"]) {
    console.log(t.padEnd(16), JSON.stringify(parseOrderRef(t) ?? "not an order reference"));
  }
}
