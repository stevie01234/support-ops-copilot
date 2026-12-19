# Architecture

Support Operations Copilot is a small human-in-the-loop support workflow system.

The design goal is operational clarity:
- grounded retrieval
- inspectable steps
- explicit human approval
- a narrow tool boundary

---

## System overview

```text
React UI
  │ REST
  ▼
FastAPI
  │ start / resume runs
  ▼
LangGraph workflow
  load_ticket → classify → retrieve → draft → check → wait_for_review → record_reply
  │
  │ MCP client (stdio)
  ▼
MCP server
  get_ticket
  search_knowledge
  add_ticket_message
  │
  ▼
PostgreSQL + pgvector
```

```mermaid
flowchart LR
  UI[React + TypeScript] -->|REST| API[FastAPI]
  API --> Graph[LangGraph workflow]
  Graph -->|MCP client| MCP[MCP server]
  MCP --> DB[(PostgreSQL + pgvector)]
  API --> DB
  Graph --> CP[(LangGraph checkpoints)]
  ```

---

## Component responsibilities

### Frontend (`packages/frontend`)

- Ticket queue and ticket detail views
- Run copilot action
- Display classification, evidence, draft, and quality check
- Human review actions: approve / edit / reject
- Never talks to the model or MCP server directly

### API (`packages/backend`)

- REST surface for tickets, knowledge search, and runs
- Application entrypoint for workflow execution
- Owns CORS, config, and request validation
- Starts graph runs and resumes them after review

### Workflow (`packages/backend/app/graph`)

- Deterministic multi-step flow with one human interrupt
- LLM used for classification, drafting, and checking
- State checkpointed so review can resume later

### MCP Server (`packages/mcp_server`)

- Small tool surface for side-effecting / data operations
- Isolates ticket and knowledge access behind explicit tools
- Invoked by the backend over stdio

### Data store

- Postgres stores customers, tickets, messages, articles, and chunks
- pgvector stores embeddings for semantic retrieval
- LangGraph checkpoints persist interrupted run state

---

## Workflow detail

### Nodes

| Node | Roles |
| ---- | ----- |
| load_ticket | Load ticket, customer, and message history via MCP get_ticket |
| classify | Propose category, priority, confidence, and short rationale |
| retrieve | Build a search query and call MCP search_knowledge |
| draft | Generate a grounded customer reply from ticket + evidence |
| check | Assess grounding/risk and whether human review is needed |
| wait_for_review | Interrupt execution until an agent decision arrives |
| record_reply | On approve/edit, write the final reply via MCP add_ticket_message |

### Human-in-the-loop

The graph pauses at `wait_for_review`.

Resume payload:

```JSON
{
    "action": "approve" | "edit" | "reject",
    "edited_body": "optional",
    "note": "optional"
}
```

Routing:

- `approve` or `edit` → `record_reply` → end
- `reject` → end without writing a ticket message

This guarantees no customer reply is stored automatically.

---

## MCP tool surface

Kept intentionally small:

| Tool | Purpose |
| ---- | ----- |
| get_ticket | Fetch ticket + customer + messages |
| search_knowledge | Semantic search over help-center chunks |
| add_ticket_message | Append an agent/system message after approval |

Why MCP:

- makes tool boundaries explicit
- keeps workflow code from growing into an unstructured repository of DB calls
- demonstrates a realistic agent-tool separation

What stays outside MCP:

- LLM reasoning
- review interrupt/resume
- HTTP API concerns

---

## Data model (high level)

### Support domain

- `customer`
- `ticket`
- `ticketmessage`

### Knowledge domain

- `knowledge_article`
- `knowledge_chunk` with `vector(768)` embeddings

### Workflow persistence

- LangGraph checkpoint tables in Postgres

---

## Retrieval design

1. Seed a compact help center
2. Chunk article text
3. Embed chunks with `BAAI/bge-base-en-v1.5` via fastembed
4. At query time, embed the search text and rank by cosine distance in pgvector
5. Pass top chunks into the draft step as visible evidence

The UI shows retrieved passages so reviewers can judge grounding quality.

---

## Trust and safety constraints

- No auto-send path
- Human approval required for ticket writes
- Quality-check node can force attention on weak or sensitive cases
- Synthetic data only; no production customer integrations

These constraints are product decisions, not afterthoughts.

---

## Runtime topology (local)

| Process | Role |
| ----- | ----- |
| `docker compose` Postgres | Primary data store |
| FastAPI backend | API + workflow orchestration |
| MCP server subprocess | Tool execution over stdio |
| React frontend | Agent UI |

The backend spawns the MCP server when tools are called. The frontend only needs the API.

---

## Non-goals

This project intentionally does not include:

- authentication/authorization
- multi-tenant SaaS concerns
- live Zendesk/Intercom sync
- multi-agent debate patterns
- deployment hardening for production traffic

The scope is optimized for a clear, reviewable portfolio narrative.

---

## Extension points

If continued beyond the portfolio MVP:

- persist and display a full run timeline in the UI
- stronger citation-to-sentence linking in drafts
- evaluation harness over a fixed ticket set
- replace stdio MCP with a networked transport for separate deployment
- add authentication and audit logging