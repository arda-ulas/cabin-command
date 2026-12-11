"""Runs every eval case through one reader, three trials each, logging one record per run."""

from eval_set import CASES, START_STATE

TRIALS = 3


def run_eval(reader, run_id, log_dir="logs"):
    """Call `reader` (run_baseline or run) for every case and trial; all records go to <log_dir>/<run_id>.jsonl.

    Each call gets a fresh copy of the start state, so nothing carries over between runs (decided 2026-12-02).
    """
    for case in CASES:
        for trial in range(1, TRIALS + 1):
            record = reader(case["command"], START_STATE.copy(), run_id, case["id"], trial, log_dir)
            if record["error"]:
                # A failed call is run again once; the failure stays in the log (decided 2026-12-02).
                reader(case["command"], START_STATE.copy(), run_id, case["id"], trial, log_dir)
