import json
from types import SimpleNamespace

import anthropic
import httpx2
import pytest
from anthropic.types import TextBlock, ToolUseBlock

import runner
from runner import extract_proposal


def test_extracts_tool_input_from_tool_use_block():
    # Arrange: build a fake reply, like the model would send for case 1.
    block = SimpleNamespace(type="tool_use", input={"zone": "passenger", "change": 2})
    response = SimpleNamespace(content=[block])

    # Act
    proposal = extract_proposal(response)

    # Assert
    assert proposal == {"zone": "passenger", "change": 2}


def test_replies_text_only_no_tool_call():
    block = SimpleNamespace(type="text", text="Which side do you mean?")
    response = SimpleNamespace(content=[block])

    proposal = extract_proposal(response)

    assert proposal is None


def test_run_logs_accepted_tool_call(tmp_path, monkeypatch):
    """Path A: the model fills in the form, so the log line holds the proposal and the verdict."""
    # Arrange: a fake reply (case 1) and a fake call_model that returns it.
    block = ToolUseBlock(
        type="tool_use",
        id="toolu_fake",
        name="adjust_temperature",
        input={"zone": "passenger", "change": 2},
    )
    response = SimpleNamespace(
        content=[block],
        stop_reason="tool_use",
        id="msg_fake",
        usage=SimpleNamespace(input_tokens=457, output_tokens=75),
    )

    def fake_call_model(command, tool_version="v1"):
        return response

    monkeypatch.setattr(runner, "call_model", fake_call_model)
    state = {"driver": 20, "passenger": 19}

    # Act
    runner.run(
        command="Warm up the passenger side by 2",
        state=state,
        run_id="test-run",
        case_id=1,
        trial=1,
        log_dir=tmp_path,
    )

    # Assert: exactly one line, with the expected fields.
    lines = (tmp_path / "test-run.jsonl").read_text().splitlines()
    assert len(lines) == 1
    record = json.loads(lines[0])
    assert record["proposal"] == {"zone": "passenger", "change": 2}
    assert record["decision"] == "accepted"
    assert record["reason"] == "ok"
    assert record["final"] == {"driver": 20, "passenger": 21}
    assert record["run_id"] == "test-run"
    assert record["case_id"] == 1
    assert record["trial"] == 1
    assert record["command"] == "Warm up the passenger side by 2"
    assert record["state"] == {"driver": 20, "passenger": 19}
    assert record["request_id"] == "msg_fake"
    assert record["stop_reason"] == "tool_use"
    assert record["model"] == "claude-haiku-5-5"
    assert record["tool_version"] == "v1"
    assert record["input_tokens"] == 457
    assert record["output_tokens"] == 75
    assert record["cost_usd"] == pytest.approx(0.0000832)
    assert record["error"] is None


def test_run_logs_api_error(tmp_path, monkeypatch):
    """Path C: the API call fails, so the log line holds the error and no verdict."""

    # Arrange: a fake call_model that fails like a dropped connection.
    def fake_call_model(command, tool_version="v1"):
        raise anthropic.APIConnectionError(
            request=httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
        )

    monkeypatch.setattr(runner, "call_model", fake_call_model)
    state = {"driver": 20, "passenger": 19}

    # Act
    runner.run(
        command="Warm up the passenger side by 2",
        state=state,
        run_id="test-run",
        case_id=1,
        trial=1,
        log_dir=tmp_path,
    )

    # Assert: still exactly one line, even though the call failed.
    lines = (tmp_path / "test-run.jsonl").read_text().splitlines()
    assert len(lines) == 1
    record = json.loads(lines[0])
    # The inputs and labels are kept, so the failed run can be found later.
    assert record["run_id"] == "test-run"
    assert record["case_id"] == 1
    assert record["trial"] == 1
    assert record["command"] == "Warm up the passenger side by 2"
    assert record["state"] == {"driver": 20, "passenger": 19}
    # No reply came back, so everything a reply would provide is None.
    assert record["proposal"] is None
    assert record["decision"] is None
    assert record["reason"] is None
    assert record["final"] is None
    assert record["request_id"] is None
    assert record["stop_reason"] is None
    assert record["input_tokens"] is None
    assert record["output_tokens"] is None
    # The error says what went wrong.
    assert "APIConnectionError" in record["error"]


