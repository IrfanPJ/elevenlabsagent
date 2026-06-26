"""Twilio voice webhooks: connects inbound calls to the ElevenLabs agent and
records call lifecycle/status updates."""
from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response, status

from app.api.deps import get_call_service, get_elevenlabs_client, get_twilio_service
from app.core.config import Settings, get_settings
from app.domain.enums import CallDirection, CallStatus
from app.services.call_service import CallService
from app.services.elevenlabs_client import ElevenLabsClient
from app.services.twilio_service import TwilioService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/webhooks/twilio", tags=["webhooks"])

_TWILIO_STATUS_MAP = {
    "completed": CallStatus.COMPLETED,
    "busy": CallStatus.BUSY,
    "no-answer": CallStatus.NO_ANSWER,
    "failed": CallStatus.FAILED,
    "canceled": CallStatus.FAILED,
}


async def _validate_twilio_request(request: Request, twilio_service: TwilioService, signature: str | None) -> dict:
    form = await request.form()
    params = dict(form)
    if not twilio_service.validate_signature(str(request.url), params, signature):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Twilio signature")
    return params


@router.post("/voice")
async def voice_webhook(
    request: Request,
    x_twilio_signature: str | None = Header(default=None, alias="X-Twilio-Signature"),
    settings: Settings = Depends(get_settings),
    call_service: CallService = Depends(get_call_service),
    twilio_service: TwilioService = Depends(get_twilio_service),
    elevenlabs_client: ElevenLabsClient = Depends(get_elevenlabs_client),
) -> Response:
    """Handles the initial inbound call webhook from Twilio.

    Returns TwiML that opens a media stream connecting the live call audio
    to the ElevenLabs Conversational AI agent.
    """
    params = await _validate_twilio_request(request, twilio_service, x_twilio_signature)

    call_sid = params.get("CallSid", "")
    from_number = params.get("From", "unknown")
    to_number = params.get("To", "unknown")
    direction = CallDirection.OUTBOUND if params.get("Direction", "inbound").startswith("outbound") else CallDirection.INBOUND

    await call_service.start_call(
        from_number=from_number,
        to_number=to_number,
        twilio_call_sid=call_sid,
        agent_id=settings.ELEVENLABS_AGENT_ID,
        direction=direction,
    )

    if not settings.ELEVENLABS_AGENT_ID:
        twiml = twilio_service.build_say_response(
            "This agent is not configured yet. Please contact support."
        )
        return Response(content=twiml, media_type="application/xml")

    signed_url = await elevenlabs_client.get_signed_url(settings.ELEVENLABS_AGENT_ID)
    twiml = twilio_service.build_stream_response(signed_url)
    return Response(content=twiml, media_type="application/xml")


@router.post("/status")
async def status_webhook(
    request: Request,
    x_twilio_signature: str | None = Header(default=None, alias="X-Twilio-Signature"),
    call_service: CallService = Depends(get_call_service),
    twilio_service: TwilioService = Depends(get_twilio_service),
) -> dict:
    """Receives Twilio call-status callbacks (ringing, completed, etc.)."""
    params = await _validate_twilio_request(request, twilio_service, x_twilio_signature)

    call_sid = params.get("CallSid", "")
    call_status = params.get("CallStatus", "")
    duration = params.get("CallDuration")
    recording_url = params.get("RecordingUrl")

    call = await call_service.get_by_twilio_sid(call_sid)
    if call is None:
        logger.warning("status_webhook_unknown_call", extra={"call_sid": call_sid})
        return {"received": True, "processed": False}

    mapped_status = _TWILIO_STATUS_MAP.get(call_status)
    if mapped_status:
        await call_service.complete_call(
            call.id,
            status=mapped_status,
            recording_url=recording_url,
            duration_seconds=int(duration) if duration else None,
        )

    return {"received": True, "processed": True}
