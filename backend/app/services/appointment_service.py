from __future__ import annotations

from app.core.exceptions import ConflictError, NotFoundError, ValidationFailedError
from app.domain.enums import AppointmentStatus
from app.domain.models import Appointment
from app.repositories.base import AppointmentRepository


class AppointmentService:
    def __init__(self, repo: AppointmentRepository) -> None:
        self._repo = repo

    async def book_appointment(
        self,
        *,
        customer_name: str,
        phone: str,
        service: str,
        start_time,
        end_time,
        email: str | None = None,
        notes: str | None = None,
        conversation_id: str | None = None,
    ) -> Appointment:
        if end_time <= start_time:
            raise ValidationFailedError("end_time must be after start_time")

        existing = await self._repo.find_active_by_phone(phone)
        for appt in existing:
            if start_time < appt.end_time and end_time > appt.start_time:
                raise ConflictError(f"Phone {phone} already has an overlapping appointment at {appt.start_time}")

        appointment = Appointment(
            customer_name=customer_name,
            phone=phone,
            email=email,
            service=service,
            start_time=start_time,
            end_time=end_time,
            notes=notes,
            conversation_id=conversation_id,
        )
        return await self._repo.create(appointment)

    async def cancel_appointment(
        self, *, appointment_id: str | None = None, phone: str | None = None, reason: str | None = None
    ) -> Appointment:
        appointment: Appointment | None = None
        if appointment_id:
            appointment = await self._repo.get(appointment_id)
        elif phone:
            active = await self._repo.find_active_by_phone(phone)
            appointment = active[0] if active else None

        if appointment is None:
            raise NotFoundError("No matching appointment found to cancel")

        appointment.status = AppointmentStatus.CANCELLED
        if reason:
            appointment.notes = f"{appointment.notes or ''}\nCancellation reason: {reason}".strip()
        return await self._repo.update(appointment)

    async def get(self, appointment_id: str) -> Appointment:
        appointment = await self._repo.get(appointment_id)
        if appointment is None:
            raise NotFoundError(f"Appointment {appointment_id} not found")
        return appointment

    async def list_appointments(
        self, *, status: AppointmentStatus | None = None, search: str | None = None, offset: int = 0, limit: int = 20
    ) -> tuple[list[Appointment], int]:
        return await self._repo.list_filtered(
            status=status.value if status else None, search=search, offset=offset, limit=limit
        )
