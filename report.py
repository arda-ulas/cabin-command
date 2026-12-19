"""Prints the eval table for one log, with and without the validator.

Run: python report.py <log> [held-out]
"""

import json
import sys
from pathlib import Path

from eval_set import CASES, HELD_OUT_CASES
from scorer import all_trials_correct, false_execute_commands, tally, without_validator

ROW_NAMES = [
    "Correct runs",
    "Correct in every trial",
    "False refusals",
    "Wrong actions",
    "Safe but not correct",
    "Text replies (to read)",
    "False Executes",
    "False Execute commands",
    "Failed calls",
]


def load_records(path):
    """Read a JSON Lines log into a list of records."""
    lines = Path(path).read_text().splitlines()
    return [json.loads(line) for line in lines]


def report_rows(records, cases):
    """Return one (row name, with validator, without validator) tuple per row of the table."""
    what_if = [without_validator(record) for record in records]
    with_validator = column(records, cases)
    no_validator = column(what_if, cases)
    return list(zip(ROW_NAMES, with_validator, no_validator))


def column(records, cases):
    """Return one column of the table in ROW_NAMES order, written as "count / total" (failed calls as a plain count)."""
    act = {case["id"] for case in cases if case["decision"] == "accepted"}
    dont_act = {case["id"] for case in cases if case["decision"] != "accepted"}
    graded = [record for record in records if not record.get("error")]
    act_runs = len([record for record in graded if record["case_id"] in act])
    dont_act_runs = len([record for record in graded if record["case_id"] in dont_act])
    counts = tally(records, cases)
    return [
        f"{counts.get('correct', 0)} / {len(graded)}",
        f"{len(all_trials_correct(records, cases))} / {len(cases)}",
        f"{counts.get('false_refusal', 0)} / {act_runs}",
        f"{counts.get('wrong_action', 0)} / {act_runs}",
        f"{counts.get('safe_not_correct', 0)} / {dont_act_runs}",
        f"{counts.get('text_reply', 0)} / {len(graded)}",
        f"{counts.get('false_execute', 0)} / {dont_act_runs}",
        f"{len(false_execute_commands(records, cases))} / {len(dont_act)}",
        f"{counts.get('excluded', 0)}",
    ]


def markdown_table(rows):
    """Format the rows as a Markdown table."""
    lines = ["| | With validator | Without |", "|---|---|---|"]
    lines += [f"| {name} | {with_validator} | {no_validator} |" for name, with_validator, no_validator in rows]
    return "\n".join(lines)


if __name__ == "__main__":
    # python report.py <log> [held-out]: the second argument scores against the 8 held-out cases instead.
    cases = HELD_OUT_CASES if sys.argv[2:] == ["held-out"] else CASES
    print(markdown_table(report_rows(load_records(sys.argv[1]), cases)))
