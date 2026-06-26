from __future__ import annotations

import builtins
from typing import Any

from app.domain.models import ToolExecution
from app.repositories.base import ToolExecutionRepository
from app.repositories.supabase._base import SupabaseTableRepository


class SupabaseToolExecutionRepository(ToolExecutionRepository):
    def __init__(self, client: Any) -> None:
        self._client = client
        self._table = SupabaseTableRepository(client, "tool_executions", ToolExecution)

    async def get(self, entity_id: str) -> ToolExecution | None:
        return await self._table.get(entity_id)

    async def list(self, *, offset: int = 0, limit: int = 20) -> tuple[builtins.list[ToolExecution], int]:
        return await self._table.list(offset=offset, limit=limit)

    async def create(self, entity: ToolExecution) -> ToolExecution:
        return await self._table.create(entity)

    async def update(self, entity: ToolExecution) -> ToolExecution:
        return await self._table.update(entity)

    async def delete(self, entity_id: str) -> bool:
        return await self._table.delete(entity_id)

    async def list_by_conversation(self, conversation_id: str) -> builtins.list[ToolExecution]:
        response = (
            await self._client.table("tool_executions")
            .select("*")
            .eq("conversation_id", conversation_id)
            .order("executed_at")
            .execute()
        )
        return [ToolExecution.model_validate(row) for row in (response.data or [])]

    async def list_recent(self, *, offset: int = 0, limit: int = 20) -> tuple[builtins.list[ToolExecution], int]:
        response = (
            await self._client.table("tool_executions")
            .select("*", count="exact")
            .order("executed_at", desc=True)
            .range(offset, offset + limit - 1)
            .execute()
        )
        items = [ToolExecution.model_validate(row) for row in (response.data or [])]
        return items, response.count or 0
