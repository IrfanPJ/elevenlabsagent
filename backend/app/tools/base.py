"""Base abstractions for the modular ElevenLabs tool system.

Each tool the conversational agent can invoke (get_member, create_lead,
book_appointment, ...) is a small, independently testable class implementing
`Tool`. Tools receive a `ToolContext` carrying request-scoped service
instances and call/conversation identifiers, never the raw HTTP request --
this keeps tools decoupled from the transport layer (FastAPI) and easy to
unit test.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

from app.services.appointment_service import AppointmentService
from app.services.call_service import CallService
from app.services.faq_service import FAQService
from app.services.lead_service import LeadService
from app.services.member_service import MemberService
from app.services.twilio_service import TwilioService


@dataclass
class ToolContext:
    """Request-scoped dependencies and call metadata available to tools."""

    conversation_id: str | None
    call_id: str | None
    member_service: MemberService
    lead_service: LeadService
    appointment_service: AppointmentService
    faq_service: FAQService
    call_service: CallService
    twilio_service: TwilioService


class Tool(ABC):
    """Contract for a single callable tool exposed to the ElevenLabs agent."""

    name: str
    description: str = ""

    @abstractmethod
    async def run(self, parameters: dict[str, Any], context: ToolContext) -> dict[str, Any]:
        """Execute the tool and return a JSON-serializable result."""
        raise NotImplementedError
