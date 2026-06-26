from __future__ import annotations

import builtins

from app.domain.models import ToolExecution
from app.repositories.base import ToolExecutionRepository
from app.repositories.memory._store import InMemoryStore


class InMemoryToolExecutionRepository(ToolExecutionRepository):
    def __init__(self) -> None:
        self._store: InMemoryStore[ToolExecution] = InMemoryStore(id_getter=lambda t: t.id)

    async def get(self, entity_id: str) -> ToolExecution | None:
        return await self._store.get(entity_id)

    async def list(self, *, offset: int = 0, limit: int = 20) -> tuple[builtins.list[ToolExecution], int]:
        return await self._store.list(offset=offset, limit=limit)

    async def create(self, entity: ToolExecution) -> ToolExecution:
        return await self._store.create(entity)

    async def update(self, entity: ToolExecution) -> ToolExecution:
        return await self._store.update(entity)

    async def delete(self, entity_id: str) -> bool:
        return await self._store.delete(entity_id)

    async def list_by_conversation(self, conversation_id: str) -> builtins.list[ToolExecution]:
        values = await self._store.all_values()
        return sorted(
            (v for v in values if v.conversation_id == conversation_id),
            key=lambda v: v.executed_at,
        )

    async def list_recent(self, *, offset: int = 0, limit: int = 20) -> tuple[builtins.list[ToolExecution], int]:
        values = sorted(await self._store.all_values(), key=lambda v: v.executed_at, reverse=True)
        return InMemoryStore.paginate(values, offset=offset, limit=limit)
