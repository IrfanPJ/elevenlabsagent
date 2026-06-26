"""Abstract repository interfaces.

Concrete implementations live under `repositories/memory` (default, used in
development and tests) and `repositories/supabase` (future production-grade
persistence backend). Services depend only on these abstractions, never on
concrete implementations, so the storage backend can be swapped via
dependency injection without touching business logic.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from app.domain.models import (
    Appointment,
    Call,
    Conversation,
    FAQEntry,
    Lead,
    Member,
    ToolExecution,
)

T = TypeVar("T")


class AbstractRepository(ABC, Generic[T]):
    """Generic CRUD contract shared by all entity repositories."""

    @abstractmethod
    async def get(self, entity_id: str) -> T | None: ...

    @abstractmethod
    async def list(self, *, offset: int = 0, limit: int = 20) -> tuple[list[T], int]: ...

    @abstractmethod
    async def create(self, entity: T) -> T: ...

    @abstractmethod
    async def update(self, entity: T) -> T: ...

    @abstractmethod
    async def delete(self, entity_id: str) -> bool: ...


class MemberRepository(AbstractRepository[Member]):
    @abstractmethod
    async def get_by_phone(self, phone: str) -> Member | None: ...


class LeadRepository(AbstractRepository[Lead]):
    @abstractmethod
    async def get_by_phone(self, phone: str) -> Lead | None: ...

    @abstractmethod
    async def list_filtered(
        self,
        *,
        status: str | None = None,
        search: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[Lead], int]: ...


class AppointmentRepository(AbstractRepository[Appointment]):
    @abstractmethod
    async def list_filtered(
        self,
        *,
        status: str | None = None,
        search: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[Appointment], int]: ...

    @abstractmethod
    async def find_active_by_phone(self, phone: str) -> list[Appointment]: ...


class CallRepository(AbstractRepository[Call]):
    @abstractmethod
    async def get_by_twilio_sid(self, sid: str) -> Call | None: ...

    @abstractmethod
    async def get_by_elevenlabs_conversation_id(self, conversation_id: str) -> Call | None: ...

    @abstractmethod
    async def list_filtered(
        self,
        *,
        status: str | None = None,
        search: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[Call], int]: ...


class ConversationRepository(AbstractRepository[Conversation]):
    @abstractmethod
    async def get_by_call_id(self, call_id: str) -> Conversation | None: ...

    @abstractmethod
    async def get_by_elevenlabs_conversation_id(self, conversation_id: str) -> Conversation | None: ...

    @abstractmethod
    async def list_filtered(
        self,
        *,
        status: str | None = None,
        search: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[Conversation], int]: ...


class ToolExecutionRepository(AbstractRepository[ToolExecution]):
    @abstractmethod
    async def list_by_conversation(self, conversation_id: str) -> list[ToolExecution]: ...

    @abstractmethod
    async def list_recent(self, *, offset: int = 0, limit: int = 20) -> tuple[list[ToolExecution], int]: ...


class FAQRepository(AbstractRepository[FAQEntry]):
    @abstractmethod
    async def search(self, query: str, *, limit: int = 5) -> list[FAQEntry]: ...
