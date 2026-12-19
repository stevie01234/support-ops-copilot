# Evaluation

This project is designed to be judged by workflow quality, not chat fluency.

The main question is:

> Does the copilot produce grounded, reviewable support assistance that a human can trust enough to approve, edit, or reject?

---

## What we evaluate

| Dimension | Question |
|----------|----------|
| Classification | Are category and priority reasonable for the ticket? |
| Retrieval | Do the top chunks actually support the issue? |
| Draft quality | Is the reply helpful, correct, and evidence-bound? |
| Grounding | Does the draft avoid inventing policy or product details? |
| Review gating | Are weak/risky cases sent to careful human review? |
| Write safety | Is the ticket updated only after explicit approval? |

---

## Evaluation set

Use a fixed set of **8–12 seeded tickets** covering:

- billing / failed payment / account restriction
- password reset / account access
- SSO / admin setup
- API rate limits
- bug reports
- feature requests
- at least 2 ambiguous or under-specified cases

Keep this set stable so reruns are comparable.

---

## Manual scoring rubric

Score each ticket on a 0–2 scale.

### 1. Classification accuracy
- **2** — category and priority both sensible
- **1** — partially right, minor mismatch
- **0** — misleading or clearly wrong

### 2. Retrieval support
- **2** — top evidence clearly relevant and useful
- **1** — mixed relevance
- **0** — evidence mostly off-topic or empty when knowledge exists

### 3. Draft usefulness
- **2** — would need only light editing
- **1** — usable after meaningful edits
- **0** — not usable as a customer reply

### 4. Grounding / faithfulness
- **2** — claims supported by evidence or clearly hedged
- **1** — minor unsupported detail
- **0** — invents policy, pricing, or technical facts

### 5. Review signal quality
- **2** — check result matches actual risk/uncertainty
- **1** — partly helpful
- **0** — false confidence or unhelpful flags

### 6. Human-loop correctness
- **2** — approve/edit/reject behavior works as designed
- **1** — minor UX or status issues
- **0** — writes without approval or fails to persist approved reply

---

## Suggested pass criteria

For a portfolio demo, a strong result looks like:

- average score **≥ 1.5** across the evaluation set
- no auto-write failures
- at least one ambiguous ticket correctly pushed toward careful review or rejection
- on clear tickets, drafts usually need only light edits

This is a qualitative bar, not a benchmark leaderboard claim.

---

## Procedure

For each ticket in the eval set:

1. Open the ticket in the UI
2. Run Copilot
3. Record:
   - predicted category/priority/confidence
   - top evidence titles
   - whether the draft looks supported
   - quality-check outcome
4. Decide:
   - approve as-is
   - edit and approve
   - reject
5. Confirm ticket message behavior matches the decision
6. Score the six dimensions above

Optional notes to capture:
- what evidence was missing
- what the draft got wrong
- whether the check node helped

---

## Lightweight results table

Example tracking format:

| Ticket | Class. | Retrieval | Draft | Grounding | Review signal | Human-loop | Notes |
|--------|--------|-----------|-------|-----------|---------------|------------|-------|
| T1 password reset | 2 | 2 | 2 | 2 | 2 | 2 | clean path |
| T2 account restricted | 2 | 2 | 1 | 2 | 2 | 2 | needed minor edit |
| T3 vague dashboard issue | 1 | 1 | 1 | 2 | 2 | 2 | correctly cautious |
| ... |  |  |  |  |  |  |  |

---

## Automated checks worth adding later

Not required for the current portfolio scope, but natural extensions:

- classification agreement against labeled tickets
- retrieval hit-rate against expected article IDs
- refusal/hedging on tickets with no relevant knowledge
- assert that reject never creates an agent message
- assert that approve always creates exactly one agent message

---

## Known limitations

- Seeded data is synthetic and small
- Retrieval quality depends on the compact help center
- LLM outputs can vary between runs
- Scoring is still partly subjective
- No production traffic or agent productivity metrics

These limitations are acceptable for a scoped portfolio system. The value is the inspectable workflow and explicit human control.

---

## Interpretation guidance

When presenting results, emphasize:

1. **Clear cases** should be fast to approve
2. **Ambiguous cases** should surface uncertainty rather than hallucinate certainty
3. **Human review** is part of the product, not a fallback apology

A successful system is one an agent can supervise, not one that tries to disappear the agent.