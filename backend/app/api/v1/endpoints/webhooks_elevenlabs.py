"""ElevenLabs webhooks: live server-tool invocations and the post-call
transcription/summary callback."""
from __future__ import annotations

import logging
import time

from fastapi import APIRouter, Depends, Header, Request, Response, status

from app.api.deps import (
    get_appointment_service,
    get_call_service,
    get_conversation_service,
    get_faq_service,
    get_lead_service,
    get_member_service,
    get_tool_registry,
    get_twilio_service,
)
from app.core.config import Settings, get_settings
from app.core.exceptions import AppError
from app.core.security import verify_elevenlabs_signature, verify_webhook_secret
from app.domain.enums import ToolExecutionStatus
from app.domain.schemas import ToolCallResponse
from app.services.appointment_service import AppointmentService
from app.services.call_service import CallService
from app.services.conversation_service import ConversationService
from app.services.faq_service import FAQService
from app.services.lead_service import LeadService
from app.services.member_service import MemberService
from app.services.twilio_service import TwilioService
from app.tools.base import ToolContext
from app.tools.registry import ToolRegistry

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/webhooks/elevenlabs", tags=["webhooks"])


@router.post(
    "/tools/{tool_name}",
    response_model=ToolCallResponse,
    dependencies=[Depends(verify_webhook_secret)],
)
async def invoke_tool(
    tool_name: str,
    request: Request,
    member_service: MemberService = Depends(get_member_service),
    lead_service: LeadService = Depends(get_lead_service),
    appointment_service: AppointmentService = Depends(get_appointment_service),
    faq_service: FAQService = Depends(get_faq_service),
    call_service: CallService = Depends(get_call_service),
    conversation_service: ConversationService = Depends(get_conversation_service),
    twilio_service: TwilioService = Depends(get_twilio_service),
    tool_registry: ToolRegistry = Depends(get_tool_registry),
) -> ToolCallResponse:
    """Generic dispatch endpoint for ElevenLabs server tools.

    Configure each tool's webhook URL in the ElevenLabs dashboard as
    `POST /api/v1/webhooks/elevenlabs/tools/<tool_name>`, with the tool's
    parameters as the JSON body. Optionally include `conversation_id` as a
    body field (mapped from the `{{system__conversation_id}}` dynamic
    variable) so the call can be linked to a conversation/audit trail before
    the post-call webhook fires.
    """
    body = await request.json()
    parameters = dict(body)
    elevenlabs_conversation_id = parameters.pop("conversation_id", None)

    conversation_id: str | None = None
    call_id: str | None = None
    if elevenlabs_conversation_id:
        conversation = await conversation_service.get_or_create_active_for_elevenlabs(
            elevenlabs_conversation_id, call_service
        )
        conversation_id = conversation.id
        call_id = conversation.call_id

    context = ToolContext(
        conversation_id=conversation_id,
        call_id=call_id,
        member_service=member_service,
        lead_service=lead_service,
        appointment_service=appointment_service,
        faq_service=faq_service,
        call_service=call_service,
        twilio_service=twilio_service,
    )

    start = time.perf_counter()
    try:
        result = await tool_registry.dispatch(tool_name, parameters, context)
        duration_ms = (time.perf_counter() - start) * 1000
        if conversation_id:
            await conversation_service.record_tool_execution(
                conversation_id=conversation_id,
                tool_name=tool_name,
                parameters=parameters,
                result=result,
                status=ToolExecutionStatus.SUCCESS,
                error_message=None,
                duration_ms=duration_ms,
            )
        return ToolCallResponse(success=True, result=result)
    except AppError as exc:
        duration_ms = (time.perf_counter() - start) * 1000
        logger.warning("tool_execution_failed", extra={"tool_name": tool_name, "error": exc.message})
        if conversation_id:
            await conversation_service.record_tool_execution(
                conversation_id=conversation_id,
                tool_name=tool_name,
                parameters=parameters,
                result={},
                status=ToolExecutionStatus.ERROR,
                error_message=exc.message,
                duration_ms=duration_ms,
            )
        return ToolCallResponse(success=False, error=exc.message)


@router.post("/post-call", status_code=status.HTTP_200_OK, response_model=None)
async def post_call_webhook(
    request: Request,
    elevenlabs_signature: str | None = Header(default=None, alias="ElevenLabs-Signature"),
    settings: Settings = Depends(get_settings),
    conversation_service: ConversationService = Depends(get_conversation_service),
    call_service: CallService = Depends(get_call_service),
) -> dict | Response:
    """Receives the post-call transcription/analysis webhook from ElevenLabs."""
    raw_body = await request.body()

    if settings.ELEVENLABS_WEBHOOK_SECRET and not verify_elevenlabs_signature(
        raw_body, elevenlabs_signature, settings.ELEVENLABS_WEBHOOK_SECRET
    ):
        return Response(status_code=status.HTTP_401_UNAUTHORIZED)

    payload = await request.json()
    if payload.get("type") not in (None, "post_call_transcription"):
        # Other event types (e.g. post_call_audio) are not handled yet.
        return {"received": True, "processed": False}

    conversation = await conversation_service.ingest_post_call_webhook(payload, call_service)
    return {"received": True, "processed": True, "conversation_id": conversation.id}
