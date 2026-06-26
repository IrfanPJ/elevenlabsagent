"""Generic Supabase-backed repository helpers.

Each concrete repository maps a Pydantic domain model to a Postgres table
managed in Supabase. See `sql/schema.sql` at the project root for the table
definitions expected by these repositories.
"""
from __future__ import annotations

import builtins
from typing import Any, Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class SupabaseTableRepository(Generic[T]):
    def __init__(self, client: Any, table: str, model_cls: type[T]) -> None:
        self._client = client
        self._table = table
        self._model_cls = model_cls

    def _to_row(self, entity: T) -> dict:
        return entity.model_dump(mode="json")

    def _from_row(self, row: dict) -> T:
        return self._model_cls.model_validate(row)

    async def get(self, entity_id: str) -> T | None:
        response = await self._client.table(self._table).select("*").eq("id", entity_id).maybe_single().execute()
        if not response.data:
            return None
        return self._from_row(response.data)

    async def list(self, *, offset: int = 0, limit: int = 20) -> tuple[builtins.list[T], int]:
        response = (
            await self._client.table(self._table)
            .select("*", count="exact")
            .order("created_at", desc=True)
            .range(offset, offset + limit - 1)
            .execute()
        )
        items = [self._from_row(row) for row in (response.data or [])]
        return items, response.count or 0

    async def create(self, entity: T) -> T:
        await self._client.table(self._table).insert(self._to_row(entity)).execute()
        return entity

    async def update(self, entity: T) -> T:
        entity_id = entity.id  # type: ignore[attr-defined]  # all domain models declare `id: str`
        await self._client.table(self._table).update(self._to_row(entity)).eq("id", entity_id).execute()
        return entity

    async def delete(self, entity_id: str) -> bool:
        response = await self._client.table(self._table).delete().eq("id", entity_id).execute()
        return bool(response.data)
