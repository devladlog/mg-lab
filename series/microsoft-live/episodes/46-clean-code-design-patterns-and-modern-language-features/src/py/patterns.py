"""The same patterns in Python: a Protocol for the strategy, a dict as the factory, callables as observers."""
from __future__ import annotations

from collections.abc import Callable
from typing import Protocol


class DiscountPolicy(Protocol):
    def __call__(self, subtotal: float) -> float: ...


POLICIES: dict[str, DiscountPolicy] = {
    "standard": lambda s: 0.0,
    "silver": lambda s: s * 0.05 if s > 1000 else 0.0,
    "gold": lambda s: s * (0.15 if s > 1000 else 0.10),
    "staff": lambda s: s * 0.30,
}


def discount_for(tier: str) -> DiscountPolicy:
    try:
        return POLICIES[tier]
    except KeyError:
        raise ValueError(f"unknown tier {tier!r}") from None


class InvoiceEvents:
    def __init__(self) -> None:
        self._listeners: list[Callable[[str, float], None]] = []

    def subscribe(self, listener: Callable[[str, float], None]) -> Callable[[], None]:
        self._listeners.append(listener)
        return lambda: self._listeners.remove(listener)

    def publish(self, tier: str, total: float) -> None:
        for listener in list(self._listeners):
            listener(tier, total)


if __name__ == "__main__":
    for tier in POLICIES:
        print(f"{tier:<9} 800 -> {discount_for(tier)(800):.2f}  1200 -> {discount_for(tier)(1200):.2f}")
