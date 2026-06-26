"""Conversation ingestion and retrieval.

Responsible for normalizing ElevenLabs conversation payloads (both the
synchronous tool-call context and the asynchronous post-call webhook) into
the platform's own `Conversation` / `TranscriptMessage` domain shapes.
"""
from __future__ import annotations

import logging
from datetime import UTC, datetime
from typing import Any

from app.core.exceptions import NotFoundError
from app.domain.enums import ConversationStatus, MessageRole, ToolExecutionStatus
from app.domain.models import Conversation, ToolExecution, TranscriptMessage
from app.repositories.base import ConversationRepository, ToolExecutionRepository
from app.services.call_service import CallService

logger = logging.getLogger(__name__)

_ROLE_MAP = {
    "user": MessageRole.USER,
    "agent": MessageRole.AGENT,
    "ai": MessageRole.AGENT,
    "assistant": MessageRole.AGENT,
    "tool": MessageRole.TOOL,
    "system": MessageRole.SYSTEM,
}


def _normalize_role(role: str) -> MessageRole:
    return _ROLE_MAP.get((role or "").lower(), MessageRole.SYSTEM)


class ConversationService:
    def __init__(self, repo: ConversationRepository, tool_exec_repo: ToolExecutionRepository) -> None:
        self._repo = repo
        self._tool_exec_repo = tool_exec_repo

    async def get_or_create_for_call(self, call_id: str) -> Conversation:
        existing = await self._repo.get_by_call_id(call_id)
        if existing:
            return existing
        conversation = Conversation(call_id=call_id)
        return await self._repo.create(conversation)

    async def get_or_create_active_for_elevenlabs(
        self, elevenlabs_conversation_id: str, call_service: CallService
    ) -> Conversation:
        """Resolves the live conversation for an in-progress call, creating
        a placeholder Call/Conversation pair if neither exists yet (e.g. a
        tool-call webhook fires before any other event for this call)."""
        conversation = await self._repo.get_by_elevenlabs_conversation_id(elevenlabs_conversation_id)
        if conversation:
            return conversation

        call = await call_service.get_or_create_by_elevenlabs_conversation_id(elevenlabs_conversation_id)
        conversation = await self.get_or_create_for_call(call.id)
        conversation.elevenlabs_conversation_id = elevenlabs_conversation_id
        return await self._repo.update(conversation)

    async def get(self, conversation_id: str) -> Conversation:
        conversation = await self._repo.get(conversation_id)
        if conversation is None:
            raise NotFoundError(f"Conversation {conversation_id} not found")
        return conversation

    async def get_by_elevenlabs_id(self, elevenlabs_conversation_id: str) -> Conversation | None:
        return await self._repo.get_by_elevenlabs_conversation_id(elevenlabs_conversation_id)

    async def get_by_call_id(self, call_id: str) -> Conversation | None:
        return await self._repo.get_by_call_id(call_id)

    async def list_conversations(
        self,
        *,
        status: ConversationStatus | None = None,
        search: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[Conversation], int]:
        return await self._repo.list_filtered(
            status=status.value if status else None, search=search, offset=offset, limit=limit
        )

    async def tool_executions_for(self, conversation_id: str) -> list[ToolExecution]:
        return await self._tool_exec_repo.list_by_conversation(conversation_id)

    async def record_tool_execution(
        self,
        *,
        conversation_id: str,
        tool_name: str,
        parameters: dict[str, Any],
        result: dict[str, Any],
        status: ToolExecutionStatus,
        error_message: str | None,
        duration_ms: float,
    ) -> ToolExecution:
        execution = ToolExecution(
            conversation_id=conversation_id,
            tool_name=tool_name,
            parameters=parameters,
            result=result,
            status=status,
            error_message=error_message,
            duration_ms=duration_ms,
        )
        return await self._tool_exec_repo.create(execution)

    async def ingest_post_call_webhook(self, payload: dict[str, Any], call_service: CallService) -> Conversation:
        """Normalizes an ElevenLabs `post_call_transcription` webhook payload."""
        data = payload.get("data", payload)
        elevenlabs_conversation_id: str = data.get("conversation_id", "")
        agent_id: str | None = data.get("agent_id")

        metadata = data.get("metadata", {}) or {}
        dynamic_vars = (data.get("conversation_initiation_client_data", {}) or {}).get("dynamic_variables", {}) or {}
        customer_phone = dynamic_vars.get("caller_phone") or metadata.get("phone_number") or "unknown"

        call = await call_service.get_or_create_by_elevenlabs_conversation_id(
            elevenlabs_conversation_id, from_number=customer_phone, to_number=dynamic_vars.get("agent_phone", "unknown")
        )
        if agent_id:
            call.agent_id = agent_id

        duration_secs = metadata.get("call_duration_secs")
        await call_service.complete_call(call.id, duration_seconds=duration_secs)

        conversation = await self._repo.get_by_elevenlabs_conversation_id(elevenlabs_conversation_id)
        if conversation is None:
            conversation = await self.get_or_create_for_call(call.id)
            conversation.elevenlabs_conversation_id = elevenlabs_conversation_id

        raw_transcript = data.get("transcript", []) or []
        conversation.transcript = [
            TranscriptMessage(
                role=_normalize_role(turn.get("role", "")),
                content=turn.get("message") or turn.get("text") or "",
            )
            for turn in raw_transcript
            if turn.get("message") or turn.get("text")
        ]

        analysis = data.get("analysis", {}) or {}
        conversation.summary = analysis.get("transcript_summary") or analysis.get("summary")
        conversation.sentiment = analysis.get("call_successful")
        conversation.customer_phone = customer_phone
        conversation.customer_name = dynamic_vars.get("caller_name") or conversation.customer_name
        conversation.status = ConversationStatus.COMPLETED
        conversation.ended_at = datetime.now(UTC)
        conversation.metadata = {**conversation.metadata, **metadata}

        return await self._repo.update(conversation)
