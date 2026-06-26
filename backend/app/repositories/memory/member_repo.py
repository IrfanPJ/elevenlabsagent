from __future__ import annotations

import builtins

from app.domain.models import Member
from app.repositories.base import MemberRepository
from app.repositories.memory._store import InMemoryStore


class InMemoryMemberRepository(MemberRepository):
    def __init__(self) -> None:
        self._store: InMemoryStore[Member] = InMemoryStore(id_getter=lambda m: m.id)

    async def get(self, entity_id: str) -> Member | None:
        return await self._store.get(entity_id)

    async def list(self, *, offset: int = 0, limit: int = 20) -> tuple[builtins.list[Member], int]:
        return await self._store.list(offset=offset, limit=limit)

    async def create(self, entity: Member) -> Member:
        return await self._store.create(entity)

    async def update(self, entity: Member) -> Member:
        return await self._store.update(entity)

    async def delete(self, entity_id: str) -> bool:
        return await self._store.delete(entity_id)

    async def get_by_phone(self, phone: str) -> Member | None:
        for member in await self._store.all_values():
            if member.phone == phone:
                return member
        return None
