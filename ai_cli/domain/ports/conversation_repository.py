from __future__ import annotations

from abc import ABC, abstractmethod

from ..entities.conversation import Conversation


class ConversationRepository(ABC):
    @abstractmethod
    def save(self, conversation: Conversation) -> None:
        ...

    @abstractmethod
    def load(self, conversation_id: str) -> Conversation | None:
        ...

    @abstractmethod
    def list_ids(self) -> list[str]:
        ...

    @abstractmethod
    def delete(self, conversation_id: str) -> None:
        ...
