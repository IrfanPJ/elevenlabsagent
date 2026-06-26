from __future__ import annotations

from typing import Any

from app.core.exceptions import ValidationFailedError
from app.tools.base import Tool, ToolContext


class CancelAppointmentTool(Tool):
    name = "cancel_appointment"
    description = "Cancel an existing appointment by id or by customer phone number."

    async def run(self, parameters: dict[str, Any], context: ToolContext) -> dict[str, Any]:
        appointment_id = parameters.get("appointment_id")
        phone = parameters.get("phone")
        if not appointment_id and not phone:
            raise ValidationFailedError("Either 'appointment_id' or 'phone' is required to cancel an appointment")

        appointment = await context.appointment_service.cancel_appointment(
            appointment_id=appointment_id,
            phone=phone,
            reason=parameters.get("reason"),
        )

        return {
            "appointment_id": appointment.id,
            "status": appointment.status,
            "message": f"Appointment for {appointment.customer_name} has been cancelled",
        }
