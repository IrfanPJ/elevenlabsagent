from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_conversation_service
from app.core.security import get_current_subject
from app.domain.enums import ConversationStatus
from app.domain.mappers import conversation_to_response, conversation_to_summary, tool_execution_to_response
from app.domain.schemas import (
    ConversationResponse,
    ConversationSummary,
    PaginatedResponse,
    ToolExecutionResponse,
)
from app.services.conversation_service import ConversationService

router = APIRouter(prefix="/conversations", tags=["conversations"], dependencies=[Depends(get_current_subject)])


@router.get("", response_model=PaginatedResponse[ConversationSummary])
async def list_conversations(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=200),
    status: ConversationStatus | None = None,
    search: str | None = None,
    conversation_service: ConversationService = Depends(get_conversation_service),
) -> PaginatedResponse[ConversationSummary]:
    offset = (page - 1) * page_size
    conversations, total = await conversation_service.list_conversations(
        status=status, search=search, offset=offset, limit=page_size
    )
    summaries = []
    for conversation in conversations:
        tool_executions = await conversation_service.tool_executions_for(conversation.id)
        summaries.append(conversation_to_summary(conversation, len(tool_executions)))
    return PaginatedResponse.create(summaries, total, page, page_size)


@router.get("/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: str,
    conversation_service: ConversationService = Depends(get_conversation_service),
) -> ConversationResponse:
    conversation = await conversation_service.get(conversation_id)
    return conversation_to_response(conversation)


@router.get("/{conversation_id}/tool-executions", response_model=list[ToolExecutionResponse])
async def get_conversation_tool_executions(
    conversation_id: str,
    conversation_service: ConversationService = Depends(get_conversation_service),
) -> list[ToolExecutionResponse]:
    executions = await conversation_service.tool_executions_for(conversation_id)
    return [tool_execution_to_response(e) for e in executions]
