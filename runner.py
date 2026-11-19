"""The runner: sends a typed command to the model and unpacks its proposal (requests.md section 8)."""

import anthropic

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
        model="claude-haiku-5-5",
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
