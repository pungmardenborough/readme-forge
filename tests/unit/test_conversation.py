from ai_cli.domain.entities.conversation import Conversation
from ai_cli.domain.entities.message import Message, Role


def test_conversation_creation():
    conv = Conversation()
    assert conv.id is not None
    assert len(conv.messages) == 0


def test_add_message():
    conv = Conversation()
    msg = Message(role=Role.USER, content="hello")
    conv.add_message(msg)
    assert len(conv.messages) == 1
    assert conv.messages[0].content == "hello"


def test_conversation_roundtrip():
    conv = Conversation()
    conv.add_message(Message(role=Role.USER, content="hi"))
    conv.add_message(Message(role=Role.ASSISTANT, content="hello"))
    data = conv.to_dict()
    restored = Conversation.from_dict(data)
    assert restored.id == conv.id
    assert len(restored.messages) == 2
    assert restored.messages[1].content == "hello"
