---
name: freelance-marketplace-applications
description: Use when Max shares Upwork/freelance job links.
version: 1.0.0
triggers:
  - upwork job link
  - freelance proposal
  - apply to job
  - job lead
  - update brain or apply
mutating: true
---

# Freelance Marketplace Applications (Upwork et al.)

Class-level workflow for "update brain or apply"-style requests: Max drops one or
more freelance job links (usually Upwork Best Matches) and wants them applied,
or at minimum recorded. This skill covers the full path from fetch to submit.

## Contract

When full application is blocked (bot wall, missing consent, user unavailable),
the durable fallback is ALWAYS logging the leads to the brain + drafting grounded
proposals — never just replying "blocked". Deliver a ledger, drafts, and a clear
one-action unlock for the user.

## Workflow

### 1. Fetch the job posts — expect a bot wall

Upwork serves Cloudflare 403 to bot fetchers (scrapling stealthy_fetch,
real_chrome, web_extract) from Max's IP. A 403 with a Cloudflare Ray ID is a
wall, not a transient blip — do NOT hammer retries. Route around it:

a. **Fastest:** ask Max to paste the job descriptions (he's usually already on
   the apply pages).
b. **Drive his real Chrome** via computer_use (needs his logged-in session).

Do NOT use gstack browse for this: its OSS checkout lives under
`~/Desktop/Projects/oss/`, which the Hermes process cannot read (macOS Desktop
TCC → EPERM on content reads; metadata `ls` works, `cp`/bun get EPERM). This
surfaces as bun "Module not found" on an existing file. Same applies to gbrain
(its source also lives on Desktop) — use the LLM Wiki as the brain instead.

### 2. Computer-use capture failing (0x0 frames)

If `computer_use` captures return empty 0x0 frames while
`hermes computer-use doctor` passes, the direct screen-capture consent is
missing. Fix:
```bash
~/.local/bin/cua-driver permissions grant   # binary is NOT on PATH
```
Then the user must click "Allow" on the macOS `universalAccessAuthWarn` dialog
(agent must NOT click permission dialogs itself). Verify with one capture
before starting the flow.

### 3. Brain-first: log leads

Create `reports/upwork-job-leads-<YYYY-MM>.md` in the LLM Wiki
(`/Users/maxsmacmini/Google Drive/Obsidian/LLM Wiki`) with:
- status legend (`lead` / `applied` / `declined`)
- per job: title, Upwork job ID (`~02208...`), apply URL, source/date, fit notes
- `## Blockers & next actions` checklist
- `## Learnings` — capture what broke this session so it isn't rediscovered
- a note when gbrain CLI was unavailable and why the wiki was used instead

Follow wiki discipline: search before write (no duplicates), frontmatter
(`type: report`, tags from SCHEMA taxonomy), bump index.md count + Reports line,
append log.md entry.

### 4. Draft grounded proposals

- Ground every claim in Max's real proof, never invented credentials:
  - Next.js apps on Cloudflare Pages (maxpetrusenko.com is the reference)
  - Brownfield/legacy migration (FileMaker → S3 + TypeScript services, TTE work)
  - TypeScript/Node depth, agent-infra operations, CI/deploy verification
- If the full description wasn't captured, mark drafts explicitly as
  title-only: "verify against the actual posting before submit."
- Draft shape that works:
  1. Opening fit statement naming the stack the client named
  2. 2–3 concrete proof bullets tied to the posting's keywords
  3. 1–2 sharp clarifying questions (product user base / worst legacy surface)
  4. Close with a short call or paid trial task offer
- Save drafts to `~/upwork-proposals-<YYYY-MM>.md` so they survive the session.

### 5. Submit gate (external action)

Submitting a proposal is a public-facing external action using Max's connects:
he reviews the composer before the submit click, always. Iterate drafts against
the real posting (requirements, budget, client tone) before finalizing.

## Pitfalls

- Do NOT full-tree `find` over Google Drive / Documents / Downloads from Hermes
  terminal on maxsmacmini — it hangs (timeouts). Use bounded `ls` of specific
  directories instead.
- Upwork job IDs in URLs (`~02208...`) are stable identifiers — record them in
  the ledger even if the rest of the page is unreachable.
- If a skill governing this class (career-application-negotiation) is
  user-owned, don't attempt writes to it — create/extend curator-managed
  skills only, and recommend `hermes curator adopt` for the user-owned one.