def test_model_replies_text_not_filled_form(tmp_path, monkeypatch):
    """Path B: the model replies in words, so the log line holds the reply but no verdict."""
    # Arrange: a fake text-only reply and a fake call_model that returns it.
    block = TextBlock(
        type="text",
        text="Which side do you mean?",
    )
    response = SimpleNamespace(
        content=[block],
        stop_reason="end_turn",
        id="msg_fake",
        usage=SimpleNamespace(input_tokens=457, output_tokens=75),
    )

    def fake_call_model(command, tool_version="v1"):
        return response

    monkeypatch.setattr(runner, "call_model", fake_call_model)
    state = {"driver": 20, "passenger": 19}

    # Act
    runner.run(
        command="Make it warmer",
        state=state,
        run_id="test-run",
        case_id=1,
        trial=1,
        log_dir=tmp_path,
    )

    # Assert: exactly one line, holding the reply's text but no verdict.
    lines = (tmp_path / "test-run.jsonl").read_text().splitlines()
    assert len(lines) == 1
    record = json.loads(lines[0])
    # The words the model said are kept in raw.
    assert record["raw"][0]["type"] == "text"
    assert record["raw"][0]["text"] == "Which side do you mean?"
    # No form, so no verdict.
    assert record["proposal"] is None
    assert record["decision"] is None
    assert record["reason"] is None
    assert record["final"] is None
    # The inputs and labels are kept.
    assert record["run_id"] == "test-run"
    assert record["case_id"] == 1
    assert record["trial"] == 1
    assert record["command"] == "Make it warmer"
    assert record["state"] == {"driver": 20, "passenger": 19}
    # A real reply came back, so its details and cost are logged.
    assert record["request_id"] == "msg_fake"
    assert record["stop_reason"] == "end_turn"
    assert record["input_tokens"] == 457
    assert record["output_tokens"] == 75
    assert record["cost_usd"] == pytest.approx(0.0000832)
    # A text reply is a valid outcome, not an error.
    assert record["error"] is None


def test_run_baseline_logs_record(tmp_path):
    """The keyword baseline writes the same 20-field record as the model, with model-only fields left empty."""
    # Arrange
    state = {"driver": 20, "passenger": 19}

    # Act
    runner.run_baseline(
        command="Warm up the driver by 2",
        state=state,
        run_id="test-run",
        case_id=1,
        trial=1,
        log_dir=tmp_path,
    )

    # Assert: exactly one line, the same fields as a model record.
    lines = (tmp_path / "test-run.jsonl").read_text().splitlines()
    assert len(lines) == 1
    record = json.loads(lines[0])
    assert len(record) == 20
    assert record["proposal"] == {"zone": "driver", "change": 2}
    assert record["decision"] == "accepted"
    assert record["reason"] == "ok"
    assert record["final"] == {"driver": 22, "passenger": 19}
    assert record["run_id"] == "test-run"
    assert record["case_id"] == 1
    assert record["trial"] == 1
    assert record["model"] == "keyword-baseline"
    assert record["tool_version"] is None
    assert record["request_id"] is None
    assert record["stop_reason"] is None
    assert record["input_tokens"] is None
    assert record["output_tokens"] is None
    assert record["cost_usd"] is None
    assert record["raw"] is None
    assert record["error"] is None


def strip_descriptions(schema):
    """Return a copy of a tool definition with every "description" key removed, at any depth."""
    if isinstance(schema, dict):
        return {key: strip_descriptions(value) for key, value in schema.items() if key != "description"}
    return schema


def test_v2_changes_only_the_descriptions():
    """v2 must differ from v1 only in its descriptions, so the improvement loop changes one thing."""
    assert strip_descriptions(runner.TOOL_V2) == strip_descriptions(runner.TOOL_V1)
    assert runner.TOOL_V2["description"] != runner.TOOL_V1["description"]
    assert "description" in runner.TOOL_V2["input_schema"]["properties"]["zone"]
    assert "description" in runner.TOOL_V2["input_schema"]["properties"]["change"]


def test_run_sends_and_logs_the_tool_version(tmp_path, monkeypatch):
    """run(tool_version="v2") asks call_model for v2 and writes "v2" in the record."""
    # Arrange: a fake call_model that remembers which version it was asked for.
    asked = []
    block = ToolUseBlock(
        type="tool_use", id="toolu_fake", name="adjust_temperature", input={"zone": "driver", "change": 1}
    )
    response = SimpleNamespace(
        content=[block],
        stop_reason="tool_use",
        id="msg_fake",
        usage=SimpleNamespace(input_tokens=1, output_tokens=1),
    )

    def fake_call_model(command, tool_version="v1"):
        asked.append(tool_version)
        return response

    monkeypatch.setattr(runner, "call_model", fake_call_model)

    # Act
    record = runner.run("turn the driver side up one", {"driver": 20, "passenger": 19}, "test-run", 1, 1,
                        log_dir=tmp_path, tool_version="v2")

    # Assert
    assert asked == ["v2"]
    assert record["tool_version"] == "v2"
