from __future__ import annotations

import builtins
from typing import Any

from app.domain.models import FAQEntry
from app.repositories.base import FAQRepository
from app.repositories.supabase._base import SupabaseTableRepository


class SupabaseFAQRepository(FAQRepository):
    def __init__(self, client: Any) -> None:
        self._client = client
        self._table = SupabaseTableRepository(client, "faq_entries", FAQEntry)

    async def get(self, entity_id: str) -> FAQEntry | None:
        return await self._table.get(entity_id)

    async def list(self, *, offset: int = 0, limit: int = 20) -> tuple[builtins.list[FAQEntry], int]:
        return await self._table.list(offset=offset, limit=limit)

    async def create(self, entity: FAQEntry) -> FAQEntry:
        return await self._table.create(entity)

    async def update(self, entity: FAQEntry) -> FAQEntry:
        return await self._table.update(entity)

    async def delete(self, entity_id: str) -> bool:
        return await self._table.delete(entity_id)

    async def search(self, query: str, *, limit: int = 5) -> builtins.list[FAQEntry]:
        response = (
            await self._client.table("faq_entries")
            .select("*")
            .text_search("question", query)
            .limit(limit)
            .execute()
        )
        return [FAQEntry.model_validate(row) for row in (response.data or [])]
