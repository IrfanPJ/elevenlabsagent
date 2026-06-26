"""Domain model -> API schema mapping helpers."""
from __future__ import annotations

from app.domain.models import Appointment, Call, Conversation, FAQEntry, Lead, ToolExecution
from app.domain.schemas import (
    AppointmentResponse,
    CallResponse,
    ConversationResponse,
    ConversationSummary,
    FAQResponse,
    LeadResponse,
    ToolExecutionResponse,
    TranscriptMessageResponse,
)


def lead_to_response(lead: Lead) -> LeadResponse:
    return LeadResponse(**lead.model_dump())


def appointment_to_response(appointment: Appointment) -> AppointmentResponse:
    return AppointmentResponse(**appointment.model_dump())


def call_to_response(call: Call) -> CallResponse:
    return CallResponse(**call.model_dump())


def faq_to_response(entry: FAQEntry) -> FAQResponse:
    return FAQResponse(**entry.model_dump())


def tool_execution_to_response(execution: ToolExecution) -> ToolExecutionResponse:
    return ToolExecutionResponse(**execution.model_dump())


def conversation_to_response(conversation: Conversation) -> ConversationResponse:
    return ConversationResponse(
        id=conversation.id,
        call_id=conversation.call_id,
        elevenlabs_conversation_id=conversation.elevenlabs_conversation_id,
        status=conversation.status,
        transcript=[TranscriptMessageResponse(**m.model_dump()) for m in conversation.transcript],
        summary=conversation.summary,
        sentiment=conversation.sentiment,
        customer_name=conversation.customer_name,
        customer_phone=conversation.customer_phone,
        lead_id=conversation.lead_id,
        appointment_id=conversation.appointment_id,
        started_at=conversation.started_at,
        ended_at=conversation.ended_at,
    )


def conversation_to_summary(conversation: Conversation, tool_execution_count: int) -> ConversationSummary:
    return ConversationSummary(
        id=conversation.id,
        call_id=conversation.call_id,
        status=conversation.status,
        summary=conversation.summary,
        customer_name=conversation.customer_name,
        customer_phone=conversation.customer_phone,
        started_at=conversation.started_at,
        ended_at=conversation.ended_at,
        message_count=len(conversation.transcript),
        tool_execution_count=tool_execution_count,
    )
