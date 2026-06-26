from __future__ import annotations

from typing import Any

from app.core.exceptions import ValidationFailedError
from app.tools.base import Tool, ToolContext


class CreateLeadTool(Tool):
    name = "create_lead"
    description = "Create (or update) a sales lead captured during the call."

    async def run(self, parameters: dict[str, Any], context: ToolContext) -> dict[str, Any]:
        full_name = parameters.get("full_name")
        phone = parameters.get("phone")
        if not full_name or not phone:
            raise ValidationFailedError("'full_name' and 'phone' are required to create a lead")

        lead = await context.lead_service.create_lead(
            full_name=full_name,
            phone=phone,
            email=parameters.get("email"),
            notes=parameters.get("notes"),
            conversation_id=context.conversation_id,
        )

        return {
            "lead_id": lead.id,
            "status": lead.status,
            "message": f"Lead created for {lead.full_name}",
        }
