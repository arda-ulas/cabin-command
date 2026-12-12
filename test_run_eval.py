"""Tests for run_eval(): every eval case, three trials, through one reader."""

import json

from eval_set import HELD_OUT_CASES
from run_eval import run_eval
from runner import run_baseline


def test_run_eval_baseline_logs_every_case_three_times(tmp_path):
    """The baseline reader writes 40 cases x 3 trials = 120 records, each starting at 20 / 19."""
    # Act
    run_eval(run_baseline, "test-run", log_dir=tmp_path)

    # Assert
    lines = (tmp_path / "test-run.jsonl").read_text().splitlines()
    assert len(lines) == 120
    records = [json.loads(line) for line in lines]
    pairs = {(r["case_id"], r["trial"]) for r in records}
    assert pairs == {(case_id, trial) for case_id in range(1, 41) for trial in (1, 2, 3)}
    assert all(r["state"] == {"driver": 20, "passenger": 19} for r in records)


def test_run_eval_retries_a_failed_call_once(tmp_path):
    """A failed call is run again once; every other run happens once."""
    # Arrange
    calls = []

    def flaky_reader(command, state, run_id, case_id, trial, log_dir):
        calls.append((case_id, trial))
        if calls == [(1, 1)]:
            return {"error": "APIConnectionError: Connection error."}
        return {"error": None}

    # Act
    run_eval(flaky_reader, "test-run", log_dir=tmp_path)

    # Assert
    assert calls.count((1, 1)) == 2
    assert len(calls) == 121


def test_run_eval_does_not_retry_twice(tmp_path):
    """If the retry fails too, the eval moves on instead of trying again."""
    # Arrange
    calls = []

    def broken_reader(command, state, run_id, case_id, trial, log_dir):
        calls.append((case_id, trial))
        if (case_id, trial) == (1, 1):
            return {"error": "APIConnectionError: Connection error."}
        return {"error": None}

    # Act
    run_eval(broken_reader, "test-run", log_dir=tmp_path)

    # Assert
    assert calls.count((1, 1)) == 2
    assert len(calls) == 121


def test_run_eval_runs_the_cases_it_is_given(tmp_path):
    """Passed the 8 held-out cases, run_eval writes 8 x 3 = 24 records for exactly those ids."""
    # Act
    run_eval(run_baseline, "test-run", log_dir=tmp_path, cases=HELD_OUT_CASES)

    # Assert
    records = [json.loads(line) for line in (tmp_path / "test-run.jsonl").read_text().splitlines()]
    assert len(records) == 24
    assert {r["case_id"] for r in records} == {case["id"] for case in HELD_OUT_CASES}
