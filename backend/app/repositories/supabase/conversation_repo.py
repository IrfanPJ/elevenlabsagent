from __future__ import annotations

import builtins
from typing import Any

from app.domain.models import Conversation
from app.repositories.base import ConversationRepository
from app.repositories.supabase._base import SupabaseTableRepository


class SupabaseConversationRepository(ConversationRepository):
    def __init__(self, client: Any) -> None:
        self._client = client
        self._table = SupabaseTableRepository(client, "conversations", Conversation)

    async def get(self, entity_id: str) -> Conversation | None:
        return await self._table.get(entity_id)

    async def list(self, *, offset: int = 0, limit: int = 20) -> tuple[builtins.list[Conversation], int]:
        return await self._table.list(offset=offset, limit=limit)

    async def create(self, entity: Conversation) -> Conversation:
        return await self._table.create(entity)

    async def update(self, entity: Conversation) -> Conversation:
        return await self._table.update(entity)

    async def delete(self, entity_id: str) -> bool:
        return await self._table.delete(entity_id)

    async def get_by_call_id(self, call_id: str) -> Conversation | None:
        response = (
            await self._client.table("conversations").select("*").eq("call_id", call_id).maybe_single().execute()
        )
        if not response.data:
            return None
        return Conversation.model_validate(response.data)

    async def get_by_elevenlabs_conversation_id(self, conversation_id: str) -> Conversation | None:
        response = (
            await self._client.table("conversations")
            .select("*")
            .eq("elevenlabs_conversation_id", conversation_id)
            .maybe_single()
            .execute()
        )
        if not response.data:
            return None
        return Conversation.model_validate(response.data)

    async def list_filtered(
        self,
        *,
        status: str | None = None,
        search: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[builtins.list[Conversation], int]:
        query = self._client.table("conversations").select("*", count="exact")
        if status:
            query = query.eq("status", status)
        if search:
            query = query.or_(f"customer_name.ilike.%{search}%,customer_phone.ilike.%{search}%,summary.ilike.%{search}%")
        response = await query.order("started_at", desc=True).range(offset, offset + limit - 1).execute()
        items = [Conversation.model_validate(row) for row in (response.data or [])]
        return items, response.count or 0
