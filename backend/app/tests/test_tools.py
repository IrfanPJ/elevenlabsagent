from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from app.core.exceptions import ConflictError, ValidationFailedError
from app.tools.book_appointment import BookAppointmentTool
from app.tools.cancel_appointment import CancelAppointmentTool
from app.tools.create_lead import CreateLeadTool
from app.tools.get_member import GetMemberTool
from app.tools.search_faq import SearchFAQTool
from app.tools.transfer_to_human import TransferToHumanTool


async def test_get_member_found(tool_context, seeded_member):
    tool = GetMemberTool()
    result = await tool.run({"phone": seeded_member.phone}, tool_context)
    assert result["found"] is True
    assert result["full_name"] == "Test User"


async def test_get_member_not_found(tool_context):
    tool = GetMemberTool()
    result = await tool.run({"phone": "+10000000000"}, tool_context)
    assert result["found"] is False


async def test_get_member_requires_phone(tool_context):
    tool = GetMemberTool()
    with pytest.raises(ValidationFailedError):
        await tool.run({}, tool_context)


async def test_create_lead(tool_context):
    tool = CreateLeadTool()
    result = await tool.run({"full_name": "Jane Doe", "phone": "+15551112222"}, tool_context)
    assert "lead_id" in result
    assert result["status"] == "new"


async def test_book_and_cancel_appointment(tool_context):
    start = (datetime.now(UTC) + timedelta(days=1)).isoformat()
    book_tool = BookAppointmentTool()
    booked = await book_tool.run(
        {
            "customer_name": "Jane Doe",
            "phone": "+15551112222",
            "service": "Consultation",
            "start_time": start,
            "duration_minutes": 30,
        },
        tool_context,
    )
    assert booked["status"] == "scheduled"

    cancel_tool = CancelAppointmentTool()
    cancelled = await cancel_tool.run({"appointment_id": booked["appointment_id"]}, tool_context)
    assert cancelled["status"] == "cancelled"


async def test_book_appointment_conflict(tool_context):
    start = (datetime.now(UTC) + timedelta(days=2)).isoformat()
    book_tool = BookAppointmentTool()
    await book_tool.run(
        {"customer_name": "Jane Doe", "phone": "+15553334444", "service": "Consultation", "start_time": start},
        tool_context,
    )
    with pytest.raises(ConflictError):
        await book_tool.run(
            {"customer_name": "Jane Doe", "phone": "+15553334444", "service": "Consultation", "start_time": start},
            tool_context,
        )


async def test_search_faq(tool_context, seeded_faq):
    tool = SearchFAQTool()
    result = await tool.run({"query": "business hours"}, tool_context)
    assert result["found"] is True
    assert len(result["results"]) > 0


async def test_search_faq_no_match(tool_context, seeded_faq):
    tool = SearchFAQTool()
    result = await tool.run({"query": "zzzznonexistentzzzz"}, tool_context)
    assert result["found"] is False


async def test_transfer_to_human_without_twilio_sid(tool_context):
    tool = TransferToHumanTool()
    call = await tool_context.call_service.start_call(from_number="+1555", to_number="+1666")
    tool_context.call_id = call.id
    result = await tool.run({"phone_number": "+15559998888"}, tool_context)
    assert result["transferred"] is False
