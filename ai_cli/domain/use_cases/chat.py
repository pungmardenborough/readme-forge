from __future__ import annotations

from typing import Any

from ..entities.conversation import Conversation
from ..entities.message import Message, Role
from ..ports.conversation_repository import ConversationRepository
from ..ports.llm_provider import LLMProvider


class ChatUseCase:
    def __init__(
        self,
        provider: LLMProvider,
        repository: ConversationRepository,
        system_prompt: str | None = None,
    ):
        self._provider = provider
        self._repository = repository
        self._system_prompt = system_prompt

    def execute(
        self,
        user_input: str,
        conversation_id: str | None = None,
        tools_schema: list[dict[str, Any]] | None = None,
    ) -> Conversation:
        conversation = self._load_or_create(conversation_id)

        conversation.add_message(Message(role=Role.USER, content=user_input))

        response, tool_calls = self._provider.chat(
            messages=conversation.messages,
            tools=tools_schema,
        )

        if tool_calls:
            for tc in tool_calls:
                meta: dict[str, Any] = {"arguments": tc.arguments}
                if tc.native is not None:
                    meta["_native"] = tc.native
                conversation.add_message(Message(
                    role=Role.ASSISTANT,
                    content="",
                    tool_call_id=tc.id,
                    tool_name=tc.name,
                    metadata=meta,
                ))
            conversation.add_message(Message(
                role=Role.ASSISTANT,
                content=response,
            ))
        else:
            conversation.add_message(Message(role=Role.ASSISTANT, content=response))

        self._repository.save(conversation)
        return conversation

    def _load_or_create(self, conversation_id: str | None) -> Conversation:
        if conversation_id:
            existing = self._repository.load(conversation_id)
            if existing:
                return existing
        conversation = Conversation()
        if self._system_prompt:
            conversation.add_message(Message(role=Role.SYSTEM, content=self._system_prompt))
        return conversation
