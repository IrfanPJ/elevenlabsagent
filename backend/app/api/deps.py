"""FastAPI dependency-injection wiring.

Singletons (HTTP clients, the tool registry, the repository container) live
on `app.state` and are created once during the app's lifespan. Per-request
service instances are thin, stateless wrappers constructed from those
singletons via `Depends`, which keeps the API layer decoupled from concrete
repository/service implementations (constructor injection, Dependency
Inversion Principle).
"""
from __future__ import annotations

from fastapi import Depends, Request

from app.core.config import Settings, get_settings
from app.repositories.factory import RepositoryContainer, get_repository_container
from app.services.analytics_service import AnalyticsService
from app.services.appointment_service import AppointmentService
from app.services.auth_service import AuthService
from app.services.call_service import CallService
from app.services.conversation_service import ConversationService
from app.services.elevenlabs_client import ElevenLabsClient
from app.services.faq_service import FAQService
from app.services.lead_service import LeadService
from app.services.member_service import MemberService
from app.services.twilio_service import TwilioService
from app.tools.registry import ToolRegistry


def get_repos() -> RepositoryContainer:
    return get_repository_container()


def get_elevenlabs_client(request: Request) -> ElevenLabsClient:
    return request.app.state.elevenlabs_client


def get_twilio_service(request: Request) -> TwilioService:
    return request.app.state.twilio_service


def get_tool_registry(request: Request) -> ToolRegistry:
    return request.app.state.tool_registry


def get_member_service(repos: RepositoryContainer = Depends(get_repos)) -> MemberService:
    return MemberService(repos.members)


def get_lead_service(repos: RepositoryContainer = Depends(get_repos)) -> LeadService:
    return LeadService(repos.leads)


def get_appointment_service(repos: RepositoryContainer = Depends(get_repos)) -> AppointmentService:
    return AppointmentService(repos.appointments)


def get_faq_service(repos: RepositoryContainer = Depends(get_repos)) -> FAQService:
    return FAQService(repos.faqs)


def get_call_service(repos: RepositoryContainer = Depends(get_repos)) -> CallService:
    return CallService(repos.calls)


def get_conversation_service(repos: RepositoryContainer = Depends(get_repos)) -> ConversationService:
    return ConversationService(repos.conversations, repos.tool_executions)


def get_analytics_service(repos: RepositoryContainer = Depends(get_repos)) -> AnalyticsService:
    return AnalyticsService(repos.calls, repos.leads, repos.appointments, repos.tool_executions)


def get_auth_service(settings: Settings = Depends(get_settings)) -> AuthService:
    return AuthService(settings)
