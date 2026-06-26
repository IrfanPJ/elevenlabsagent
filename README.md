# AI Voice Agent Platform

A production-ready AI voice agent platform that connects phone calls to an LLM-driven
conversational agent, executes business tools (leads, appointments, FAQ, member lookup,
human handoff), and surfaces everything in a real-time admin dashboard.

```
Customer ⇄ Twilio Phone Number ⇄ ElevenLabs Conversational AI Agent
                                        │
                                        ▼
                              FastAPI Backend (this repo)
                                        │
                     ┌──────────────────┼──────────────────┐
                     ▼                  ▼                  ▼
              Repository layer   Twilio REST API     ElevenLabs API
           (Leads/Appointments/        │                   │
            Calls/Conversations/       ▼                   ▼
                FAQ/etc.)        Call control /      Conversation +
                                  call transfer        transcript data
                                        │
                                        ▼
                              React Admin Dashboard
```

## Repository layout

```
backend/    FastAPI application (clean architecture, async, typed)
frontend/   React + TypeScript + Tailwind admin dashboard
docs/       API reference and deployment guide
docker-compose.yml
```

## Quick start

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then edit values as needed
uvicorn app.main:app --reload --port 8000
```

The default dashboard login is `admin` / `changeme` (hash shipped in `.env.example`).
Generate a new password hash for production with:

```bash
python -m app.scripts.hash_password
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The dev server runs on `http://localhost:5173` and proxies `/api` requests to the
backend during local development. In production, nginx performs this proxying
(see `frontend/nginx.conf`).

### Docker Compose

```bash
docker compose up --build
```

This builds and runs both services: backend on `:8000`, frontend (nginx) on `:5173`.
The frontend container waits for the backend's `/health` check to pass before starting.

## Running tests / quality gates

```bash
cd backend
ruff check app/
mypy app/
pytest
```

```bash
cd frontend
npm run lint
npx tsc -b --noEmit
```

## Architecture highlights

- **Clean architecture**: API routers → services → repositories, wired together with
  FastAPI's dependency injection. The repository layer is abstracted behind interfaces
  with an in-memory implementation today and a clear seam for a future Supabase-backed
  implementation.
- **Modular tool system**: ElevenLabs function-calling tools are implemented as
  independent, registered classes — `get_member`, `create_lead`, `book_appointment`,
  `cancel_appointment`, `search_faq`, and `transfer_to_human` — dispatched through a
  single `ToolRegistry`.
- **Security**: JWT-based dashboard auth (bcrypt password hashing, constant-time
  comparisons), HMAC-SHA256 signature verification with replay protection for ElevenLabs
  webhooks, Twilio request signature validation, shared-secret auth for tool-invocation
  webhooks, and sliding-window rate limiting (separate limits for dashboard vs. webhook
  traffic).
- **Async & typed throughout**: fully async I/O, strict typing checked with mypy, and
  ruff-enforced linting.
- **Observability**: structured logging and request-ID propagation across the stack.

## Documentation

- [API reference](docs/API.md)
- [Deployment guide](docs/DEPLOYMENT.md)

## Status

- Backend: 25/25 tests passing, `ruff` and `mypy` clean.
- Frontend: `tsc` clean, manually verified end-to-end in a browser (login, call list,
  call detail, conversation list, conversation detail, leads, appointments, FAQ — all
  exercised against a live backend with seeded data).
- Docker images are defined for both services and `docker compose config` validates the
  compose file structure; verify `docker compose build && docker compose up` in an
  environment with a Docker daemon before relying on it for production rollout.
