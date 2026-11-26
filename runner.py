"""The runner: sends a typed command to the model, checks its proposal and logs the outcome.

See requests.md section 8 (runner) and section 9 (logger).
"""

import json
import time
from datetime import UTC, datetime
from pathlib import Path

import anthropic

from validator import validate

MODEL = "claude-haiku-5-5"
TOOL_VERSION = "v1"
INPUT_PRICE_PER_M = 0.10
OUTPUT_PRICE_PER_M = 0.50


# The tool the model may call. Its fields match the validator's proposal exactly.
# strict: the API guarantees the arguments match this schema (shape and types, not sense).
TOOL = {
    "name": "adjust_temperature",
    "description": "Changes the temperature of one zone by whole degrees",
    "strict": True,
    "input_schema": {
        "type": "object",
        "properties": {
            # anyOf: strict mode rejects an enum combined with a type list, so each option is its own rule.
            "zone": {
                "anyOf": [
                    {"type": "string", "enum": ["driver", "passenger"]},
                    {"type": "null"},
                ]
            },
            "change": {"type": ["integer", "null"]},
        },
        "required": ["zone", "change"],
        "additionalProperties": False,
    },
}


def call_model(command):
    """Send one command to the model with TOOL and return its reply.

    The SDK reads the API key from the ANTHROPIC_API_KEY environment variable.
    max_tokens covers the model's thinking plus its answer.
    """
    client = anthropic.Anthropic()
    return client.messages.create(
        model=MODEL,
        max_tokens=2048,
        tools=[TOOL],
        messages=[{"role": "user", "content": command}],
    )


def extract_proposal(response):
    """Return the tool call's arguments from a model reply, or None if there is no tool call.

    A reply can hold several blocks (for example thinking or a text note, then a tool call),
    so we search for the tool_use block rather than taking the first one.
    """
    for block in response.content:
        if block.type == "tool_use":
            return block.input
    # No tool_use block found: Python returns None here.


def run(command, state, run_id, case_id, trial, log_dir="logs"):
    """Run one command end to end and append one log record (requests.md section 9)."""
    start = time.perf_counter()
    response = call_model(command)
    latency_ms = (time.perf_counter() - start) * 1000
    proposal = extract_proposal(response)

    result = validate(state, proposal)

    record = {
        "run_id": run_id,
        "case_id": case_id,
        "trial": trial,
        "command": command,
        "state": state,
        "proposal": proposal,
        "decision": result["decision"],
        "reason": result["reason"],
        "final": result["final"],
        "model": MODEL,
        "tool_version": TOOL_VERSION,
        "request_id": response.id,
        "stop_reason": response.stop_reason,
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
        "cost_usd": (
            response.usage.input_tokens * INPUT_PRICE_PER_M
            + response.usage.output_tokens * OUTPUT_PRICE_PER_M
        )
        / 1_000_000,
        "latency_ms": latency_ms,
        "time": datetime.now(UTC).isoformat(),
        "error": None,
        "raw": [block.model_dump(mode="json") for block in response.content],
    }

    # Append one JSON line to logs/<run_id>.jsonl, creating the folder on the first run.
    Path(log_dir).mkdir(parents=True, exist_ok=True)
    log_file = Path(log_dir) / f"{run_id}.jsonl"
    with open(log_file, "a") as f:
        f.write(json.dumps(record) + "\n")
