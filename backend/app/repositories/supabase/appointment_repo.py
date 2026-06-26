from __future__ import annotations

import builtins
from datetime import UTC, datetime
from typing import Any

from app.domain.enums import AppointmentStatus
from app.domain.models import Appointment
from app.repositories.base import AppointmentRepository
from app.repositories.supabase._base import SupabaseTableRepository


class SupabaseAppointmentRepository(AppointmentRepository):
    def __init__(self, client: Any) -> None:
        self._client = client
        self._table = SupabaseTableRepository(client, "appointments", Appointment)

    async def get(self, entity_id: str) -> Appointment | None:
        return await self._table.get(entity_id)

    async def list(self, *, offset: int = 0, limit: int = 20) -> tuple[builtins.list[Appointment], int]:
        return await self._table.list(offset=offset, limit=limit)

    async def create(self, entity: Appointment) -> Appointment:
        return await self._table.create(entity)

    async def update(self, entity: Appointment) -> Appointment:
        entity.updated_at = datetime.now(UTC)
        return await self._table.update(entity)

    async def delete(self, entity_id: str) -> bool:
        return await self._table.delete(entity_id)

    async def list_filtered(
        self,
        *,
        status: str | None = None,
        search: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[builtins.list[Appointment], int]:
        query = self._client.table("appointments").select("*", count="exact")
        if status:
            query = query.eq("status", status)
        if search:
            query = query.or_(f"customer_name.ilike.%{search}%,phone.ilike.%{search}%,service.ilike.%{search}%")
        response = await query.order("start_time", desc=True).range(offset, offset + limit - 1).execute()
        items = [Appointment.model_validate(row) for row in (response.data or [])]
        return items, response.count or 0

    async def find_active_by_phone(self, phone: str) -> builtins.list[Appointment]:
        active_statuses = [AppointmentStatus.SCHEDULED.value, AppointmentStatus.CONFIRMED.value]
        response = (
            await self._client.table("appointments")
            .select("*")
            .eq("phone", phone)
            .in_("status", active_statuses)
            .execute()
        )
        return [Appointment.model_validate(row) for row in (response.data or [])]
