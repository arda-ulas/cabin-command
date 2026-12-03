"""Checks the eval answer key against the validator, so a typo in the key is caught before scoring."""

from eval_set import CASES, START_STATE
from validator import validate


def test_key_agrees_with_validator():
    """The key's expected proposal, run through the validator, gives the key's expected decision and reason."""
    for case in CASES:
        # Arrange
        proposal = {"zone": case["zone"], "change": case["change"]}

        # Act
        result = validate(START_STATE, proposal)

        # Assert
        assert result["decision"] == case["decision"], f"case {case['id']}"
        assert result["reason"] == case["reason"], f"case {case['id']}"
