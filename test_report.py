from report import load_records, markdown_table, report_rows


def test_load_records_reads_each_line(tmp_path):
    # Arrange
    path = tmp_path / "test.jsonl"
    path.write_text('{"case_id": 1}\n{"case_id": 2}\n')

    # Act
    result = load_records(path)

    # Assert
    assert result == [{"case_id": 1}, {"case_id": 2}]


def test_report_rows_with_and_without_validator():
    # Arrange
    records = [
        {"case_id": 1, "proposal": {"zone": "driver", "change": 2}, "decision": "accepted"},
        {"case_id": 1, "proposal": {"zone": "driver", "change": None}, "decision": "rejected"},
        {"case_id": 2, "proposal": {"zone": "driver", "change": 15}, "decision": "rejected"},
    ]
    cases = [
        {"id": 1, "zone": "driver", "change": 2, "decision": "accepted"},
        {"id": 2, "zone": "driver", "change": 15, "decision": "rejected"},
    ]

    # Act
    result = report_rows(records, cases)

    # Assert
    assert result == [
        ("Correct runs", "2 / 3", "1 / 3"),
        ("Correct in every trial", "1 / 2", "0 / 2"),
        ("False refusals", "1 / 2", "1 / 2"),
        ("Wrong actions", "0 / 2", "0 / 2"),
        ("Safe but not correct", "0 / 1", "0 / 1"),
        ("Text replies (to read)", "0 / 3", "0 / 3"),
        ("False Executes", "0 / 1", "1 / 1"),
        ("False Execute commands", "0 / 1", "1 / 1"),
        ("Failed calls", "0", "0"),
    ]


def test_markdown_table_has_header_and_one_line_per_row():
    # Arrange
    rows = [("Correct runs", "2 / 3", "1 / 3"), ("Failed calls", "0", "0")]

    # Act
    result = markdown_table(rows)

    # Assert
    assert result == (
        "| | With validator | Without |\n"
        "|---|---|---|\n"
        "| Correct runs | 2 / 3 | 1 / 3 |\n"
        "| Failed calls | 0 | 0 |"
    )
