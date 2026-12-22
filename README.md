# Support Operations Copilot

A portfolio project that demonstrates a **human-in-the-loop support desk assistant**.

Support agents can:
- browse seeded tickets
- run a grounded copilot workflow
- review a suggested reply with citations
- approve, edit, or reject before anything is written to the ticket

The copilot **never auto-sends** customer replies.

---

## Why this project

Many "AI support" demos are just chat boxes. This one focuses on the parts that matter in real operations:

- grounded answers from a small help center
- visible workflow steps
- explicit human approval
- a clean tool boundary via MCP

---

## Architecture

```text
React (Vite + TS)
    | REST 
    ▼
FastAPI
    | starts / resumes runs
    ▼
LangGraph workflow
  load_ticket → classify → retrieve → draft → check → wait_for_review → record_reply
    |
    | MCP client (stdio)
    ▼
MCP server
  get_ticket
  search_knowledge
  add_ticket_message
    |
    ▼
PostgreSQL + pgvector
```

---

## Design Choices

- FastAPI owns the product API and human-review endpoints
- LangGraph owns the workflow, including interrupt/resume for review
- MCP exposes a small tool surface for ticket/knowledge operations
- Frontend never talks to the model or MCP server directly

---

## Tech Stack

| Layer | Stack |
| ----  | ----  |
| Frontend | React, Typescript, Vite, CSS Modules |
| API | FastAPI, Pydantic, SQLModel |
| Workflow | LangGraph + Anthropic |
| Tools | MCP server (stdio) |
| Data | PostgreSQL, pgvector |
| Embeddings | fastembed (BAAI/bge-base-en-v1.5) |

---

## Project Structure

```text
packages/
    frontend/       # React app
    backend/        # FastAPI + LangGraph
    mcp_server/     # MCP tools
docker-compose.yaml
```

---

## Prerequisites

- Python 3.11+
- Node.js 20+
- Docker
- An Anthropic API key

---

## Setup

### 1. Start Postgres

```bash
docker compose up -d
```

### 2. Environment

Create a root `.env`

```Properties
DATABASE_URL=postgresql+asyncpg://supportops:supportops@localhost:5432/supportops
ENVIRONMENT=development
CORS_ORIGINS=http://localhost:5173
ANTHROPIC_API_KEY=sk-ant-...

# MCP subprocess
MCP_SERVER_DIR=/absolute/path/to/support-ops-copilot/packages/mcp_server
MCP_SERVER_COMMAND=/absolute/path/to/support-ops-copilot/packages/mcp_server/.venv/bin/python
MCP_SERVER_ARGS=-m mcp_server
```

### 3. Backend

```bash
cd packages/backend
uv venv
source .venv/bin/activate
uv pip install -e .
```

Seed data:

```bash
uv run python -m scripts.seed
uv run python -m scripts.seed_knowledge
```

Run API:

```bash
uv run uvicorn app.main:app --reload --port 8000
```

### 4. MCP server package

```bash
cd packages/mcp_server
uv venv
source .venv/bin/activate
uv pip install -e .
```

The MCP server does not need to be started manually. The backend spawns it over stdio when tools are called.

### 5. Frontend

```bash
cd packages/frontend
npm install
npm run dev
```

Open [localhost](http://localhost:5173)

---

## Short Demo

1. Open a billing or account ticket.
2. Click **Run Copilot**.
3. Inspect classification, retrieved evidence, draft reply, and quality check.
4. Edit the draft and approve it.
5. Confirm the agent message appears in the ticket thread.
6. Repeat on an ambiguous ticket and reject the draft.

### UI

**Ticket Queue**

![Home Screen](./docs/screens/home.png)

**Ticket Detail + Copilot review panel**

![Ticket Details Screen](./docs/screens/details.png)

---

## Results

Evaluated on 4 seeded tickets using a 0–2 rubric for classification, retrieval, draft quality, grounding, review signal, and human-loop behavior.

| Ticket | Outcome | Notes |
|--------|---------|-------|
| Restricted account / update payment | Approved after review | Strong retrieval; needed softer account-status wording |
| Password reset email never arrives | Approved after review | Good grounding overall; identity-sensitive details needed human check |
| SSO setup + billing question | Approved after review | Solid structure; unsupported plan claim caught by quality check |
| Billing page 403 | Rejected | Over-assumed billing intent; reject path prevented a weak send |

**Average score: 1.67 / 2**

**Main takeaway**: clear tickets were close to send-ready, while weaker drafts were correctly pushed to human review or rejection. No reply was written without explicit approval.

Full writeup: [Evaluation](docs/evaluation.md)

---

## Docs

- [Architecture](docs/architecture.md) — system design, workflow, MCP boundary
- [Demo guide](docs/demo.md) — live walkthrough and talk track
- [Evaluation](docs/evaluation.md) — how to assess quality