from __future__ import annotations

import logging
from typing import Any

from app.core.config import get_settings
from app.core.exceptions import ValidationFailedError
from app.tools.base import Tool, ToolContext

logger = logging.getLogger(__name__)


class TransferToHumanTool(Tool):
    name = "transfer_to_human"
    description = "Transfer the live call to a human agent."

    async def run(self, parameters: dict[str, Any], context: ToolContext) -> dict[str, Any]:
        settings = get_settings()
        target_number = parameters.get("phone_number") or settings.HUMAN_TRANSFER_PHONE_NUMBER
        if not target_number:
            raise ValidationFailedError("No human transfer phone number configured or provided")

        if context.call_id is None:
            return {"transferred": False, "message": "No active call context available for transfer"}

        call = await context.call_service.get(context.call_id)
        if not call.twilio_call_sid:
            logger.warning("transfer_requested_without_twilio_sid", extra={"call_id": context.call_id})
            return {"transferred": False, "message": "Call is not backed by an active Twilio call"}

        await context.twilio_service.redirect_call_to_human(call.twilio_call_sid, target_number)
        reason = parameters.get("reason", "customer request")
        return {"transferred": True, "message": f"Call transferred to {target_number} ({reason})"}
