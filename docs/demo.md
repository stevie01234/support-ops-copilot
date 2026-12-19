# Demo Guide

This document is the longer talk track for presenting Support Operations Copilot.

Use the root README short demo for skimming. Use this file when preparing a live walkthrough.

---

## Goal

Show that the system is:

1. grounded in retrieved knowledge
2. inspectable step by step
3. human-controlled before any customer-facing write

This is not a generic chatbot demo.

---

## Before you start

### Services

- Postgres via Docker
- Backend on `http://localhost:8000`
- Frontend on `http://localhost:5173`

### Prepare two tickets

Pick one **clear** ticket and one **ambiguous** ticket from the seed data.

Good clear examples:
- password reset email not arriving
- account restricted after failed payment
- SAML SSO setup question
- API rate limit / 429 question

Good ambiguous examples:
- vague dashboard numbers complaint
- broad feature request
- mixed billing + product issue with incomplete context

Have both ticket URLs/IDs ready before the demo.

---

## Recommended runtime: 5–7 minutes

| Segment | Time | Purpose |
|--------|------|---------|
| Framing | 30s | Set expectations |
| Happy path | 2–3 min | Show full grounded workflow |
| Human approval | 1 min | Show edit + write |
| Contrast case | 1–2 min | Show uncertainty / reject |
| Architecture | 45s | Explain system boundary |
| Buffer / questions | 1 min | Handle follow-ups |

---

## Talk track

### 1. Framing

> This project is a support operations copilot for an internal agent workspace.
>
> The agent can run a workflow that classifies the ticket, retrieves relevant help-center evidence, drafts a reply, and then pauses for human review.
>
> The important constraint: it never auto-sends a customer reply.

### 2. Open the clear ticket

> I’ll start with a relatively clear case so we can see the full path under good conditions.

Point out:
- subject
- customer context in the sidebar
- existing conversation history

### 3. Run Copilot

Click **Run Copilot**.

As results appear, narrate each section:

#### Classification
> First it proposes a category and priority, with a confidence score and short rationale.

What to highlight:
- whether category looks right
- whether priority is conservative/sensible

#### Retrieved evidence
> Next it retrieves passages from a small mock help center. These are the sources the draft should rely on.

What to highlight:
- top chunk titles
- scores
- that evidence is visible, not hidden

#### Draft reply
> Then it generates a suggested customer reply conditioned on the ticket and retrieved evidence.

What to highlight:
- tone
- whether claims appear supported by the evidence above

#### Quality check
> Finally a check step flags weak grounding or cases that should stay with a human.

What to highlight:
- ok / needs attention
- review recommended badge, if present
- any listed issues

### 4. Edit and approve

> Because this is operations software, the agent stays in control.

Do this live:
1. Change one sentence in the draft
2. Click **Approve**
3. Scroll to the conversation and show the new agent message

> The approved text is written back to the mock ticket only after explicit review.

### 5. Contrast case

Open the ambiguous ticket and run the copilot again.

> On messier inputs, the value is not forcing a perfect answer. It’s surfacing uncertainty and preserving a human decision.

Possible outcomes to point out:
- weaker evidence
- lower confidence
- quality-check warnings
- a draft that should not be sent as-is

Then click **Reject**.

> Rejection ends the run without adding a customer reply.

### 6. Architecture close

> From a systems perspective:
>
> - the React app talks only to FastAPI
> - FastAPI starts and resumes a LangGraph workflow
> - ticket and knowledge operations go through a small MCP tool server
> - Postgres with pgvector stores tickets and embeddings
>
> That keeps a clean boundary between product workflow and tool execution.

If useful, open `docs/architecture.md` or a simple diagram here.

---

## Backup API demo

If the UI is unavailable, use the API path.

### Start a run

```bash
curl -s -X POST http://localhost:8000/api/runs \
  -H "Content-Type: application/json" \
  -d '{"ticket_id":"TICKET_UUID"}' | jq
```

---

## What questions this demo answers well

- How do you keep the model grounded?
- Where does human control sit?
- How is the workflow inspectable?
- Why MCP instead of calling the DB from every node?
- What happens when the confidence is low?

---

## What not to spend time on

Unless asked, skip:

- dependency installation details
- seed script internals
- embedding model debates
- long code walkthroughs
- deployment hardening

Those are useful follow-ups, not the core story

---

## Failure handling during a live demo

| Problem | Fallback |
| ------- | -------- |
| Copilot run fails | Switch to prepared API response screenshots or curl |
| Retrieval looks weak | Use the contrast-case narrative: “this is exactly when human review matters” |
| Approve doesn't refresh UI | Reload ticket page and show message history |
| MCP tool error | Explain the boundary and show backend error detail |

The point of this project is operational trust: visible retrieval, explicit review, and a small tool surface. That’s the difference between a chat demo and a support workflow copilot.