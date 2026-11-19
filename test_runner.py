from types import SimpleNamespace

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
