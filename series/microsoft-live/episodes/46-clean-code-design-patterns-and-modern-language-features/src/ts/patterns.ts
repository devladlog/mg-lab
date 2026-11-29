// The same three patterns in TypeScript: strategy as functions, a factory as a lookup, observer as listeners.
export type Tier = "standard" | "silver" | "gold" | "staff";
export type DiscountPolicy = (subtotal: number) => number;

const policies: Record<Tier, DiscountPolicy> = {
  standard: () => 0,
  silver: (s) => (s > 1000 ? s * 0.05 : 0),
  gold: (s) => s * (s > 1000 ? 0.15 : 0.1),
  staff: (s) => s * 0.3,
};

export function discountFor(tier: Tier): DiscountPolicy {
  return policies[tier]; // the factory: one table, checked by the compiler for every tier
}

export interface Issued {
  tier: Tier;
  total: number;
}
type Listener = (e: Issued) => void;

export class InvoiceEvents {
  readonly #listeners = new Set<Listener>();

  subscribe(listener: Listener): () => void {
    this.#listeners.add(listener);
    return () => this.#listeners.delete(listener); // unsubscribe: avoids the classic observer leak
  }

  publish(e: Issued): void {
    for (const l of this.#listeners) l(e);
  }
}

if (import.meta.filename === process.argv[1]) {
  for (const tier of ["standard", "silver", "gold", "staff"] as const) {
    console.log(tier.padEnd(9), "800 ->", discountFor(tier)(800).toFixed(2), " 1200 ->", discountFor(tier)(1200).toFixed(2));
  }
  const events = new InvoiceEvents();
  const review: string[] = [];
  const stop = events.subscribe((e) => e.total > 5000 && review.push(`review: ${e.tier} ${e.total.toFixed(2)}`));
  events.publish({ tier: "gold", total: 6222 });
  stop();
  events.publish({ tier: "gold", total: 9000 });
  console.log(review.join(" | "), "(second event after unsubscribe: ignored)");
}
