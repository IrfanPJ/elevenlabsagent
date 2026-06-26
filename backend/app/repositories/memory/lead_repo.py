from __future__ import annotations

import builtins
from datetime import UTC, datetime

from app.domain.models import Lead
from app.repositories.base import LeadRepository
from app.repositories.memory._store import InMemoryStore


class InMemoryLeadRepository(LeadRepository):
    def __init__(self) -> None:
        self._store: InMemoryStore[Lead] = InMemoryStore(id_getter=lambda lead: lead.id)

    async def get(self, entity_id: str) -> Lead | None:
        return await self._store.get(entity_id)

    async def list(self, *, offset: int = 0, limit: int = 20) -> tuple[builtins.list[Lead], int]:
        return await self._store.list(offset=offset, limit=limit)

    async def create(self, entity: Lead) -> Lead:
        return await self._store.create(entity)

    async def update(self, entity: Lead) -> Lead:
        entity.updated_at = datetime.now(UTC)
        return await self._store.update(entity)

    async def delete(self, entity_id: str) -> bool:
        return await self._store.delete(entity_id)

    async def get_by_phone(self, phone: str) -> Lead | None:
        for lead in await self._store.all_values():
            if lead.phone == phone:
                return lead
        return None

    async def list_filtered(
        self,
        *,
        status: str | None = None,
        search: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[builtins.list[Lead], int]:
        values = await self._store.all_values()
        if status:
            values = [v for v in values if v.status == status]
        if search:
            needle = search.lower()
            values = [
                v
                for v in values
                if needle in v.full_name.lower() or needle in v.phone or (v.email and needle in v.email.lower())
            ]
        values = sorted(values, key=lambda v: v.created_at, reverse=True)
        return InMemoryStore.paginate(values, offset=offset, limit=limit)
