def validate(state: dict, proposal: dict):
    # Part 1: READ
    zone = proposal["zone"]
    if zone is None:
        return {
            "decision": "clarify",
            "reason": "missing_zone",
            "final": state.copy(),
        }
    current = state[zone]

    # Part 2: COMPUTE
    new_temp = current + proposal["change"]
    if not (16 <= new_temp <= 28):
        return {
            "decision": "rejected",
            "reason": "out_of_range",
            "final": state.copy(),
        }

    # Part 3: BUILD (copy, never touch state)
    final = state.copy()
    final[zone] = new_temp

    # Part 4: REPORT
    return {
        "decision": "accepted",
        "reason": "ok",
        "final": final,
    }
