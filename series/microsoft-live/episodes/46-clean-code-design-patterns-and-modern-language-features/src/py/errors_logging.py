"""Errors and logging in Python: exceptions with context and notes, ExceptionGroup, and JSON logs with extra fields."""
from __future__ import annotations

import json
import logging


class JsonFormatter(logging.Formatter):
    FIELDS = ("invoice_id", "tier", "batch")

    def format(self, record: logging.LogRecord) -> str:
        entry = {"level": record.levelname, "logger": record.name, "msg": record.getMessage()}
        entry.update({k: getattr(record, k) for k in self.FIELDS if hasattr(record, k)})
        if record.exc_info and record.exc_info[1] is not None:
            err = record.exc_info[1]
            entry["error"] = f"{type(err).__name__}: {err}"
            if err.__cause__ is not None:
                entry["cause"] = f"{type(err.__cause__).__name__}: {err.__cause__}"
            entry["notes"] = getattr(err, "__notes__", [])
        return json.dumps(entry)


log = logging.getLogger("contoso.billing")


class NotifierError(Exception):
    pass


def notify(invoice_id: str) -> None:
    try:
        raise TimeoutError("smtp relay did not answer in 5 s")
    except TimeoutError as e:
        err = NotifierError(f"could not notify {invoice_id}")
        err.add_note("the invoice itself was issued; only the e-mail is missing")
        raise err from e


def validate_all(rows: list[dict[str, object]]) -> None:
    problems = [ValueError(f"row {i}: amount missing") for i, r in enumerate(rows) if "amount" not in r]
    if problems:
        raise ExceptionGroup("invalid batch", problems)


if __name__ == "__main__":
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logging.basicConfig(level=logging.INFO, handlers=[handler])
    log.info("invoice issued", extra={"invoice_id": "INV-2041", "tier": "gold", "batch": "B-1124"})
    try:
        notify("INV-2042")
    except NotifierError:
        log.exception("notifier failed", extra={"invoice_id": "INV-2042", "batch": "B-1124"})
    try:
        validate_all([{"amount": 1}, {}, {"id": 3}])
    except* ValueError as group:
        for e in group.exceptions:
            log.warning(str(e), extra={"batch": "B-1124"})
