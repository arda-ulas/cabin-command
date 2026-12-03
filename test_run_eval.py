"""Tests for run_eval(): every eval case, three trials, through one reader."""

import json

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
