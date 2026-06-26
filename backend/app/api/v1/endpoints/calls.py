from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_call_service, get_conversation_service
from app.core.security import get_current_subject
from app.domain.enums import CallStatus
from app.domain.mappers import call_to_response, conversation_to_response, tool_execution_to_response
from app.domain.schemas import CallDetailResponse, CallResponse, PaginatedResponse
from app.services.call_service import CallService
from app.services.conversation_service import ConversationService

router = APIRouter(prefix="/calls", tags=["calls"], dependencies=[Depends(get_current_subject)])


@router.get("", response_model=PaginatedResponse[CallResponse])
async def list_calls(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=200),
    status: CallStatus | None = None,
    search: str | None = None,
    call_service: CallService = Depends(get_call_service),
) -> PaginatedResponse[CallResponse]:
    offset = (page - 1) * page_size
    calls, total = await call_service.list_calls(status=status, search=search, offset=offset, limit=page_size)
    return PaginatedResponse.create([call_to_response(c) for c in calls], total, page, page_size)


@router.get("/{call_id}", response_model=CallDetailResponse)
async def get_call(
    call_id: str,
    call_service: CallService = Depends(get_call_service),
    conversation_service: ConversationService = Depends(get_conversation_service),
) -> CallDetailResponse:
    call = await call_service.get(call_id)
    conversation = await conversation_service.get_by_call_id(call_id)
    tool_executions = await conversation_service.tool_executions_for(conversation.id) if conversation else []

    return CallDetailResponse(
        **call_to_response(call).model_dump(),
        conversation=conversation_to_response(conversation) if conversation else None,
        tool_executions=[tool_execution_to_response(t) for t in tool_executions],
    )
