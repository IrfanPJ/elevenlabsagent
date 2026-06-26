from __future__ import annotations

from app.domain.models import FAQEntry
from app.repositories.base import FAQRepository


class FAQService:
    def __init__(self, repo: FAQRepository) -> None:
        self._repo = repo

    async def search(self, query: str, *, limit: int = 5) -> list[FAQEntry]:
        return await self._repo.search(query, limit=limit)

    async def create(self, entry: FAQEntry) -> FAQEntry:
        return await self._repo.create(entry)

    async def list_all(self, *, offset: int = 0, limit: int = 50) -> tuple[list[FAQEntry], int]:
        return await self._repo.list(offset=offset, limit=limit)
