---
name: tantrastudio-whatsapp-agent
description: "Use when changing the TantraStudio WhatsApp reply agent. server.js API interception, intent gating, drafts/approvals, wa_pipeline, reply-checker evals."
version: 2.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [tantra, client-project, whatsapp, intent-router, wa-pipeline, evals]
    related_skills: [tantrastudio-project, tantrastudio-site, tantrastudio-app, tantrastudio-concierge, tantrastudio-content, tantrastudio-bookings]
---

# TantraStudio — WhatsApp reply agent

Parent router: `tantrastudio-project` — its ALWAYS-APPLY invariants bind this lane too; read them first.

The two standing rules that bind this lane live with the code they govern: the **MIRROR RULE** (every `/api/*` change must be mirrored in `server.js`) is in `tantrastudio-app` → ALWAYS-APPLY RULES, and the **conversation-loop + handoff contract** (ask cap, duplicate-inbound idempotency, never echo raw visitor text, help = immediate handoff) that governs `src/whatsapp-intake-flow.js` is in `tantrastudio-concierge` → ALWAYS-APPLY RULES. Read both before changing intent gating, the reply loop or the drafts/approvals UI.

## Reference index
Open the file before working in that area.
- `references/whatsapp-agent-architecture.md` — server.js API interception, anti-spam + intent gating, and the WA agent inbound/draft/approval architecture.
- `references/auto-reply-fallback-2026-08-06.md` — auto-reply fallback (approval + timeout): env knobs, guards, double-send guard.
- `references/single-agent-router.md` — single-agent WA router: bridge disabled, v3 router mode, practitioner roster, qualification handoff, self-healing, pitfalls.
- `references/mini-whatsapp-agent-breakage-2026-08-13.md` — the mini WA agent breakage modes and the 2026-08-14 resolution.
- `references/intent-router-v5-merge-2026-08-17.md` — agent cooperation protocol, v5 intent recovery, Luna delegation.
- `references/mini-whatsapp-agent-breakage-2026-08-16.md` — Mini WhatsApp Agent Breakage #4 — dual-agent collision (2026-08-16)
- `references/reply-checker-and-eval-2026-08-11.md` — Reply-Checker & Regression Eval Infrastructure
- `references/roster-notion-router-2026-08-16.md` — Tantra Studio WA Router Roster — Notion Source + jid Matching (2026-08-16)
- `references/v4-router-voice-merge-2026-08-16.md` — wa-cli-loop.sh v4 — Router + Voice/Multilang Merge (2026-08-16)
- `references/wa-lane-detection-live-enable.md` — WA lane detection & live-enable safety
- `references/wa-lane-hardening-2026-08-17.md` — WA lane hardening batch (2026-08-17/18) — full messages, escalation transport, intent lanes, archive, agent route
- `references/wa-lane-test-architecture-2026-08-16.md` — WA lane test architecture — prod-divergence fix (2026-08-16)
- `references/whatsapp-client-intake-loop-invariant.md` — WhatsApp client-intake loop invariant
- `references/whatsapp-reply-agent-loop.md` — TantraStudio WhatsApp reply agent loop (max-mini)
- `references/jams-lane-2026-09-16.md` — the "where are the tantra jams?" concierge reply: scripted text, JAM_RE boundary rule, why not to fetch at reply time, deploy-is-install (60s cron re-imports, no restart verb), the four-step verification, and the stale guard harness.