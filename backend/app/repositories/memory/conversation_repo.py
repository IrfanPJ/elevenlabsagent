from __future__ import annotations

import builtins

from app.domain.models import Conversation
from app.repositories.base import ConversationRepository
from app.repositories.memory._store import InMemoryStore


class InMemoryConversationRepository(ConversationRepository):
    def __init__(self) -> None:
        self._store: InMemoryStore[Conversation] = InMemoryStore(id_getter=lambda c: c.id)

    async def get(self, entity_id: str) -> Conversation | None:
        return await self._store.get(entity_id)

    async def list(self, *, offset: int = 0, limit: int = 20) -> tuple[builtins.list[Conversation], int]:
        return await self._store.list(offset=offset, limit=limit)

    async def create(self, entity: Conversation) -> Conversation:
        return await self._store.create(entity)

    async def update(self, entity: Conversation) -> Conversation:
        return await self._store.update(entity)

    async def delete(self, entity_id: str) -> bool:
        return await self._store.delete(entity_id)

    async def get_by_call_id(self, call_id: str) -> Conversation | None:
        for conv in await self._store.all_values():
            if conv.call_id == call_id:
                return conv
        return None

    async def get_by_elevenlabs_conversation_id(self, conversation_id: str) -> Conversation | None:
        for conv in await self._store.all_values():
            if conv.elevenlabs_conversation_id == conversation_id:
                return conv
        return None

    async def list_filtered(
        self,
        *,
        status: str | None = None,
        search: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[builtins.list[Conversation], int]:
        values = await self._store.all_values()
        if status:
            values = [v for v in values if v.status == status]
        if search:
            needle = search.lower()
            values = [
                v
                for v in values
                if (v.customer_name and needle in v.customer_name.lower())
                or (v.customer_phone and needle in v.customer_phone)
                or (v.summary and needle in v.summary.lower())
            ]
        values = sorted(values, key=lambda v: v.started_at, reverse=True)
        return InMemoryStore.paginate(values, offset=offset, limit=limit)
