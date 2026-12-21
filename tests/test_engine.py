from decimal import Decimal
import pytest
from pydantic import BaseModel
from doc_extractor.engine import complete_structured


# A tiny throwaway model, just to exercise the loop — nothing invoice-specific.
class _Thing(BaseModel):
    name: str
    total: Decimal


GOOD = '{"name": "Acme", "total": "10"}'
BAD = '{"name": "Acme"}'   # missing required "total" -> ValidationError

# One shared messages list. complete_structured must NOT mutate it (it rebinds
# with messages = messages + [...]), so reusing it across tests is safe.
MESSAGES = [
    {"role": "system", "content": "test"},
    {"role": "user", "content": "test"},
]


def test_succeeds_on_first_try():
    obj = complete_structured(MESSAGES, _Thing, call_model=lambda messages: GOOD)
    assert obj.name == "Acme"
    assert obj.total == Decimal("10")


def test_self_corrects_on_retry():
    calls = {"n": 0}

    def fake(messages):
        calls["n"] += 1
        return BAD if calls["n"] == 1 else GOOD   # bad first, good second

    obj = complete_structured(MESSAGES, _Thing, call_model=fake)
    assert calls["n"] == 2            # it DID retry once
    assert obj.name == "Acme"


def test_raises_after_max_attempts():
    def always_bad(messages):
        return BAD

    with pytest.raises(RuntimeError):   # never fixes -> fails loudly
        complete_structured(MESSAGES, _Thing, call_model=always_bad)
