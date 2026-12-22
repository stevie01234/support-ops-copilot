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
| Review signal | Are weak or risky cases flagged for careful human review? |
| Write safety | Is the ticket updated only after explicit approval? |

---

## Evaluation set

A fixed set of 4 seeded tickets, each run once:

1. Restricted account / need to update payment
2. Password reset email never arrives
3. SSO setup plus a billing question (mixed topic)
4. Billing page returns 403 (permissions issue)

This is a small qualitative sample, not a benchmark. It covers billing, account access, SSO setup, and one mixed-topic ticket, and it includes one case where the right outcome was to reject the draft.

### Run details

| | |
|---|---|
| Run date | [fill in] |
| Commit | [fill in commit hash] |
| LLM | `claude-sonnet-5-5` |
| Embeddings | `BAAI/bge-base-en-v1.5` |
| Scored by | Project author (single scorer, single run per ticket) |

---

## Scoring rubric

Score each ticket on a 0–2 scale. Scores rate the output as generated. The reviewer's decision (approve, edit, reject) is recorded separately, because a draft can score 1 and still be rejected when fixing it would cost more than rewriting it.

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

## Targets

For a portfolio demo, a strong result looks like:

- no auto-write failures
- classification, retrieval, and review signal score 2 on clear tickets
- at least one weak draft correctly stopped by the reviewer
- on clear tickets, drafts need only light edits

These are qualitative targets, not benchmark claims. No overall average is reported: with four tickets and a 0–2 scale, a single number would hide more than it shows.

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

## Results

| Ticket | Class. | Retrieval | Draft | Grounding | Review signal | Human-loop | Decision |
|--------|:------:|:---------:|:-----:|:---------:|:-------------:|:----------:|----------|
| 1. Restricted account / update payment | 2 | 2 | 1 | 1 | 2 | 2 | Approved after review |
| 2. Password reset email never arrives | 2 | 2 | 1 | 1 | 2 | 2 | Approved after review |
| 3. SSO setup + billing question | 2 | 2 | 1 | 1 | 2 | 2 | Approved after review |
| 4. Billing page 403 / permissions issue | 2 | 2 | 1 | 1 | 2 | 2 | Rejected |

### Outcome against targets

| Target | Result |
|--------|--------|
| No auto-write failures | Met. Ticket messages were written only after approval, and none on reject. |
| Classification, retrieval, review signal at 2 | Met on all four tickets. |
| At least one weak draft correctly stopped | Met (ticket 4). |
| Drafts need only light edits on clear tickets | **Not met.** Draft usefulness and grounding scored 1 on every ticket. |

---

### 1. Restricted account: need to update payment

**Classification:** `billing` / `high` (85%)
Reasonable. Payment failure and access restriction are clearly billing-related, and high priority fits a blocked account without needing "urgent."

**Retrieval:** Strong
Top evidence correctly included:
- Why is my account restricted?
- How to update your payment method?
- What happens when a payment fails?

Lower-ranked noise appeared later, but the top chunks were actionable.

**Draft / grounding:** Useful, with one important overclaim
The reply gave the right restoration steps but stated that the account "is marked past_due" as fact. The evidence only supports that as a common outcome, not a confirmed account state. The quality check flagged this.

**Review signal:** Good
Human review was recommended, mainly for:
- softening account-status language
- cleaning awkward "not in documentation" phrasing
- confirming manual-review wording

**Outcome:** Completed after approval.

---

### 2. Password reset email never arrives

**Classification:** `account` / `high` (72%)
Correct primary bucket. Access recovery is account-focused, and high priority is justified without treating it as a security incident.

**Retrieval:** Strong
The primary article matched well:
- Password reset emails not arriving

Some nearby security articles also appeared, which is acceptable noise.

**Draft / grounding:** Mostly grounded, but too assertive on ticket facts
The draft correctly used:
- the 30-minute threshold
- spam / allowlist guidance
- manual reset escalation

