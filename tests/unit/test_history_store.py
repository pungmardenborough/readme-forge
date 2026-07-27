import tempfile
from pathlib import Path

from ai_cli.domain.entities.conversation import Conversation
from ai_cli.domain.entities.message import Message, Role
from ai_cli.infrastructure.persistence.history_store import JSONHistoryStore


def test_save_and_load():
    with tempfile.TemporaryDirectory() as tmp:
        store = JSONHistoryStore(history_dir=tmp)
        conv = Conversation()
        conv.add_message(Message(role=Role.USER, content="hello"))

        store.save(conv)
        loaded = store.load(conv.id)

        assert loaded is not None
        assert loaded.id == conv.id
        assert len(loaded.messages) == 1
        assert loaded.messages[0].content == "hello"


def test_load_nonexistent():
    with tempfile.TemporaryDirectory() as tmp:
        store = JSONHistoryStore(history_dir=tmp)
        assert store.load("nonexistent") is None


def test_list_ids():
    with tempfile.TemporaryDirectory() as tmp:
        store = JSONHistoryStore(history_dir=tmp)
        conv1 = Conversation()
        conv2 = Conversation()
        store.save(conv1)
        store.save(conv2)

        ids = store.list_ids()
        assert len(ids) == 2
        assert conv1.id in ids
        assert conv2.id in ids


def test_delete():
    with tempfile.TemporaryDirectory() as tmp:
        store = JSONHistoryStore(history_dir=tmp)
        conv = Conversation()
        store.save(conv)
        assert store.load(conv.id) is not None

        store.delete(conv.id)
        assert store.load(conv.id) is None
