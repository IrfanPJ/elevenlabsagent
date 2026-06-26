"""Twilio integration: webhook signature validation, TwiML generation, and
live call control (used for human transfer)."""
from __future__ import annotations

import logging

import httpx
from twilio.request_validator import RequestValidator
from twilio.twiml.voice_response import Connect, Dial, Say, Stream, VoiceResponse

from app.core.config import Settings
from app.core.exceptions import UpstreamServiceError

logger = logging.getLogger(__name__)


class TwilioService:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._validator = RequestValidator(settings.TWILIO_AUTH_TOKEN) if settings.TWILIO_AUTH_TOKEN else None
        self._http = httpx.AsyncClient(
            base_url=f"https://api.twilio.com/2010-04-01/Accounts/{settings.TWILIO_ACCOUNT_SID}",
            auth=(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN),
            timeout=httpx.Timeout(10.0),
        )

    async def aclose(self) -> None:
        await self._http.aclose()

    def validate_signature(self, url: str, params: dict, signature: str | None) -> bool:
        if not self._settings.TWILIO_VALIDATE_SIGNATURE:
            return True
        if self._validator is None or not signature:
            return False
        return self._validator.validate(url, params, signature)

    def build_stream_response(self, stream_url: str) -> str:
        """TwiML connecting the live call to the ElevenLabs conversational agent."""
        response = VoiceResponse()
        connect = Connect()
        connect.append(Stream(url=stream_url))
        response.append(connect)
        return str(response)

    def build_say_response(self, message: str) -> str:
        response = VoiceResponse()
        response.append(Say(message))
        return str(response)

    def build_transfer_twiml(self, phone_number: str) -> str:
        response = VoiceResponse()
        dial = Dial()
        dial.number(phone_number)
        response.append(dial)
        return str(response)

    async def redirect_call_to_human(self, call_sid: str, phone_number: str) -> None:
        """Redirects an in-progress call to a human agent via Twilio's call-update API."""
        twiml = self.build_transfer_twiml(phone_number)
        try:
            response = await self._http.post(f"/Calls/{call_sid}.json", data={"Twiml": twiml})
            response.raise_for_status()
        except httpx.HTTPError as exc:
            logger.error("twilio_redirect_call_failed", extra={"call_sid": call_sid, "error": str(exc)})
            raise UpstreamServiceError(f"Failed to redirect Twilio call {call_sid}") from exc
