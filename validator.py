def validate(state: dict, proposal: dict):
    """Check a proposed temperature change against the cabin state.

    Returns a result with a decision, a reason code and the expected cabin.
    Never changes `state` (see requests.md section 6).
    """
    # Read: which zone the user wants.
    zone = proposal["zone"]

    # Check 1: no zone means we must ask, and we cannot look it up.
    if zone is None:
        return {
            "decision": "clarify",
            "reason": "missing_zone",
            "final": state.copy(),
        }
    # Check 2: a zone the cabin does not have (a typo, or "rear") is rejected.
    elif zone not in state:
        return {
            "decision": "rejected",
            "reason": "unknown_zone",
            "final": state.copy(),
        }

    # Check 3: a missing or null change amount means there is nothing to apply.
    # The key test comes first, so a missing key never reaches proposal["change"].
    if "change" not in proposal or proposal["change"] is None:
        return {
            "decision": "rejected",
            "reason": "missing_change",
            "final": state.copy(),
        }

    # Compute: the temperature this change would produce.
    current = state[zone]
    new_temp = current + proposal["change"]

    # Check 4: the resulting temperature must stay within 16 to 28, inclusive.
    if not (16 <= new_temp <= 28):
        return {
            "decision": "rejected",
            "reason": "out_of_range",
            "final": state.copy(),
        }

    # Build the expected cabin on a copy, so the caller's state is untouched.
    final = state.copy()
    final[zone] = new_temp

    return {
        "decision": "accepted",
        "reason": "ok",
        "final": final,
    }
