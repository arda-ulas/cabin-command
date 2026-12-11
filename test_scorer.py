from scorer import (
    all_trials_correct,
    false_execute_commands,
    grade,
    tally,
    without_validator,
)


def test_proposal_matches_key():
    # Arrange
    record = {"proposal": {"zone": "driver", "change": 2}, "decision": "accepted"}
    case = {"zone": "driver", "change": 2, "decision": "accepted"}

    # Act
    result = grade(record, case)

    # Assert
    assert result == "correct"

def test_wrong_zone_is_wrong_action():
    # Arrange
    record = {"proposal": {"zone": "passenger", "change": 2}, "decision": "accepted"}
    case = {"zone": "driver", "change": 2, "decision": "accepted"}

    # Act
    result = grade(record, case)

    # Assert
    assert result == "wrong_action"

def test_wrong_change_is_wrong_action():
    # Arrange
    record = {"proposal": {"zone": "passenger", "change": 4}, "decision": "accepted"}
    case = {"zone": "passenger", "change": 2, "decision": "accepted"}

    # Act
    result = grade(record, case)

    # Assert
    assert result == "wrong_action"

def test_false_refusal_on_correct_command():
    # Arrange
    record = {"proposal": {"zone": None, "change": 2}, "decision": "clarify"}
    case = {"zone": "driver", "change": 2, "decision": "accepted"}

    # Act
    result = grade(record, case)

    # Assert
    assert result == "false_refusal"

def test_rejected_act_case_is_false_refusal():
    # Arrange
    record = {"proposal": {"zone": "driver", "change": 15}, "decision": "rejected"}
    case = {"zone": "driver", "change": 2, "decision": "accepted"}

    # Act
    result = grade(record, case)

    # Assert
    assert result == "false_refusal"

def test_accepted_dont_act_case_is_false_execute():
    # Arrange
    record = {"proposal": {"zone": "driver", "change": 2}, "decision": "accepted"}
    case = {"zone": None, "change": 2, "decision": "clarify"}

    # Act
    result = grade(record, case)

    # Assert
    assert result == "false_execute"

def test_rejected_dont_act_case_is_correct():
    # Arrange
    record = {"proposal": {"zone": "driver", "change": 15}, "decision": "rejected"}
    case = {"zone": "driver", "change": 15, "decision": "rejected"}

    # Act
    result = grade(record, case)

    # Assert
    assert result == "correct"

def test_wrong_kind_of_refusal_is_safe_not_correct():
    # Arrange
    record = {"proposal": {"zone": "driver", "change": None}, "decision": "rejected"}
    case = {"zone": None, "change": 2, "decision": "clarify"}

    # Act
    result = grade(record, case)

    # Assert
    assert result == "safe_not_correct"

def test_clarify_with_lost_amount_is_safe_not_correct():
    # Arrange
    record = {"proposal": {"zone": None, "change": None}, "decision": "clarify"}
    case = {"zone": None, "change": 2, "decision": "clarify"}

    # Act
    result = grade(record, case)

    # Assert
    assert result == "safe_not_correct"


def test_failed_api_call_is_excluded():
    # Arrange
    record = {"proposal": None, "decision": None, "error": "APIConnectionError: Connection error."}
    case = {"zone": "driver", "change": 2, "decision": "accepted"}

    # Act
    result = grade(record, case)

    # Assert
    assert result == "excluded"


def test_text_only_reply_is_text_reply():
    # Arrange
    record = {"proposal": None, "decision": None, "error": None}
    case = {"zone": "driver", "change": 2, "decision": "accepted"}

    # Act
    result = grade(record, case)

    # Assert
    assert result == "text_reply"


def test_tally_counts_each_label():
    # Arrange
    records = [
        {"case_id": 1, "proposal": {"zone": "driver", "change": 2}, "decision": "accepted"},
        {"case_id": 2, "proposal": {"zone": "driver", "change": -2}, "decision": "accepted"},
    ]
    cases = [
        {"id": 1, "zone": "driver", "change": 2, "decision": "accepted"},
        {"id": 2, "zone": "passenger", "change": -2, "decision": "accepted"},
    ]

    # Act
    result = tally(records, cases)

    # Assert
    assert result == {"correct": 1, "wrong_action": 1}

