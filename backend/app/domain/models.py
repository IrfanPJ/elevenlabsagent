"""Core domain entities (persistence-agnostic).

These models represent the business objects manipulated by services and
repositories. They are independent of any API or storage technology so the
same definitions can back an in-memory repository today and a Supabase-backed
repository in the future without churn in the service layer.
"""
from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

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


def _now() -> datetime:
    return datetime.now(UTC)


def _new_id() -> str:
    return str(uuid.uuid4())


class Member(BaseModel):
    id: str = Field(default_factory=_new_id)
    full_name: str
    email: str | None = None
    phone: str
    membership_status: MembershipStatus = MembershipStatus.ACTIVE
    plan: str | None = None
    joined_at: datetime = Field(default_factory=_now)
    metadata: dict[str, Any] = Field(default_factory=dict)


class Lead(BaseModel):
    id: str = Field(default_factory=_new_id)
    full_name: str
    phone: str
    email: str | None = None
    source: str = "voice_agent"
    status: LeadStatus = LeadStatus.NEW
    notes: str | None = None
    conversation_id: str | None = None
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(default_factory=_now)


class Appointment(BaseModel):
    id: str = Field(default_factory=_new_id)
    customer_name: str
    phone: str
    email: str | None = None
    service: str
    start_time: datetime
    end_time: datetime
    status: AppointmentStatus = AppointmentStatus.SCHEDULED
    notes: str | None = None
    conversation_id: str | None = None
    calendar_event_id: str | None = None
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(default_factory=_now)


class TranscriptMessage(BaseModel):
    role: MessageRole
    content: str
    timestamp: datetime = Field(default_factory=_now)


class ToolExecution(BaseModel):
    id: str = Field(default_factory=_new_id)
    conversation_id: str
    tool_name: str
    parameters: dict[str, Any] = Field(default_factory=dict)
    result: dict[str, Any] = Field(default_factory=dict)
    status: ToolExecutionStatus = ToolExecutionStatus.SUCCESS
    error_message: str | None = None
    duration_ms: float = 0.0
    executed_at: datetime = Field(default_factory=_now)


class Call(BaseModel):
    id: str = Field(default_factory=_new_id)
    twilio_call_sid: str | None = None
    elevenlabs_conversation_id: str | None = None
    agent_id: str | None = None
    from_number: str
    to_number: str
    direction: CallDirection = CallDirection.INBOUND
    status: CallStatus = CallStatus.IN_PROGRESS
    started_at: datetime = Field(default_factory=_now)
    ended_at: datetime | None = None
    duration_seconds: int | None = None
    recording_url: str | None = None
    created_at: datetime = Field(default_factory=_now)


class Conversation(BaseModel):
    id: str = Field(default_factory=_new_id)
    call_id: str
    elevenlabs_conversation_id: str | None = None
    status: ConversationStatus = ConversationStatus.ACTIVE
    transcript: list[TranscriptMessage] = Field(default_factory=list)
    summary: str | None = None
    sentiment: str | None = None
    customer_name: str | None = None
    customer_phone: str | None = None
    lead_id: str | None = None
    appointment_id: str | None = None
    started_at: datetime = Field(default_factory=_now)
    ended_at: datetime | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class FAQEntry(BaseModel):
    id: str = Field(default_factory=_new_id)
    question: str
    answer: str
    category: str = "general"
    keywords: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(default_factory=_now)
