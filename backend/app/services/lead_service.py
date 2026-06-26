from __future__ import annotations

from app.core.exceptions import NotFoundError
from app.domain.enums import LeadStatus
from app.domain.models import Lead
from app.repositories.base import LeadRepository


class LeadService:
    def __init__(self, repo: LeadRepository) -> None:
        self._repo = repo

    async def create_lead(
        self,
        *,
        full_name: str,
        phone: str,
        email: str | None = None,
        source: str = "voice_agent",
        notes: str | None = None,
        conversation_id: str | None = None,
    ) -> Lead:
        existing = await self._repo.get_by_phone(phone)
        if existing:
            existing.full_name = full_name
            existing.email = email or existing.email
            existing.notes = notes or existing.notes
            existing.conversation_id = conversation_id or existing.conversation_id
            return await self._repo.update(existing)

        lead = Lead(
            full_name=full_name,
            phone=phone,
            email=email,
            source=source,
            notes=notes,
            conversation_id=conversation_id,
        )
        return await self._repo.create(lead)

    async def get(self, lead_id: str) -> Lead:
        lead = await self._repo.get(lead_id)
        if lead is None:
            raise NotFoundError(f"Lead {lead_id} not found")
        return lead

    async def list_leads(
        self, *, status: LeadStatus | None = None, search: str | None = None, offset: int = 0, limit: int = 20
    ) -> tuple[list[Lead], int]:
        return await self._repo.list_filtered(
            status=status.value if status else None, search=search, offset=offset, limit=limit
        )

    async def update_status(self, lead_id: str, status: LeadStatus, notes: str | None = None) -> Lead:
        lead = await self.get(lead_id)
        lead.status = status
        if notes is not None:
            lead.notes = notes
        return await self._repo.update(lead)
