"""Checks the eval answer key against the validator, so a typo in the key is caught before scoring."""

from eval_set import CASES, HELD_OUT_CASES, START_STATE
from validator import validate


def test_key_agrees_with_validator():
    """The key's expected proposal, run through the validator, gives the key's expected decision and reason."""
    for case in CASES + HELD_OUT_CASES:
        # Arrange
        proposal = {"zone": case["zone"], "change": case["change"]}

        # Act
        result = validate(START_STATE, proposal)

        # Assert
        assert result["decision"] == case["decision"], f"case {case['id']}"
        assert result["reason"] == case["reason"], f"case {case['id']}"


def test_held_out_commands_are_new():
    """No held-out case reuses an eval id or an eval command, so the two sets stay apart."""
    eval_ids = {case["id"] for case in CASES}
    eval_commands = {case["command"] for case in CASES}

    for case in HELD_OUT_CASES:
        assert case["id"] not in eval_ids, f"case {case['id']}"
        assert case["command"] not in eval_commands, f"case {case['id']}"
