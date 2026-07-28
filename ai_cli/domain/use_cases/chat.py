from __future__ import annotations

from typing import Any

from ..entities.conversation import Conversation
from ..entities.message import Message, Role
from ..ports.conversation_repository import ConversationRepository
from ..ports.llm_provider import LLMProvider
from ..ports.tool import Tool


class ChatUseCase:
    MAX_TOOL_DEPTH = 5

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
        tools: dict[str, Tool] | None = None,
    ) -> Conversation:
        conversation = self._load_or_create(conversation_id)

        if user_input:
            conversation.add_message(Message(role=Role.USER, content=user_input))

        return self._continue(conversation, tools_schema, tools or {}, depth=0)

    def _continue(
        self,
        conversation: Conversation,
        tools_schema: list[dict[str, Any]] | None,
        tools: dict[str, Tool],
        depth: int,
    ) -> Conversation:
        if depth >= self.MAX_TOOL_DEPTH:
            return conversation

        response, tool_calls = self._provider.chat(
            messages=conversation.messages,
            tools=tools_schema,
        )

        if not tool_calls:
            if response:
                conversation.add_message(Message(role=Role.ASSISTANT, content=response))
            self._repository.save(conversation)
            return conversation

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

            tool = tools.get(tc.name)
            if tool is not None:
                try:
                    result = tool.execute(tc.arguments)
                except Exception as e:
                    result = f"Error executing {tc.name}: {e}"
            else:
                result = f"Error: unknown tool '{tc.name}'"

            conversation.add_message(Message(
                role=Role.TOOL,
                content=result,
                tool_call_id=tc.id,
                tool_name=tc.name,
            ))

        return self._continue(conversation, tools_schema, tools, depth + 1)

    def _load_or_create(self, conversation_id: str | None) -> Conversation:
        if conversation_id:
            existing = self._repository.load(conversation_id)
            if existing:
                return existing
        conversation = Conversation()
        if self._system_prompt:
            conversation.add_message(Message(role=Role.SYSTEM, content=self._system_prompt))
        return conversation
