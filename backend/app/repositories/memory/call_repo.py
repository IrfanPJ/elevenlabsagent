from __future__ import annotations

import builtins

from app.domain.models import Call
from app.repositories.base import CallRepository
from app.repositories.memory._store import InMemoryStore


class InMemoryCallRepository(CallRepository):
    def __init__(self) -> None:
        self._store: InMemoryStore[Call] = InMemoryStore(id_getter=lambda c: c.id)

    async def get(self, entity_id: str) -> Call | None:
        return await self._store.get(entity_id)

    async def list(self, *, offset: int = 0, limit: int = 20) -> tuple[builtins.list[Call], int]:
        return await self._store.list(offset=offset, limit=limit)

    async def create(self, entity: Call) -> Call:
        return await self._store.create(entity)

    async def update(self, entity: Call) -> Call:
        return await self._store.update(entity)

    async def delete(self, entity_id: str) -> bool:
        return await self._store.delete(entity_id)

    async def get_by_twilio_sid(self, sid: str) -> Call | None:
        for call in await self._store.all_values():
            if call.twilio_call_sid == sid:
                return call
        return None

    async def get_by_elevenlabs_conversation_id(self, conversation_id: str) -> Call | None:
        for call in await self._store.all_values():
            if call.elevenlabs_conversation_id == conversation_id:
                return call
        return None

    async def list_filtered(
        self,
        *,
        status: str | None = None,
        search: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[builtins.list[Call], int]:
        values = await self._store.all_values()
        if status:
            values = [v for v in values if v.status == status]
        if search:
            needle = search.lower()
            values = [v for v in values if needle in v.from_number or needle in v.to_number]
        values = sorted(values, key=lambda v: v.started_at, reverse=True)
        return InMemoryStore.paginate(values, offset=offset, limit=limit)
