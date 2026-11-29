import re

import pytest

from errors_logging import NotifierError, notify, validate_all
from patterns import InvoiceEvents, discount_for
from regex_verbose import ATOMIC, EVIL, parse


def test_strategies_and_factory():
    assert discount_for("gold")(1200) == pytest.approx(180)
    assert discount_for("silver")(800) == 0
    with pytest.raises(ValueError, match="unknown tier"):
        discount_for("platinum")


def test_observer_unsubscribe():
    events, seen = InvoiceEvents(), []
    stop = events.subscribe(lambda tier, total: seen.append(total))
    events.publish("gold", 1)
    stop()
    events.publish("gold", 2)
    assert seen == [1]


def test_exception_chain_and_notes():
    with pytest.raises(NotifierError) as e:
        notify("INV-2042")
    assert isinstance(e.value.__cause__, TimeoutError)
    assert "only the e-mail is missing" in e.value.__notes__[0]


def test_exception_group_collects_every_problem():
    with pytest.raises(ExceptionGroup) as e:
        validate_all([{"amount": 1}, {}, {"id": 3}])
    assert len(e.value.exceptions) == 2


def test_order_refs_and_atomic_group():
    assert parse("CNT-2026-000123") == {"prefix": "CNT", "year": "2026", "number": "000123"}
    assert parse("CNT-26-000123") is None
    assert re.match(ATOMIC, "7" * 5000 + "!") is None          # instant
    assert re.match(EVIL, "7" * 12 + "!") is None              # small input: still fine
