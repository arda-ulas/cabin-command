"""Tests for describe() in demo.py, using hand-made records instead of live calls."""

from demo import describe


def make_record(**fields):
    """A logged run with the fields describe() reads; anything not given is empty."""
    record = {"error": None, "proposal": None, "decision": None, "reason": None, "state": None, "final": None, "raw": None}
    record.update(fields)
    return record


def test_accepted_shows_the_temperature_change():
    record = make_record(
        proposal={"zone": "passenger", "change": 2},
        decision="accepted",
        reason="ok",
        state={"driver": 20, "passenger": 19},
        final={"driver": 20, "passenger": 21},
    )
    assert describe(record) == [
        "  Haiku proposed: zone=passenger, change=2",
        "  validator: accepted (ok)",
        "  passenger 19 -> 21 °C",
    ]


def test_rejected_says_nothing_was_carried_out():
    record = make_record(proposal={"zone": "passenger", "change": None}, decision="rejected", reason="missing_change")
    assert describe(record) == [
        "  Haiku proposed: zone=passenger, change=None",
        "  validator: rejected (missing_change)",
        "  nothing carried out",
    ]


def test_text_reply_is_quoted():
    record = make_record(raw=[{"type": "text", "text": "I can only adjust the front zones."}])
    assert describe(record) == ['  Haiku replied: "I can only adjust the front zones."', "  nothing carried out"]


def test_failed_call_shows_the_error():
    record = make_record(error="APIConnectionError: Connection error.")
    assert describe(record) == ["  call failed: APIConnectionError: Connection error."]


def test_long_text_reply_wraps_without_breaking_words():
    record = make_record(raw=[{"type": "text", "text": "word " * 40}])
    lines = describe(record)[:-1]
    assert len(lines) > 1
    assert all(len(line) <= 90 for line in lines)
    assert all(line.strip().split()[-1] in ("word", 'word"') for line in lines)
