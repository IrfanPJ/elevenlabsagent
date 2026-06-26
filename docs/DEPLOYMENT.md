# Deployment Guide

## 1. Environment variables

Copy `backend/.env.example` to `backend/.env` and set real values:

| Variable | Purpose |
|---|---|
| `APP_NAME`, `ENVIRONMENT`, `DEBUG`, `LOG_LEVEL`, `LOG_JSON` | App metadata and logging. Set `ENVIRONMENT=production` to disable `/docs` and `/redoc`. |
| `CORS_ORIGINS` | Comma-separated list of origins allowed to call the API (e.g. your dashboard's domain). |
| `SECRET_KEY` | JWT signing key — generate a long random string, rotate before production. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Dashboard JWT lifetime. |
| `ADMIN_USERNAME`, `ADMIN_PASSWORD_HASH` | Dashboard login credentials. Generate a new hash with `python -m app.scripts.hash_password "your-password"` and replace the shipped default before production. |
| `ELEVENLABS_API_KEY`, `ELEVENLABS_AGENT_ID`, `ELEVENLABS_BASE_URL` | ElevenLabs Conversational AI credentials. |
| `ELEVENLABS_WEBHOOK_SECRET` | Shared secret used to verify both the tool-invocation (`X-Webhook-Secret`) and post-call (`ElevenLabs-Signature` HMAC) webhooks. Leaving this unset disables verification — must be set in production. |
| `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE_NUMBER` | Twilio credentials. |
| `TWILIO_VALIDATE_SIGNATURE` | Keep `true` in production to verify `X-Twilio-Signature` on inbound webhooks. |
| `RATE_LIMIT_PER_MINUTE`, `WEBHOOK_RATE_LIMIT_PER_MINUTE` | Sliding-window rate limits for dashboard vs. webhook traffic. |
| `REPOSITORY_BACKEND` | `memory` (default) or `supabase`. |
| `SUPABASE_URL`, `SUPABASE_SERVICE_KEY` | Required if `REPOSITORY_BACKEND=supabase`. |
| `HUMAN_TRANSFER_PHONE_NUMBER` | Fallback number used by the `transfer_to_human` tool when no `phone_number` is supplied. |

The frontend has its own `.env.example` (Vite `VITE_API_BASE_URL` etc.) for pointing the
dev server / build at a non-default backend URL.

## 2. Docker Compose

```bash
docker compose up --build
```

This builds:
- `backend` — Python 3.12-slim image running `uvicorn app.main:app` on `:8000`, with a
  container healthcheck against `/health`.
- `frontend` — multi-stage build (Node 22 → static assets served by `nginx:1.27-alpine`)
  on `:5173`, proxying `/api/*` to the `backend` service. `frontend` waits for `backend`
  to report healthy before starting.

`docker compose config` validates the compose file structure without a daemon; run a
full `docker compose build && docker compose up` in an environment with Docker installed
before relying on it for production, and verify the healthchecks pass.

For a non-Compose deployment, build/run each image independently and point the
frontend's nginx config (`frontend/nginx.conf`) at wherever the backend is reachable.

## 3. ElevenLabs configuration

In the ElevenLabs Conversational AI agent dashboard:

1. **Server tools** — for each of `get_member`, `create_lead`, `book_appointment`,
   `cancel_appointment`, `search_faq`, `transfer_to_human`, add a webhook tool pointing
   at:
   ```
   POST https://<your-backend-host>/api/v1/webhooks/elevenlabs/tools/<tool_name>
   ```
   Set the `X-Webhook-Secret` header to your `ELEVENLABS_WEBHOOK_SECRET` value. Include
   `conversation_id` as a body parameter mapped from the `{{system__conversation_id}}`
   dynamic variable so tool calls are linked to the conversation before the post-call
   webhook arrives.
2. **Post-call webhook** — set the agent's post-call webhook URL to:
   ```
   POST https://<your-backend-host>/api/v1/webhooks/elevenlabs/post-call
   ```
   Configure the same shared secret so ElevenLabs signs requests with
   `ElevenLabs-Signature`, matching `ELEVENLABS_WEBHOOK_SECRET`.

## 4. Twilio configuration

On the Twilio phone number used for this agent, set:

- **Voice webhook (A call comes in)**: `POST https://<your-backend-host>/api/v1/webhooks/twilio/voice`
- **Status callback URL**: `POST https://<your-backend-host>/api/v1/webhooks/twilio/status`

Both require `TWILIO_AUTH_TOKEN` to be set correctly so the backend can validate the
`X-Twilio-Signature` header (keep `TWILIO_VALIDATE_SIGNATURE=true` in production).

## 5. Production hardening checklist

- [ ] Rotate `SECRET_KEY` and `ADMIN_PASSWORD_HASH` away from the shipped defaults.
- [ ] Set `ENVIRONMENT=production` (disables `/docs` and `/redoc`).
- [ ] Set `ELEVENLABS_WEBHOOK_SECRET` (enables signature verification on both ElevenLabs
      webhook endpoints).
- [ ] Keep `TWILIO_VALIDATE_SIGNATURE=true`.
- [ ] Set `CORS_ORIGINS` to the dashboard's real origin(s) only.
- [ ] Put the backend behind TLS (terminate at a load balancer/reverse proxy, or extend
      the nginx config) — webhook signature verification does not protect transport
      confidentiality.
- [ ] If moving off the in-memory repository, set `REPOSITORY_BACKEND=supabase` and
      provide `SUPABASE_URL` / `SUPABASE_SERVICE_KEY`.
- [ ] Run `ruff check app/`, `mypy app/`, and `pytest` in CI before every deploy.
