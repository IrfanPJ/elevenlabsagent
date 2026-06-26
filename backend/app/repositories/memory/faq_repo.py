from __future__ import annotations

import builtins

from app.domain.models import FAQEntry
from app.repositories.base import FAQRepository
from app.repositories.memory._store import InMemoryStore


class InMemoryFAQRepository(FAQRepository):
    def __init__(self) -> None:
        self._store: InMemoryStore[FAQEntry] = InMemoryStore(id_getter=lambda f: f.id)

    async def get(self, entity_id: str) -> FAQEntry | None:
        return await self._store.get(entity_id)

    async def list(self, *, offset: int = 0, limit: int = 20) -> tuple[builtins.list[FAQEntry], int]:
        return await self._store.list(offset=offset, limit=limit)

    async def create(self, entity: FAQEntry) -> FAQEntry:
        return await self._store.create(entity)

    async def update(self, entity: FAQEntry) -> FAQEntry:
        return await self._store.update(entity)

    async def delete(self, entity_id: str) -> bool:
        return await self._store.delete(entity_id)

    async def search(self, query: str, *, limit: int = 5) -> builtins.list[FAQEntry]:
        needle = query.lower().strip()
        if not needle:
            return []

        terms = set(needle.split())
        scored: builtins.list[tuple[int, FAQEntry]] = []
        for entry in await self._store.all_values():
            haystack = f"{entry.question} {entry.answer} {' '.join(entry.keywords)}".lower()
            score = sum(1 for term in terms if term in haystack)
            if needle in entry.question.lower():
                score += 3
            if score > 0:
                scored.append((score, entry))

        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [entry for _, entry in scored[:limit]]
