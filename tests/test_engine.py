from decimal import Decimal
import pytest
from doc_extractor.engine import extract_invoice

GOOD = '{"vendor_name": "Acme", "line_items": [{"description": "x", "amount": "10"}], "total": "10"}'
BAD = '{"vendor_name": "Acme"}'  # missing required line_items and total -> ValidationError


def test_succeeds_on_first_try():
    bill = extract_invoice("any text", call_model=lambda messages: GOOD)
    assert bill.vendor_name == "Acme"
    assert bill.total == Decimal("10")


def test_self_corrects_on_retry():
    calls = {"n": 0}

    def fake(messages):
        calls["n"] += 1
        return BAD if calls["n"] == 1 else GOOD   # bad first, good second

    bill = extract_invoice("any text", call_model=fake)
    assert calls["n"] == 2            # it DID retry once
    assert bill.vendor_name == "Acme"


def test_raises_after_max_attempts():
    def always_bad(messages):
        return BAD

    with pytest.raises(RuntimeError):   # never fixes -> fails loudly
        extract_invoice("any text", call_model=always_bad)
