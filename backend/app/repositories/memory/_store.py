"""Generic thread-safe in-memory storage primitive used by memory repositories."""
from __future__ import annotations

import asyncio
import builtins
from collections.abc import Callable
from typing import Generic, TypeVar

T = TypeVar("T")


class InMemoryStore(Generic[T]):
    """Ordered, id-keyed in-memory collection with basic CRUD + filtering helpers."""

    def __init__(self, id_getter: Callable[[T], str]) -> None:
        self._items: dict[str, T] = {}
        self._id_getter = id_getter
        self._lock = asyncio.Lock()

    async def get(self, entity_id: str) -> T | None:
        return self._items.get(entity_id)

    async def all_values(self) -> builtins.list[T]:
        return list(self._items.values())

    async def list(self, *, offset: int = 0, limit: int = 20) -> tuple[builtins.list[T], int]:
        values = list(self._items.values())
        total = len(values)
        return values[offset : offset + limit], total

    async def create(self, entity: T) -> T:
        async with self._lock:
            self._items[self._id_getter(entity)] = entity
        return entity

    async def update(self, entity: T) -> T:
        async with self._lock:
            self._items[self._id_getter(entity)] = entity
        return entity

    async def delete(self, entity_id: str) -> bool:
        async with self._lock:
            return self._items.pop(entity_id, None) is not None

    @staticmethod
    def paginate(values: builtins.list[T], *, offset: int, limit: int) -> tuple[builtins.list[T], int]:
        total = len(values)
        return values[offset : offset + limit], total
