import json
from types import SimpleNamespace

import pytest
from anthropic.types import ToolUseBlock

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

    def fake_call_model(command):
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
