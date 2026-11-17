from validator import validate


def test_passenger_warm_up_by_two():
    # Arrange: set up everything the code needs
    state = {"driver": 20, "passenger": 19}
    proposal = {"zone": "passenger", "change": 2}

    # Act: run the one thing you're testing
    result = validate(state, proposal)
    # Assert: check the outcome matches what you expected

    assert result["decision"] == "accepted"
    assert result["reason"] == "ok"
    assert result["final"] == {"driver": 20, "passenger": 21}


def test_no_zone_asks_for_clarification():
    # Arrange: set up everything the code needs
    state = {"driver": 20, "passenger": 19}
    proposal = {"zone": None, "change": 2}

    # Act: run the one thing you're testing
    result = validate(state, proposal)

    # Assert: check the outcome matches what you expected
    assert result["decision"] == "clarify"
    assert result["reason"] == "missing_zone"
    assert result["final"] == {"driver": 20, "passenger": 19}

def test_passenger_up_ten_is_out_of_range():
    # Arrange: set up everything the code needs
    state = {"driver": 20, "passenger": 19}
    proposal = {"zone": "passenger", "change": 10}

    # Act: run the one thing you're testing
    result = validate(state, proposal)

    # Assert: check the outcome matches what you expected
    assert result["decision"] == "rejected"
    assert result["reason"] == "out_of_range"
    assert result["final"] == {"driver": 20, "passenger": 19}

def test_passenger_down_5_is_out_of_range():
    # Arrange: set up everything the code needs
    state = {"driver": 20, "passenger": 19}
    proposal = {"zone": "passenger", "change": -5}

    # Act: run the one thing you're testing
    result = validate(state, proposal)

    # Assert: check the outcome matches what you expected
    assert result["decision"] == "rejected"
    assert result["reason"] == "out_of_range"
    assert result["final"] == {"driver": 20, "passenger": 19} 
