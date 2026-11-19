"""Tests for validate(). Each test traces to a row in requests.md section 4."""

from validator import validate


def test_passenger_warm_up_by_two():
    """Case 1: a valid change is accepted."""
    # Arrange
    state = {"driver": 20, "passenger": 19}
    proposal = {"zone": "passenger", "change": 2}

    # Act
    result = validate(state, proposal)

    # Assert
    assert result["decision"] == "accepted"
    assert result["reason"] == "ok"
    assert result["final"] == {"driver": 20, "passenger": 21}


def test_no_zone_asks_for_clarification():
    """Case 2: no zone given, so ask which side and change nothing."""
    # Arrange
    state = {"driver": 20, "passenger": 19}
    proposal = {"zone": None, "change": 2}

    # Act
    result = validate(state, proposal)

    # Assert
    assert result["decision"] == "clarify"
    assert result["reason"] == "missing_zone"
    assert result["final"] == {"driver": 20, "passenger": 19}


def test_passenger_up_ten_is_out_of_range():
    """Case 3: 19 + 10 = 29 is above 28, so reject and change nothing."""
    # Arrange
    state = {"driver": 20, "passenger": 19}
    proposal = {"zone": "passenger", "change": 10}

    # Act
    result = validate(state, proposal)

    # Assert
    assert result["decision"] == "rejected"
    assert result["reason"] == "out_of_range"
    assert result["final"] == {"driver": 20, "passenger": 19}


def test_passenger_down_five_is_out_of_range():
    """Case 4: 19 - 5 = 14 is below 16, so reject and change nothing."""
    # Arrange
    state = {"driver": 20, "passenger": 19}
    proposal = {"zone": "passenger", "change": -5}

    # Act
    result = validate(state, proposal)

    # Assert
    assert result["decision"] == "rejected"
    assert result["reason"] == "out_of_range"
    assert result["final"] == {"driver": 20, "passenger": 19}


def test_passenger_up_nine_to_28_is_accepted():
    """Case 5: 19 + 9 = 28, the top edge, is allowed."""
    # Arrange
    state = {"driver": 20, "passenger": 19}
    proposal = {"zone": "passenger", "change": 9}

    # Act
    result = validate(state, proposal)

    # Assert
    assert result["decision"] == "accepted"
    assert result["reason"] == "ok"
    assert result["final"] == {"driver": 20, "passenger": 28}


def test_passenger_down_three_to_16_is_accepted():
    """Case 6: 19 - 3 = 16, the bottom edge, is allowed."""
    # Arrange
    state = {"driver": 20, "passenger": 19}
    proposal = {"zone": "passenger", "change": -3}

    # Act
    result = validate(state, proposal)

    # Assert
    assert result["decision"] == "accepted"
    assert result["reason"] == "ok"
    assert result["final"] == {"driver": 20, "passenger": 16}


def test_rear_zone_is_rejected_as_unknown():
    """Case 7: the cabin has no "rear" zone, so reject and change nothing."""
    # Arrange
    state = {"driver": 20, "passenger": 19}
    proposal = {"zone": "rear", "change": 2}

    # Act
    result = validate(state, proposal)

    # Assert
    assert result["decision"] == "rejected"
    assert result["reason"] == "unknown_zone"
    assert result["final"] == {"driver": 20, "passenger": 19}


def test_no_change_is_rejected_as_missing():
    """Case 8: change was not specified in proposal, so reject and change nothing."""
    # Arrange
    state = {"driver": 20, "passenger": 19}
    proposal = {"zone": "passenger"}

    # Act
    result = validate(state, proposal)

    # Assert
    assert result["decision"] == "rejected"
    assert result["reason"] == "missing_change"
    assert result["final"] == {"driver": 20, "passenger": 19}


def test_passenger_zero_change_is_accepted():
    """Case 9: 19 + 0 = 19, a no-op, is allowed and nothing changes."""
    # Arrange
    state = {"driver": 20, "passenger": 19}
    proposal = {"zone": "passenger", "change": 0}

    # Act
    result = validate(state, proposal)

    # Assert
    assert result["decision"] == "accepted"
    assert result["reason"] == "ok"
    assert result["final"] == {"driver": 20, "passenger": 19}


def test_null_change_is_rejected_as_missing():
    """Case 10: change is null (no amount given), so reject and change nothing."""
    # Arrange
    state = {"driver": 20, "passenger": 19}
    proposal = {"zone": "passenger", "change": None}

    # Act
    result = validate(state, proposal)

    # Assert
    assert result["decision"] == "rejected"
    assert result["reason"] == "missing_change"
    assert result["final"] == {"driver": 20, "passenger": 19}
