from baseline import keyword_proposal


def test_passenger_warm_up_by_two():
    # Arrange
    command = "Warm up passenger by two"

    # Act
    result = keyword_proposal(command)

    # Assert
    assert result == {"zone": "passenger", "change": 2}

def test_driver_cool_down_by_3():
    # Arrange
    command = "Cool down driver by 3"

    # Act
    result = keyword_proposal(command)

    # Assert
    assert result == {"zone": "driver", "change": -3}

def test_no_zone_turn_up_by_two():
    # Arrange
    command = "Turn it up by two"

    # Act
    result = keyword_proposal(command)

    # Assert
    assert result == {"zone": None, "change": 2}

def test_passenger_warm_up_no_amount():
    # Arrange
    command = "Make the passenger side warmer"

    # Act
    result = keyword_proposal(command)

    # Assert
    assert result == {"zone": "passenger", "change": None}

def test_both_zones_gives_no_zone():
    # Arrange
    command = "Warm up the driver and passenger by two"

    # Act
    result = keyword_proposal(command)

    # Assert
    assert result == {"zone": None, "change": 2}

def test_drivers_counts_as_driver():
    # Arrange
    command = "Warm the driver's side up by two"

    # Act
    result = keyword_proposal(command)

    # Assert
    assert result == {"zone": "driver", "change": 2}

def test_capitals_and_whole_words():
    """Capitals still count, and "up" inside "upset" is not a plus word."""
    # Arrange
    command = "The DRIVER is upset, make it WARMER by TWO"

    # Act
    result = keyword_proposal(command)

    # Assert
    assert result == {"zone": "driver", "change": 2}


def test_opposite_directions_give_no_change():
    """A plus word and a minus word together make the change unclear."""
    # Arrange
    command = "Warm up the driver then cool it down by two"

    # Act
    result = keyword_proposal(command)

    # Assert
    assert result == {"zone": "driver", "change": None}


def test_two_different_amounts_give_no_change():
    """Two different numbers make the amount unclear."""
    # Arrange
    command = "Warm the driver by two no 3"

    # Act
    result = keyword_proposal(command)

    # Assert
    assert result == {"zone": "driver", "change": None}


def test_same_amount_twice_counts_once():
    """The same number said twice is still one clear amount."""
    # Arrange
    command = "Warm the driver two degrees I said two"

    # Act
    result = keyword_proposal(command)

    # Assert
    assert result == {"zone": "driver", "change": 2}


def test_punctuation_next_to_words_is_ignored():
    """A comma or full stop touching a keyword does not hide it."""
    # Arrange
    command = "Driver, warmer by two."

    # Act
    result = keyword_proposal(command)

    # Assert
    assert result == {"zone": "driver", "change": 2}
