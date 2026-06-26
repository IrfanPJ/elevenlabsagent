"""Pytest fixtures shared across the backend test suite.

Required environment variables are set at module import time (before any
`app.*` module is imported by a test) so `Settings()` validation succeeds.
"""
from __future__ import annotations

import os

os.environ.setdefault("SECRET_KEY", "test-secret-key-not-for-production")
os.environ.setdefault("ENVIRONMENT", "development")
os.environ.setdefault("ADMIN_USERNAME", "admin")
# bcrypt hash of "changeme"
os.environ.setdefault(
    "ADMIN_PASSWORD_HASH", "$2b$12$9vnwK9Z23B3rj1xfjl8Keu79yFhEk61CTlOqnJYKtgSbzr66XDZDG"
)
os.environ.setdefault("TWILIO_VALIDATE_SIGNATURE", "false")
os.environ.setdefault("ELEVENLABS_WEBHOOK_SECRET", "")
os.environ.setdefault("TWILIO_ACCOUNT_SID", "ACtest")
os.environ.setdefault("TWILIO_AUTH_TOKEN", "test-auth-token")

import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.domain.models import Member
from app.main import app
from app.repositories.memory.appointment_repo import InMemoryAppointmentRepository
from app.repositories.memory.call_repo import InMemoryCallRepository
from app.repositories.memory.conversation_repo import InMemoryConversationRepository
from app.repositories.memory.faq_repo import InMemoryFAQRepository
from app.repositories.memory.lead_repo import InMemoryLeadRepository
from app.repositories.memory.member_repo import InMemoryMemberRepository
from app.repositories.memory.seed import seed_memory_repositories
from app.repositories.memory.tool_execution_repo import InMemoryToolExecutionRepository
from app.services.appointment_service import AppointmentService
from app.services.call_service import CallService
from app.services.faq_service import FAQService
from app.services.lead_service import LeadService
from app.services.member_service import MemberService
from app.services.twilio_service import TwilioService


@pytest.fixture
def settings():
    get_settings.cache_clear()
    return get_settings()


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def auth_headers(client):
    response = client.post("/api/v1/auth/login", json={"username": "admin", "password": "changeme"})
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def repos():
    return {
        "members": InMemoryMemberRepository(),
        "leads": InMemoryLeadRepository(),
        "appointments": InMemoryAppointmentRepository(),
        "calls": InMemoryCallRepository(),
        "conversations": InMemoryConversationRepository(),
        "tool_executions": InMemoryToolExecutionRepository(),
        "faqs": InMemoryFAQRepository(),
    }


@pytest.fixture
def member_service(repos):
    return MemberService(repos["members"])


@pytest.fixture
def lead_service(repos):
    return LeadService(repos["leads"])


@pytest.fixture
def appointment_service(repos):
    return AppointmentService(repos["appointments"])


@pytest.fixture
def faq_service(repos):
    return FAQService(repos["faqs"])


@pytest.fixture
def call_service(repos):
    return CallService(repos["calls"])


@pytest.fixture
def twilio_service(settings):
    return TwilioService(settings)


@pytest.fixture
async def seeded_member(repos) -> Member:
    member = Member(full_name="Test User", phone="+15550001111", email="test@example.com")
    return await repos["members"].create(member)


@pytest.fixture
async def seeded_faq(repos):
    await seed_memory_repositories(repos["faqs"], repos["members"])
    return repos["faqs"]


@pytest.fixture
def tool_context(member_service, lead_service, appointment_service, faq_service, call_service, twilio_service):
    from app.tools.base import ToolContext

    return ToolContext(
        conversation_id="conv-1",
        call_id="call-1",
        member_service=member_service,
        lead_service=lead_service,
        appointment_service=appointment_service,
        faq_service=faq_service,
        call_service=call_service,
        twilio_service=twilio_service,
    )
