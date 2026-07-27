from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from ...domain.entities.conversation import Conversation
from ...domain.ports.conversation_repository import ConversationRepository


class JSONHistoryStore(ConversationRepository):
    def __init__(self, history_dir: str = "./chat_history"):
        self._dir = Path(history_dir)
        self._dir.mkdir(parents=True, exist_ok=True)

    def _path(self, conversation_id: str) -> Path:
        return self._dir / f"{conversation_id}.json"

    def save(self, conversation: Conversation) -> None:
        data = conversation.to_dict()
        self._path(conversation.id).write_text(
            json.dumps(data, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def load(self, conversation_id: str) -> Conversation | None:
        path = self._path(conversation_id)
        if not path.exists():
            return None
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            return Conversation.from_dict(data)
        except (json.JSONDecodeError, KeyError) as e:
            return None

    def list_ids(self) -> list[str]:
        return sorted(
            [p.stem for p in self._dir.glob("*.json")],
            reverse=True,
        )

    def delete(self, conversation_id: str) -> None:
        path = self._path(conversation_id)
        if path.exists():
            path.unlink()
