from __future__ import annotations

from typing import Any

from app.core.exceptions import ValidationFailedError
from app.tools.base import Tool, ToolContext


class GetMemberTool(Tool):
    name = "get_member"
    description = "Look up an existing member/customer by phone number."

    async def run(self, parameters: dict[str, Any], context: ToolContext) -> dict[str, Any]:
        phone = parameters.get("phone")
        if not phone:
            raise ValidationFailedError("'phone' is required to look up a member")

        member = await context.member_service.get_by_phone(phone)
        if member is None:
            return {"found": False, "message": f"No member found for phone {phone}"}

        return {
            "found": True,
            "member_id": member.id,
            "full_name": member.full_name,
            "email": member.email,
            "membership_status": member.membership_status,
            "plan": member.plan,
        }
