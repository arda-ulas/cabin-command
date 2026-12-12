"""Checks that the committed logs in results/ still give the numbers the README reports.

Counts are before text replies are read: report.py lists those separately, and the README adds the ones Arda
graded correct (decided 2026-12-11 and 2026-12-12).
"""

import pytest

from eval_set import CASES, HELD_OUT_CASES
from report import column, load_records

# log, cases, then: correct runs, false refusals, text replies, False Executes by run, False Execute commands
EXPECTED = [
    ("baseline-1", CASES, "93 / 120", "24 / 60", "0 / 120", "3 / 60", "1 / 20"),
    ("haiku-1", CASES, "96 / 120", "0 / 60", "9 / 120", "15 / 60", "5 / 20"),
    ("haiku-v2-1", CASES, "109 / 120", "0 / 60", "10 / 120", "1 / 60", "1 / 20"),
    ("heldout-v1-1", HELD_OUT_CASES, "11 / 24", "0 / 9", "3 / 24", "10 / 15", "4 / 5"),
    ("heldout-v2-1", HELD_OUT_CASES, "24 / 24", "0 / 9", "0 / 24", "0 / 15", "0 / 5"),
]


@pytest.mark.parametrize("log, cases, correct, refusals, texts, executes, execute_commands", EXPECTED)
def test_committed_log_gives_reported_numbers(log, cases, correct, refusals, texts, executes, execute_commands):
    """Scoring a committed log reproduces the figures in the README tables (with the validator)."""
    # Act
    row = column(load_records(f"results/{log}.jsonl"), cases)

    # Assert: positions follow ROW_NAMES in report.py.
    assert row[0] == correct
    assert row[2] == refusals
    assert row[5] == texts
    assert row[6] == executes
    assert row[7] == execute_commands
