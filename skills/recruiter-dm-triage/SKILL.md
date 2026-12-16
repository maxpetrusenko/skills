---
name: recruiter-dm-triage
description: Use for recruiter DM triage before Max replies.
version: 1.0.0
author: Hermes Agent
license: MIT
triggers:
  - LinkedIn recruiter DM
  - recruiter message
  - staffing agency outreach
  - job opportunity DM
  - decide whether to reply
  - draft recruiter response
mutating: false
metadata:
  hermes:
    tags: [career, recruiting, linkedin, outreach, compensation, drafting]
    related_skills: [career-application-negotiation, outreach-verification]
---

# Recruiter DM Triage

## Contract

Evaluate one recruiter or staffing-agency thread for Max and return a grounded decision packet. Research enough to decide whether the opportunity is worth pursuing, but do **not** send messages, share documents, schedule calls, or create calendar events unless a parent/foreground agent explicitly owns those writes.

This skill covers career outreach triage over LinkedIn, email, WhatsApp, and similar channels when the task is: verify, benchmark pay, decide fit, and draft the reply.

## When to Use

Use this skill when Max or a parent agent provides a recruiter thread and asks whether to reply, how to reply, whether to take a call, whether the role is worth pursuing, or what compensation/rate range is reasonable. It is especially relevant for LinkedIn DM/calendar lanes where a subagent must research and draft but must not perform external writes.

## Default Output

When the caller asks for a machine-readable result, follow their schema exactly. Otherwise return these fields concisely:

1. company/client and recruiter/vendor;
2. role title and location/hybrid expectation;
3. pay findings with source quality noted;
4. fit decision: pursue / no-fit / review / nurture-only;
5. recommended action;
6. exact draft message if a reply should be sent;
7. risk notes;
8. sources.

## Workflow

1. **Read the thread state first**
   - Identify whether the role is live, filled, stale, or ambiguous.
   - If the recruiter has already said the role is filled, do not over-invest; the usual outcome is a warm close-out/nurture reply.
   - Preserve any constraints Max already asked about: JD, comp/rate, hybrid/on-site, hands-on vs consulting, visa, contract type, etc.

2. **Verify opportunity and parties**
   - Check the recruiter/vendor and client with public sources when possible.
   - Prefer the client company's official careers page for role title, duties, location, hybrid status, and posted salary band.
   - Staffing-agency websites and LinkedIn profiles help verify existence, but they do not validate pay or availability by themselves.

3. **Benchmark pay**
   - Use the official salary band first when available.
   - Add directional comparables from Levels.fyi, Glassdoor, Blind snippets, ZipRecruiter, and staffing/contract-rate guides, clearly labeling source quality.
   - For contract roles, convert vague recruiter language like `market rate` into a target range and ask for W2/C2C/benefits/term details before recommending a call.

4. **Assess fit**
   - Compare the role against Max's likely strengths and stated constraints.
   - For AI engineering roles, separate hands-on agent/RAG/platform/product engineering from advisory/consulting-only roles.
   - Hybrid commute requirements can be a gating factor even when the technical fit is strong.

5. **Draft conservatively**
   - If pursuing: draft a concise reply that confirms interest, asks any missing gating questions, and offers scheduling windows.
   - If filled: draft a gracious close-the-loop reply that preserves the recruiter relationship and asks to be kept in mind for similar live roles.
   - If suspicious or mismatched: draft either a clarification ask or no-reply recommendation.

## Risk Notes To Watch

- Recruiter uses the wrong candidate name or inconsistent role details: yellow flag for mass outreach/thread mix-up; include it in risk notes, but do not automatically disqualify if the client/role details check out.
- `Market rate` without a concrete range: do not recommend a call until comp structure is clarified unless the role is unusually strategic.
- Public posting remains visible after recruiter says filled: treat the posting as potentially stale; do not assume the recruiter is wrong.
- Requests for sensitive identifiers, passwords, portals, or unusual uploads: stop and escalate to explicit user approval.

## Reference Cases

- `references/amex-pyramid-ai-engineer-2026-08.md` — filled AMEX Sr AI Engineer role via Pyramid Consulting; official AMEX salary band + public comparables; warm close-out draft pattern.

## Related Skills

- `career-application-negotiation` covers broader resume proof, salary negotiation, and application packets. If curator-managed in the future, merge this workflow there or cross-link it.
- `outreach-verification` covers scam/phishing verification when the outreach asks for risky actions or identifiers.
