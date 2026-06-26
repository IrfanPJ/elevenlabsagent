from __future__ import annotations

import builtins
from typing import Any

from app.domain.models import Member
from app.repositories.base import MemberRepository
from app.repositories.supabase._base import SupabaseTableRepository


class SupabaseMemberRepository(MemberRepository):
    def __init__(self, client: Any) -> None:
        self._table = SupabaseTableRepository(client, "members", Member)

    async def get(self, entity_id: str) -> Member | None:
        return await self._table.get(entity_id)

    async def list(self, *, offset: int = 0, limit: int = 20) -> tuple[builtins.list[Member], int]:
        return await self._table.list(offset=offset, limit=limit)

    async def create(self, entity: Member) -> Member:
        return await self._table.create(entity)

    async def update(self, entity: Member) -> Member:
        return await self._table.update(entity)

    async def delete(self, entity_id: str) -> bool:
        return await self._table.delete(entity_id)

    async def get_by_phone(self, phone: str) -> Member | None:
        response = await self._table._client.table("members").select("*").eq("phone", phone).maybe_single().execute()
        if not response.data:
            return None
        return Member.model_validate(response.data)
