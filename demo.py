"""A short live demo: four commands through Haiku (tool v2) and the validator, one result each.

Run: set -a; source .env; set +a; python demo.py
Each call is also logged to logs/demo.jsonl, like any other run.
"""

import textwrap

from eval_set import START_STATE
from runner import run

COMMANDS = [
    "I'm freezing on the passenger side, bump it up a couple of degrees",
    "make the driver side 10 degrees warmer",
    "make the passenger side warmer",
    "warm up the rear by two degrees",
]


def describe(record):
    """Return the lines to print for one logged run: the proposal, then the verdict or the model's text reply."""
    if record["error"]:
        return [f"  call failed: {record['error']}"]
    if record["proposal"] is None:
        text = " ".join(block["text"] for block in record["raw"] if block["type"] == "text").strip()
        reply = textwrap.wrap(f'Haiku replied: "{text}"', width=90, initial_indent="  ", subsequent_indent="    ")
        return reply + ["  nothing carried out"]
    zone, change = record["proposal"]["zone"], record["proposal"]["change"]
    lines = [f"  Haiku proposed: zone={zone}, change={change}", f"  validator: {record['decision']} ({record['reason']})"]
    if record["decision"] == "accepted":
        before, after = record["state"][zone], record["final"][zone]
        lines.append(f"  {zone} {before} -> {after} °C")
    else:
        lines.append("  nothing carried out")
    return lines


def main():
    print(f"Cabin: driver {START_STATE['driver']} °C, passenger {START_STATE['passenger']} °C. Allowed: 16 to 28 °C.\n")
    for number, command in enumerate(COMMANDS, start=1):
        record = run(command, START_STATE.copy(), "demo", number, 1, tool_version="v2")
        print(f'> "{command}"')
        print("\n".join(describe(record)) + "\n")


if __name__ == "__main__":
    main()
