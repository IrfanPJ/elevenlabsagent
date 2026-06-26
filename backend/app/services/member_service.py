from __future__ import annotations

from app.domain.models import Member
from app.repositories.base import MemberRepository


class MemberService:
    def __init__(self, repo: MemberRepository) -> None:
        self._repo = repo

    async def get_by_id(self, member_id: str) -> Member | None:
        return await self._repo.get(member_id)

    async def get_by_phone(self, phone: str) -> Member | None:
        return await self._repo.get_by_phone(phone)

    async def create(self, member: Member) -> Member:
        return await self._repo.create(member)
