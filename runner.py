"""The runner: sends a typed command to the model, checks its proposal and logs the outcome.

See requests.md section 8 (runner) and section 9 (logger).
"""

import json
import time
from datetime import UTC, datetime
from pathlib import Path

import anthropic

from baseline import keyword_proposal
from validator import validate

MODEL = "claude-haiku-5-5"
INPUT_PRICE_PER_M = 0.10
OUTPUT_PRICE_PER_M = 0.50


# The tool the model may call. Its fields match the validator's proposal exactly.
# strict: the API guarantees the arguments match this schema (shape and types, not sense).
# v1: the tool used for the first eval run (haiku-1).
TOOL_V1 = {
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

# v2: the improvement loop (decided 2026-12-12). Same schema; only the descriptions are new. They are written from
# the spec's rules (send null for anything not said), not from the commands that failed in v1.
TOOL_V2 = {
    "name": "adjust_temperature",
    "description": (
        "Changes the temperature of one front zone of the car cabin by a number of whole degrees, relative to its "
        "current setting. Call it for any request to make a zone warmer or cooler. Fill in only what the request "
        "actually says: if it does not name the zone, or does not state how many degrees, send null for that "
        "field instead of choosing one."
    ),
    "strict": True,
    "input_schema": {
        "type": "object",
        "properties": {
            "zone": {
                "description": (
                    "The side to change: driver or passenger. Use null unless the request names one of these two sides."
                ),
                "anyOf": [
                    {"type": "string", "enum": ["driver", "passenger"]},
                    {"type": "null"},
                ],
            },
            "change": {
                "description": (
                    "Whole degrees to change by, relative to the current temperature: positive is warmer, negative "
                    "is cooler. Use null unless the request states how many degrees."
                ),
                "type": ["integer", "null"],
            },
        },
        "required": ["zone", "change"],
        "additionalProperties": False,
    },
}

TOOLS = {"v1": TOOL_V1, "v2": TOOL_V2}


def call_model(command, tool_version="v1"):
    """Send one command to the model with the tool of `tool_version` and return its reply.

    The SDK reads the API key from the ANTHROPIC_API_KEY environment variable.
    max_tokens covers the model's thinking plus its answer.
    """
    client = anthropic.Anthropic()
    return client.messages.create(
        model=MODEL,
        max_tokens=2048,
        tools=[TOOLS[tool_version]],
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


def write_record(record, run_id, log_dir):
    """Append one record as a JSON line to <log_dir>/<run_id>.jsonl, creating the folder if needed."""
    Path(log_dir).mkdir(parents=True, exist_ok=True)
    log_file = Path(log_dir) / f"{run_id}.jsonl"
    with open(log_file, "a") as f:
        f.write(json.dumps(record) + "\n")


def run(command, state, run_id, case_id, trial, log_dir="logs", tool_version="v1"):
    """Run one command end to end with the tool of `tool_version` and append one log record (requests.md section 9)."""
    start = time.perf_counter()
    try:
        response = call_model(command, tool_version)
    except anthropic.APIError as e:
        # The call failed (no connection, bad key, rate limit, server error):
        # log it with no verdict and return, so the eval loop can carry on.
        latency_ms = (time.perf_counter() - start) * 1000
        record = {
            "run_id": run_id,
            "case_id": case_id,
            "trial": trial,
            "command": command,
            "state": state,
            "proposal": None,
            "decision": None,
            "reason": None,
            "final": None,
            "model": MODEL,
            "tool_version": tool_version,
            "request_id": None,
            "stop_reason": None,
            "input_tokens": None,
            "output_tokens": None,
            "cost_usd": None,
            "latency_ms": latency_ms,
            "time": datetime.now(UTC).isoformat(),
            "error": f"{type(e).__name__}: {e}",
            "raw": None,
        }
        write_record(record, run_id, log_dir)
        return record

    latency_ms = (time.perf_counter() - start) * 1000
    proposal = extract_proposal(response)

    # A text-only reply has no form to check, so there is no verdict.
    if proposal is None:
        result = {"decision": None, "reason": None, "final": None}
    else:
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
        "tool_version": tool_version,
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

    write_record(record, run_id, log_dir)
    return record


def run_baseline(command, state, run_id, case_id, trial, log_dir="logs"):
    """Run one command through the keyword baseline and log it in the same 20-field shape as run().

    The baseline makes no API call, so the fields a reply would supply are None.
    """
    start = time.perf_counter()
    proposal = keyword_proposal(command)
    latency_ms = (time.perf_counter() - start) * 1000

    # The baseline always returns a proposal, so there is always a verdict.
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
        "model": "keyword-baseline",
        "tool_version": None,
        "request_id": None,
        "stop_reason": None,
        "input_tokens": None,
        "output_tokens": None,
        "cost_usd": None,
        "latency_ms": latency_ms,
        "time": datetime.now(UTC).isoformat(),
        "error": None,
        "raw": None,
    }

    write_record(record, run_id, log_dir)
    return record
