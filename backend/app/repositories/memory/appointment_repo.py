from __future__ import annotations

import builtins
from datetime import UTC, datetime

from app.domain.enums import AppointmentStatus
from app.domain.models import Appointment
from app.repositories.base import AppointmentRepository
from app.repositories.memory._store import InMemoryStore


class InMemoryAppointmentRepository(AppointmentRepository):
    def __init__(self) -> None:
        self._store: InMemoryStore[Appointment] = InMemoryStore(id_getter=lambda a: a.id)

    async def get(self, entity_id: str) -> Appointment | None:
        return await self._store.get(entity_id)

    async def list(self, *, offset: int = 0, limit: int = 20) -> tuple[builtins.list[Appointment], int]:
        return await self._store.list(offset=offset, limit=limit)

    async def create(self, entity: Appointment) -> Appointment:
        return await self._store.create(entity)

    async def update(self, entity: Appointment) -> Appointment:
        entity.updated_at = datetime.now(UTC)
        return await self._store.update(entity)

    async def delete(self, entity_id: str) -> bool:
        return await self._store.delete(entity_id)

    async def list_filtered(
        self,
        *,
        status: str | None = None,
        search: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[builtins.list[Appointment], int]:
        values = await self._store.all_values()
        if status:
            values = [v for v in values if v.status == status]
        if search:
            needle = search.lower()
            values = [
                v
                for v in values
                if needle in v.customer_name.lower() or needle in v.phone or needle in v.service.lower()
            ]
        values = sorted(values, key=lambda v: v.start_time, reverse=True)
        return InMemoryStore.paginate(values, offset=offset, limit=limit)

    async def find_active_by_phone(self, phone: str) -> builtins.list[Appointment]:
        values = await self._store.all_values()
        active = {AppointmentStatus.SCHEDULED, AppointmentStatus.CONFIRMED}
        return [v for v in values if v.phone == phone and v.status in active]
