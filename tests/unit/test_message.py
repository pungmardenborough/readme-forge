from ai_cli.domain.entities.message import Message, Role


def test_message_creation():
    msg = Message(role=Role.USER, content="hello")
    assert msg.role == Role.USER
    assert msg.content == "hello"
    assert msg.tool_call_id is None


def test_message_to_dict():
    msg = Message(role=Role.ASSISTANT, content="hi", metadata={"key": "val"})
    d = msg.to_dict()
    assert d["role"] == "assistant"
    assert d["content"] == "hi"
    assert d["metadata"]["key"] == "val"


def test_message_from_dict_roundtrip():
    original = Message(role=Role.TOOL, content="result", tool_call_id="call_1", tool_name="read")
    d = original.to_dict()
    restored = Message.from_dict(d)
    assert restored.role == Role.TOOL
    assert restored.content == "result"
    assert restored.tool_call_id == "call_1"
    assert restored.tool_name == "read"


def test_message_to_dict_excludes_private_metadata():
    msg = Message(role=Role.ASSISTANT, content="hi", metadata={
        "key": "val",
        "_native": "should not appear",
        "_other": "also excluded",
    })
    d = msg.to_dict()
    assert d["metadata"]["key"] == "val"
    assert "_native" not in d["metadata"]
    assert "_other" not in d["metadata"]
