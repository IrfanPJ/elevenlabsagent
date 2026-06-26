from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from app.core.exceptions import ValidationFailedError
from app.tools.base import Tool, ToolContext


def _parse_datetime(value: str, field: str) -> datetime:
    try:
        return datetime.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise ValidationFailedError(f"'{field}' must be an ISO-8601 datetime string") from exc


class BookAppointmentTool(Tool):
    name = "book_appointment"
    description = "Book a new appointment for a customer."

    async def run(self, parameters: dict[str, Any], context: ToolContext) -> dict[str, Any]:
        customer_name = parameters.get("customer_name")
        phone = parameters.get("phone")
        service = parameters.get("service")
        start_time_raw = parameters.get("start_time")

        if not customer_name or not phone or not service or not start_time_raw:
            raise ValidationFailedError(
                "'customer_name', 'phone', 'service', and 'start_time' are required to book an appointment"
            )

        start_time = _parse_datetime(start_time_raw, "start_time")
        end_time_raw = parameters.get("end_time")
        if end_time_raw:
            end_time = _parse_datetime(end_time_raw, "end_time")
        else:
            duration_minutes = int(parameters.get("duration_minutes", 30))
            end_time = start_time + timedelta(minutes=duration_minutes)

        appointment = await context.appointment_service.book_appointment(
            customer_name=customer_name,
            phone=phone,
            service=service,
            start_time=start_time,
            end_time=end_time,
            email=parameters.get("email"),
            notes=parameters.get("notes"),
            conversation_id=context.conversation_id,
        )

        return {
            "appointment_id": appointment.id,
            "status": appointment.status,
            "start_time": appointment.start_time.isoformat(),
            "end_time": appointment.end_time.isoformat(),
            "message": f"Appointment booked for {appointment.customer_name} at {appointment.start_time.isoformat()}",
        }
