# API Reference

All dashboard endpoints are versioned under `/api/v1` and require a `Bearer` JWT
(obtained from `/api/v1/auth/login`) unless noted otherwise. Webhook endpoints use
their own authentication schemes (HMAC signatures / shared secrets) instead of JWTs.

Pagination query params (`page`, `page_size`) are available on every list endpoint
unless stated otherwise; responses use the shape:

```json
{ "items": [...], "total": 0, "page": 1, "page_size": 20, "total_pages": 0 }
```

## Auth

### `POST /api/v1/auth/login`

Request:
```json
{ "username": "admin", "password": "changeme" }
```

Response:
```json
{ "access_token": "<jwt>", "token_type": "bearer" }
```

Returns `401` on invalid credentials.

## Calls

### `GET /api/v1/calls`
Query params: `page`, `page_size`, `status` (`CallStatus`), `search`.

### `GET /api/v1/calls/{call_id}`
Returns call metadata plus the linked `conversation` (if any) and its `tool_executions`.

## Conversations

### `GET /api/v1/conversations`
Query params: `page`, `page_size`, `status` (`ConversationStatus`), `search`. Each item
includes a `tool_execution_count` (computed per row).

### `GET /api/v1/conversations/{conversation_id}`
Full conversation detail: customer info, status, transcript, summary, linked
`lead_id`/`appointment_id`.

### `GET /api/v1/conversations/{conversation_id}/tool-executions`
List of `ToolExecutionResponse` for that conversation (tool name, parameters, result,
status, error message, duration, timestamp).

## Leads

### `GET /api/v1/leads`
Query params: `page`, `page_size`, `status` (`LeadStatus`), `search` (name/phone).

### `POST /api/v1/leads`
Creates a lead directly via the dashboard (in addition to the `create_lead` tool path).

### `GET /api/v1/leads/{lead_id}`

### `PATCH /api/v1/leads/{lead_id}`
Body: `{ "status": "contacted" }` — `LeadStatus` is one of `new`, `contacted`,
`qualified`, `converted`, `lost`.

## Appointments

### `GET /api/v1/appointments`
Query params: `page`, `page_size`, `status` (`AppointmentStatus`), `search`.

### `POST /api/v1/appointments`
Body (`BookAppointmentRequest`):
```json
{
  "customer_name": "Jane Doe",
  "phone": "+15551234567",
  "service": "Consultation",
  "start_time": "2026-07-01T15:00:00Z",
  "end_time": null,
  "duration_minutes": 30
}
```
Provide either `end_time` or `duration_minutes` (defaults to 30 minutes).

### `GET /api/v1/appointments/{appointment_id}`

### `POST /api/v1/appointments/{appointment_id}/cancel`
Body: `{ "reason": "customer requested" }` (optional reason).

## FAQ

### `GET /api/v1/faq`
Query params: `page`, `page_size`.

### `POST /api/v1/faq`
Body: `{ "question": "...", "answer": "...", "category": "billing" }` → `201`.

## Analytics

### `GET /api/v1/analytics/overview`
Aggregate counts: total calls, total conversations, leads, appointments, average call
duration, etc.

### `GET /api/v1/analytics/time-series`
Query param: `days` (1-90, default 14). Returns daily call/lead/appointment counts for
charting.

## Webhooks

These endpoints are called by ElevenLabs and Twilio directly — they are not part of the
dashboard API and are not protected by JWT auth.

### `POST /api/v1/webhooks/elevenlabs/tools/{tool_name}`

Generic dispatch endpoint for ElevenLabs server tools (function calling). Configure each
tool's webhook URL in the ElevenLabs agent dashboard as
`POST https://<host>/api/v1/webhooks/elevenlabs/tools/<tool_name>`, sending the tool's
parameters as the JSON body. Include `conversation_id` in the body (mapped from the
`{{system__conversation_id}}` dynamic variable) to link the tool call to a
conversation/audit trail before the post-call webhook fires.

Protected by the `X-Webhook-Secret` header, validated against `ELEVENLABS_WEBHOOK_SECRET`
(no-op if that setting is unset — set it before going to production).

Response: `{ "success": true, "result": {...} }` or `{ "success": false, "error": "..." }`.

Registered tools and their parameters:

| Tool | Required params | Optional params | Notes |
|---|---|---|---|
| `get_member` | `phone` | — | Looks up a known member/customer by phone number |
| `create_lead` | `full_name`, `phone` | `email`, `notes` | `source` is always set server-side, not client-supplied |
| `book_appointment` | `customer_name`, `phone`, `service`, `start_time` (ISO-8601) | `end_time`, `duration_minutes` (default 30) | Provide either `end_time` or `duration_minutes` |
| `cancel_appointment` | one of `appointment_id` or `phone` | — | |
| `search_faq` | `query` | `limit` (default 3) | |
| `transfer_to_human` | — | `phone_number` (falls back to `HUMAN_TRANSFER_PHONE_NUMBER` setting) | Requires an active call context with a Twilio call SID |

### `POST /api/v1/webhooks/elevenlabs/post-call`

Receives the post-call transcription/analysis webhook from ElevenLabs once a
conversation ends. Verified via the `ElevenLabs-Signature` header
(`t=<timestamp>,v0=<hex>` HMAC-SHA256, 30-minute tolerance) when
`ELEVENLABS_WEBHOOK_SECRET` is set. Ingests the payload's `data.conversation_id`,
`data.agent_id`, `data.metadata` (duration, phone number), `data.transcript[]`, and
`data.analysis` (summary, call_successful), normalizing them into a `Conversation`
record (and the linked `Call`, if one exists for that conversation).

### `POST /api/v1/webhooks/twilio/voice`

Inbound call webhook. Validates the Twilio request signature (`X-Twilio-Signature`,
governed by `TWILIO_VALIDATE_SIGNATURE`), starts a `Call` record, and returns TwiML that
opens a media stream connecting the call audio to the configured ElevenLabs agent
(`ELEVENLABS_AGENT_ID`). If no agent is configured, returns a TwiML `<Say>` fallback
message.

### `POST /api/v1/webhooks/twilio/status`

Call-status callback (ringing, completed, busy, no-answer, failed, canceled). Validates
the Twilio signature, looks up the call by `CallSid`, and updates its status, recording
URL, and duration when the call reaches a terminal state.
