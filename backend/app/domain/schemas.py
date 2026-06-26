"""API-facing request/response schemas (DTOs).

Kept separate from `domain.models` so the wire format of the API can evolve
independently from internal business entities.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

from app.domain.enums import (
    AppointmentStatus,
    CallDirection,
    CallStatus,
    ConversationStatus,
    LeadStatus,
    MembershipStatus,
    MessageRole,
    ToolExecutionStatus,
)

T = TypeVar("T")


# --- Generic pagination ---


class PaginationParams(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=200)


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int
    total_pages: int

    @classmethod
    def create(cls, items: list[T], total: int, page: int, page_size: int) -> PaginatedResponse[T]:
        total_pages = (total + page_size - 1) // page_size if page_size else 0
        return cls(items=items, total=total, page=page, page_size=page_size, total_pages=total_pages)


# --- Auth ---


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in_minutes: int


# --- Member ---


class MemberResponse(BaseModel):
    id: str
    full_name: str
    email: str | None
    phone: str
    membership_status: MembershipStatus
    plan: str | None
    joined_at: datetime


# --- Lead ---


class CreateLeadRequest(BaseModel):
    full_name: str = Field(min_length=1, max_length=200)
    phone: str = Field(min_length=3, max_length=32)
    email: str | None = None
    source: str = "voice_agent"
    notes: str | None = None
    conversation_id: str | None = None


class UpdateLeadRequest(BaseModel):
    status: LeadStatus | None = None
    notes: str | None = None


class LeadResponse(BaseModel):
    id: str
    full_name: str
    phone: str
    email: str | None
    source: str
    status: LeadStatus
    notes: str | None
    conversation_id: str | None
    created_at: datetime
    updated_at: datetime


# --- Appointment ---


class BookAppointmentRequest(BaseModel):
    customer_name: str = Field(min_length=1, max_length=200)
    phone: str = Field(min_length=3, max_length=32)
    email: str | None = None
    service: str = Field(min_length=1, max_length=200)
    start_time: datetime
    end_time: datetime
    notes: str | None = None
    conversation_id: str | None = None


class CancelAppointmentRequest(BaseModel):
    appointment_id: str | None = None
    phone: str | None = None
    reason: str | None = None


class AppointmentResponse(BaseModel):
    id: str
    customer_name: str
    phone: str
    email: str | None
    service: str
    start_time: datetime
    end_time: datetime
    status: AppointmentStatus
    notes: str | None
    conversation_id: str | None
    calendar_event_id: str | None
    created_at: datetime
    updated_at: datetime


# --- FAQ ---


class FAQResponse(BaseModel):
    id: str
    question: str
    answer: str
    category: str
    keywords: list[str]


class CreateFAQRequest(BaseModel):
    question: str
    answer: str
    category: str = "general"
    keywords: list[str] = Field(default_factory=list)


# --- Transcript / Tool execution ---


class TranscriptMessageResponse(BaseModel):
    role: MessageRole
    content: str
    timestamp: datetime


class ToolExecutionResponse(BaseModel):
    id: str
    conversation_id: str
    tool_name: str
    parameters: dict[str, Any]
    result: dict[str, Any]
    status: ToolExecutionStatus
    error_message: str | None
    duration_ms: float
    executed_at: datetime


# --- Conversation / Call ---


class ConversationResponse(BaseModel):
    id: str
    call_id: str
    elevenlabs_conversation_id: str | None
    status: ConversationStatus
    transcript: list[TranscriptMessageResponse]
    summary: str | None
    sentiment: str | None
    customer_name: str | None
    customer_phone: str | None
    lead_id: str | None
    appointment_id: str | None
    started_at: datetime
    ended_at: datetime | None


class ConversationSummary(BaseModel):
    """Lightweight conversation projection used in list views."""

    id: str
    call_id: str
    status: ConversationStatus
    summary: str | None
    customer_name: str | None
    customer_phone: str | None
    started_at: datetime
    ended_at: datetime | None
    message_count: int
    tool_execution_count: int


class CallResponse(BaseModel):
    id: str
    twilio_call_sid: str | None
    elevenlabs_conversation_id: str | None
    agent_id: str | None
    from_number: str
    to_number: str
    direction: CallDirection
    status: CallStatus
    started_at: datetime
    ended_at: datetime | None
    duration_seconds: int | None
    recording_url: str | None


class CallDetailResponse(CallResponse):
    conversation: ConversationResponse | None
    tool_executions: list[ToolExecutionResponse]


# --- Analytics ---


class AnalyticsOverview(BaseModel):
    total_calls: int
    completed_calls: int
    failed_calls: int
    average_duration_seconds: float
    total_leads: int
    converted_leads: int
    total_appointments: int
    cancelled_appointments: int
    total_tool_executions: int
    tool_success_rate: float


class TimeSeriesPoint(BaseModel):
    date: str
    calls: int
    leads: int
    appointments: int


class AnalyticsTimeSeries(BaseModel):
    points: list[TimeSeriesPoint]


# --- ElevenLabs webhook (tool calls) ---


class ToolCallRequest(BaseModel):
    """Normalized payload for an ElevenLabs server-tool invocation."""

    tool_name: str
    parameters: dict[str, Any] = Field(default_factory=dict)
    conversation_id: str | None = None
    call_id: str | None = None


class ToolCallResponse(BaseModel):
    success: bool
    result: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None


# --- ElevenLabs post-call webhook (loosely typed upstream payload) ---


class ElevenLabsPostCallWebhook(BaseModel):
    type: str
    data: dict[str, Any]
