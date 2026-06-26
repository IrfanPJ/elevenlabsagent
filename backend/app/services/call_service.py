from __future__ import annotations

from datetime import UTC, datetime

from app.core.exceptions import NotFoundError
from app.domain.enums import CallDirection, CallStatus
from app.domain.models import Call
from app.repositories.base import CallRepository


class CallService:
    def __init__(self, repo: CallRepository) -> None:
        self._repo = repo

    async def start_call(
        self,
        *,
        from_number: str,
        to_number: str,
        twilio_call_sid: str | None = None,
        agent_id: str | None = None,
        direction: CallDirection = CallDirection.INBOUND,
    ) -> Call:
        if twilio_call_sid:
            existing = await self._repo.get_by_twilio_sid(twilio_call_sid)
            if existing:
                return existing

        call = Call(
            from_number=from_number,
            to_number=to_number,
            twilio_call_sid=twilio_call_sid,
            agent_id=agent_id,
            direction=direction,
        )
        return await self._repo.create(call)

    async def complete_call(
        self,
        call_id: str,
        *,
        status: CallStatus = CallStatus.COMPLETED,
        recording_url: str | None = None,
        duration_seconds: int | None = None,
    ) -> Call:
        call = await self.get(call_id)
        call.status = status
        call.ended_at = datetime.now(UTC)
        if recording_url:
            call.recording_url = recording_url
        if duration_seconds is not None:
            call.duration_seconds = duration_seconds
        elif call.ended_at and call.started_at:
            call.duration_seconds = int((call.ended_at - call.started_at).total_seconds())
        return await self._repo.update(call)

    async def link_elevenlabs_conversation(self, call_id: str, elevenlabs_conversation_id: str) -> Call:
        call = await self.get(call_id)
        call.elevenlabs_conversation_id = elevenlabs_conversation_id
        return await self._repo.update(call)

    async def get(self, call_id: str) -> Call:
        call = await self._repo.get(call_id)
        if call is None:
            raise NotFoundError(f"Call {call_id} not found")
        return call

    async def get_by_twilio_sid(self, sid: str) -> Call | None:
        return await self._repo.get_by_twilio_sid(sid)

    async def get_by_elevenlabs_conversation_id(self, conversation_id: str) -> Call | None:
        return await self._repo.get_by_elevenlabs_conversation_id(conversation_id)

    async def get_or_create_by_elevenlabs_conversation_id(
        self, conversation_id: str, *, from_number: str = "unknown", to_number: str = "unknown"
    ) -> Call:
        call = await self.get_by_elevenlabs_conversation_id(conversation_id)
        if call:
            return call
        call = Call(
            from_number=from_number,
            to_number=to_number,
            elevenlabs_conversation_id=conversation_id,
            status=CallStatus.COMPLETED,
        )
        return await self._repo.create(call)

    async def list_calls(
        self, *, status: CallStatus | None = None, search: str | None = None, offset: int = 0, limit: int = 20
    ) -> tuple[list[Call], int]:
        return await self._repo.list_filtered(
            status=status.value if status else None, search=search, offset=offset, limit=limit
        )