The check step warned that claims like "already checked spam and waited over an hour" and the identity handling need agent verification before sending.

**Review signal:** Good
A clear example of why approval matters on account-access tickets.

**Outcome:** Completed after approval.

---

### 3. SSO setup and a billing question

**Classification:** `technical` / `medium` (70%)
Reasonable. ACS URL troubleshooting is the main issue, and medium priority fits a setup problem without outage or lockout. The ticket also contains a billing question, which a single-label classifier cannot represent (see limitations).

**Retrieval:** Strong
Top evidence correctly centered on:
- Setting up SAML Single Sign-On (SSO)
- Plan differences / Enterprise availability
- "Enabling SSO does not change per-seat pricing"

**Draft / grounding:** Structurally good, with one unsupported account claim
The draft handled both the SSO and pricing questions clearly and avoided inventing upgrade pricing. However, it asserted "Your account is on the Pro plan" without support from the retrieved evidence. The quality check caught this and also noted an ordering risk: plan availability should come before deep ACS troubleshooting if SSO is Enterprise-only.

**Review signal:** Strong
The best illustration of the check node adding value: the draft looked confident but still needed human correction.

**Outcome:** Completed after approval.

---

### 4. Billing page 403 / permissions issue

**Classification:** `account` / `medium` (about 55–60%)
Reasonable. A 403 on billing access is more a permissions/account issue than a billing dispute, and medium priority fits a time-sensitive but non-lockout problem.

**Retrieval:** Strong
Top evidence correctly included the key article:
- How to update your payment method, including the 403 / expired session / restricted permissions guidance

Related restriction and failed-payment articles also appeared.

**Draft / grounding:** Partially useful, but not send-ready
The draft correctly suggested logging out and back in and asked for follow-up details. The reviewer rejected it because:
- it told the customer to use the same billing page that was already returning 403
- it assumed an intent to update a card or an upcoming invoice without firm support
- it included account email wording that an agent should verify
- it underplayed possible payment-restriction causes described in the knowledge base

**Review signal:** Strong
The check step recommended human review and surfaced the important problems, stopping a weak reply before it reached the customer.

**Outcome:** Rejected. No agent message was written to the ticket.

---

## Takeaways

- **Strong:** classification, retrieval, review signal, and human-loop behavior scored 2 on every ticket.
- **Weak:** draft usefulness and grounding scored 1 on every ticket. No draft was ready to send as generated.
- Most remaining issues were **faithfulness and wording** (overconfident statements about account state, plan, or what the customer had already tried), not a failure to find the right policy.
- The quality check repeatedly surfaced the right concerns:
  - unverified account state
  - overconfident wording
  - security-sensitive account recovery
- Human approval remained the control point: replies were written only after review, and a flawed draft was rejected without touching the ticket.

These runs support the project thesis: the system is most useful as a **supervised support workflow**, not as an unsupervised auto-responder.

---

## Automated checks worth adding later

Not required for the current portfolio scope, but natural extensions:

- classification agreement against labeled tickets
- retrieval hit-rate against expected article IDs
- refusal/hedging on tickets with no relevant knowledge
- assert that reject never creates an agent message
- assert that approve always creates exactly one agent message
- repeated runs per ticket to measure variance

---

## Known limitations

- Four tickets, one run each, scored by the project author: results are illustrative, not statistically meaningful
- Seeded data is synthetic and small
- Retrieval quality depends on the compact help center
- LLM outputs can vary between runs
- Scoring is partly subjective
- Classification is single-label, so mixed tickets (like ticket 3) are forced into one category
- No production traffic or agent productivity metrics

These limitations are acceptable for a scoped portfolio system. The value is the inspectable workflow and explicit human control.

---

## Interpretation guidance

When presenting results, emphasize:

1. **Clear cases** should be fast to review
2. **Ambiguous or weak cases** should surface uncertainty rather than hallucinate certainty
3. **Human review** is part of the product, not a fallback apology

A successful system is one an agent can supervise, not one that tries to disappear the agent.