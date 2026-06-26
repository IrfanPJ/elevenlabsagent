"""Repository container + factory.

Builds the concrete repository implementations for the configured backend
(`memory` by default, `supabase` for production) and exposes them as a single
container that the dependency-injection layer can hand to services.
"""
from __future__ import annotations

from dataclasses import dataclass

from app.core.config import Settings, get_settings
from app.repositories.base import (
    AppointmentRepository,
    CallRepository,
    ConversationRepository,
    FAQRepository,
    LeadRepository,
    MemberRepository,
    ToolExecutionRepository,
)


@dataclass(frozen=True)
class RepositoryContainer:
    members: MemberRepository
    leads: LeadRepository
    appointments: AppointmentRepository
    calls: CallRepository
    conversations: ConversationRepository
    tool_executions: ToolExecutionRepository
    faqs: FAQRepository


def _build_memory_container() -> RepositoryContainer:
    from app.repositories.memory.appointment_repo import InMemoryAppointmentRepository
    from app.repositories.memory.call_repo import InMemoryCallRepository
    from app.repositories.memory.conversation_repo import InMemoryConversationRepository
    from app.repositories.memory.faq_repo import InMemoryFAQRepository
    from app.repositories.memory.lead_repo import InMemoryLeadRepository
    from app.repositories.memory.member_repo import InMemoryMemberRepository
    from app.repositories.memory.tool_execution_repo import InMemoryToolExecutionRepository

    return RepositoryContainer(
        members=InMemoryMemberRepository(),
        leads=InMemoryLeadRepository(),
        appointments=InMemoryAppointmentRepository(),
        calls=InMemoryCallRepository(),
        conversations=InMemoryConversationRepository(),
        tool_executions=InMemoryToolExecutionRepository(),
        faqs=InMemoryFAQRepository(),
    )


async def _build_supabase_container(settings: Settings) -> RepositoryContainer:
    from app.repositories.supabase.appointment_repo import SupabaseAppointmentRepository
    from app.repositories.supabase.call_repo import SupabaseCallRepository
    from app.repositories.supabase.client import get_async_supabase_client
    from app.repositories.supabase.conversation_repo import SupabaseConversationRepository
    from app.repositories.supabase.faq_repo import SupabaseFAQRepository
    from app.repositories.supabase.lead_repo import SupabaseLeadRepository
    from app.repositories.supabase.member_repo import SupabaseMemberRepository
    from app.repositories.supabase.tool_execution_repo import SupabaseToolExecutionRepository

    client = await get_async_supabase_client(settings)
    return RepositoryContainer(
        members=SupabaseMemberRepository(client),
        leads=SupabaseLeadRepository(client),
        appointments=SupabaseAppointmentRepository(client),
        calls=SupabaseCallRepository(client),
        conversations=SupabaseConversationRepository(client),
        tool_executions=SupabaseToolExecutionRepository(client),
        faqs=SupabaseFAQRepository(client),
    )


_container: RepositoryContainer | None = None


async def init_repository_container() -> RepositoryContainer:
    """Builds (once) and caches the repository container for the process."""
    global _container
    if _container is not None:
        return _container

    settings = get_settings()
    if settings.REPOSITORY_BACKEND == "supabase":
        _container = await _build_supabase_container(settings)
    else:
        _container = _build_memory_container()

        if settings.ENVIRONMENT == "development":
            from app.repositories.memory.seed import seed_memory_repositories

            await seed_memory_repositories(_container.faqs, _container.members)

    return _container


def get_repository_container() -> RepositoryContainer:
    """Synchronous accessor for use in FastAPI `Depends`.

    Requires `init_repository_container()` to have been awaited during app
    startup (handled by the lifespan hook in `app.main`).
    """
    if _container is None:
        raise RuntimeError("Repository container not initialized. Call init_repository_container() at startup.")
    return _container