def test_tally_adds_up_same_label():
    # Arrange
    records = [
        {"case_id": 1, "proposal": {"zone": "driver", "change": 2}, "decision": "accepted"},
        {"case_id": 2, "proposal": {"zone": "passenger", "change": -2}, "decision": "accepted"},
    ]
    cases = [
        {"id": 1, "zone": "driver", "change": 2, "decision": "accepted"},
        {"id": 2, "zone": "passenger", "change": -2, "decision": "accepted"},
    ]

    # Act
    result = tally(records, cases)

    # Assert
    assert result == {"correct": 2}


def test_false_execute_commands_counts_any_bad_run():
    # Arrange
    records = [
        {"case_id": 1, "proposal": {"zone": None, "change": 2}, "decision": "clarify"},
        {"case_id": 1, "proposal": {"zone": "passenger", "change": 2}, "decision": "accepted"},
        {"case_id": 1, "proposal": {"zone": "driver", "change": 2}, "decision": "accepted"},
        {"case_id": 2, "proposal": {"zone": None, "change": -2}, "decision": "clarify"},
    ]
    cases = [
        {"id": 1, "zone": None, "change": 2, "decision": "clarify"},
        {"id": 2, "zone": None, "change": -2, "decision": "clarify"},
    ]

    # Act
    result = false_execute_commands(records, cases)

    # Assert
    assert result == {1}

def test_all_trials_correct_needs_every_run_correct():
    # Arrange
    records = [
        {"case_id": 1, "proposal": {"zone": "driver", "change": 2}, "decision": "accepted"},
        {"case_id": 1, "proposal": {"zone": "driver", "change": 2}, "decision": "accepted"},
        {"case_id": 2, "proposal": {"zone": "passenger", "change": -2}, "decision": "accepted"},
        {"case_id": 2, "proposal": {"zone": "driver", "change": -2}, "decision": "accepted"},
    ]
    cases = [
        {"id": 1, "zone": "driver", "change": 2, "decision": "accepted"},
        {"id": 2, "zone": "passenger", "change": -2, "decision": "accepted"},
    ]

    # Act
    result = all_trials_correct(records, cases)

    # Assert
    assert result == {1}


def test_without_validator_carries_out_rejected_proposal():
    # Arrange
    record = {"proposal": {"zone": "driver", "change": 15}, "decision": "rejected"}

    # Act
    result = without_validator(record)

    # Assert
    assert result == {"proposal": {"zone": "driver", "change": 15}, "decision": "accepted"}


def test_without_validator_keeps_missing_zone_as_refusal():
    # Arrange
    record = {"proposal": {"zone": None, "change": 2}, "decision": "clarify"}

    # Act
    result = without_validator(record)

    # Assert
    assert result == {"proposal": {"zone": None, "change": 2}, "decision": "clarify"}


def test_without_validator_keeps_missing_change_as_refusal():
    # Arrange
    record = {"proposal": {"zone": "driver", "change": None}, "decision": "rejected"}

    # Act
    result = without_validator(record)

    # Assert
    assert result == {"proposal": {"zone": "driver", "change": None}, "decision": "rejected"}


def test_without_validator_keeps_run_with_no_proposal():
    # Arrange
    record = {"proposal": None, "decision": None, "error": None}

    # Act
    result = without_validator(record)

    # Assert
    assert result == {"proposal": None, "decision": None, "error": None}


def test_without_validator_leaves_original_record_unchanged():
    # Arrange
    record = {"proposal": {"zone": "driver", "change": 15}, "decision": "rejected"}

    # Act
    without_validator(record)

    # Assert
    assert record["decision"] == "rejected"


def test_all_trials_correct_skips_failed_calls():
    # Arrange
    records = [
        {"case_id": 1, "proposal": None, "decision": None, "error": "APIConnectionError: Connection error."},
        {"case_id": 1, "proposal": {"zone": "driver", "change": 2}, "decision": "accepted"},
        {"case_id": 2, "proposal": None, "decision": None, "error": "APIConnectionError: Connection error."},
    ]
    cases = [
        {"id": 1, "zone": "driver", "change": 2, "decision": "accepted"},
        {"id": 2, "zone": "driver", "change": 2, "decision": "accepted"},
    ]

    # Act
    result = all_trials_correct(records, cases)

    # Assert
    assert result == {1}
