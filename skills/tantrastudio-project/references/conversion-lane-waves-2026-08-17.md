# Conversion-lane waves + concierge bug hunt (2026-08-17)

Session: 7 read-only lane audits (homepage conversion, referral funnel, images, nav/IA, inquiry/agent, SEO containment, measurement) → lane plan files → sequential implementation waves with a per-wave review agent. Two real bugs found and fixed (DeepSeek reasoning-token budget, chat statelessness). Reusable patterns below.

## Wave-implementation + per-wave review protocol (Max-mandated)

Max's process for multi-lane site work: read-only audit agents → ONE plan file per lane in `docs/plans/lanes/` (README + lane-01..07 with exact copy, gates, out-of-scope) → implement in SEQUENTIAL waves (never parallel — parallel agents race the git index and CI on the same repo) → a READ-ONLY review agent after EACH wave BEFORE the next wave starts, so a broken wave can't pile edits on top of it. Final consolidated report carries the phrase Max expects: "Review ready".

- Implementation agent contract (proven across waves): read the lane file first (it is the authoritative spec), never `git add -A`, commit in logical chunks with conventional messages, run validate-site.py + node --check + tests before push, watch CI, wait ~30s edge lag, live-verify with curl greps. Pass an output_schema.
- Review agent contract: read-only (no edits/commits/pushes/deploys), verify the implementation agent's claims with its OWN evidence (git log, curls, runtime browser checks, conversation tests), report PASS/FAIL per check + overall READY/BLOCKED.
- Wave 1 review included a RUNTIME privacy check: served the site locally, typed a unique test string into the chat, asserted it appeared in NO analytics event/network payload. Static reads alone are not enough for privacy claims.
- Wave 2 review tested 5+ real conversations (sequential POSTs, same visitorId+conversation_id) watching for repeated questions, forgotten answers, over-qualification, broken handoff — not just a single happy-path curl.

## BUG 1 — DeepSeek reasoning models: max_tokens caps reasoning_content + content TOGETHER

`deepseek-v4-flash` (and reasoning models generally via `chat/completions`) spend `max_tokens` on BOTH `reasoning_content` and `content`. The concierge had `max_tokens: 300`; short queries fit, but complex qualification queries ("I am looking for couples tantra in London") burned the whole budget on reasoning and returned `content: ""` → `fallback: true`. Symptom profile: simple messages work, longer/multi-field ones fall back non-deterministically; raw API shows `finish_reason: "length"`, `content: ""`, long `reasoning_content`.

Fix: `max_tokens: 3000` in `src/concierge.js` callDeepSeek (commit 99ad47c). Verified: 4000 → finish=stop with real content; 3000 with the real buildInstructions prompt → 493-char reply. `deepseek-chat` (non-reasoning) returns content directly with no reasoning_content — a possible cheaper/faster alternative if reasoning overhead matters.

Diagnostic recipe that found it:
1. Direct API test with the model: POST `https://api.deepseek.com/chat/completions` with `.env.local` DEEPSEEK_API_KEY, print `choices[0].finish_reason`, `message.content.length`, `message.reasoning_content.length`. Empty content + long reasoning + finish=length = token-budget starvation.
2. Isolate content vs state: same message with fresh visitorIds (fallback pattern followed CONTENT, not state → not the statelessness fix).
3. IMPORTANT: when testing the concierge module locally via node, `source .env.local` FIRST — without it `config.deepseekKey` is undefined and `callDeepSeek` returns '' → `provider_unavailable`, a false negative that looks identical to the bug.

## BUG 2 — chat.js statelessness (fixed in Wave 2, commit 7a19c9c)

Old widget POSTed only the current message `{messages:[{role:'user',content:text}]}` → backend had no memory per turn → the 5-field qualification could never actually run; "Qualified lead" handoff was a raw join of last-3 messages.

Fix (Max-approved bounded-history design): client mints `conversation_id` (localStorage), sends `{conversation_id, latest_message, visitorId}`; server rebuilds context from persisted store messages (`Store.getWebsiteChatMessages`) — server owns state. NEVER resubmit full conversation history from the browser on a somatic/intimacy-adjacent service. Payload shape doubles as the deploy-version check: new build accepts `latest_message`; old build 400s with `messages_required`.

Verified live after fix: turn 1 "couples tantra in London" → turn 2 "female practitioner, budget around 400" → reply references London/couples AND produces the handoff link `wa.me/19542759666?text=Qualified lead from tantrastudio.app - ...`.

## Deploy-version checking when Coolify CLI is flaky

`coolify app deployments list` often dies (`context deadline exceeded` on the tailnet host) exactly when you need it. Reliable alternatives:
- Payload-shape probe (chat endpoint): POST the NEW payload shape → accepted (200/real reply) = new build live; old-shape error (`messages_required`) = old build. This beat the CLI every time.
- Auth-route probe (from runbook): 403 on a new authOk-protected route = new build live.
- During deploy-in-progress, endpoint 403/400 ≠ code bug — re-probe after the deploy row shows finished. A fresh manual `coolify deploy uuid ...` un-stuck a deploy that had sat in_progress ~35min.

## Analytics corrections (Max review of the audits — apply to any analytics claims)

- **Cloudflare Web Analytics does NOT support custom events** (CF docs/FAQ). Fixing the CF token can only restore page/performance analytics — it can NOT back `cta_clicked`, `chat_*`, `ab_variant_*`, or any funnel. Product events need PostHog (EU cloud, cookieless `persistence:'memory'`, person_profiles identified_only) or an own event store. CF WA = traffic analytics only.
- Don't claim "zero behavioral data collected" from a dead custom-event path alone — CF edge/Web Analytics may still collect; verify the dashboard. Precise phrasing: "the custom behavioral-event pipeline is not producing usable persisted events; the A/B test is effectively blind."
- Site-wide CF beacon placeholder token `ba49437aa7e142328a413b0c8724df88` is NEVER swapped by CI (publish-site.yml has no token-replacement step) — the pricing A/B test fires into a dead beacon. `data-track` capture layer in analytics.js is also 100% inert (no element ever got the attribute).
- Privacy (non-negotiable for this site): NEVER send chat free-text to analytics (Wave 1 fixed: `ts:chat-message-sent` detail = `{chars, messageIndex}` only, no text); never log raw wa.me hrefs (they contain user-typed request text) — log a `prefill_variant` category; no session replay of the chat panel.

## Unsplash/hero-image note (extends 2026-08-16 reference)

- Max's image rule held: show verified options (HTTP 200, credit, vision-checked, non-sexualized), let HIM pick; he picked the Bali meditation-circle (#1) — never auto-apply.
- The image audit flagged the meditation-circle hero reads as group ritual, not "trusted practitioner introduction" — both the lane reviewer and the image agent independently flagged it; surfaced to Max as his call, not changed unilaterally.

## Lane plan files (implementation-ready, Max-reviewed)

`~/Desktop/Projects/tantraStudio/docs/plans/lanes/` — README.md (priority order + cross-lane deps + Max's corrections checklist) + lane-01..07. Priority: S0A privacy fix → Lane 7 S0B PostHog (needs Max's account) → Lane 6 og/twitter restore → Lane 5 agent fixes → Lane 1 homepage → Lane 2 referral → Lane 3 images → Lane 4 nav PR. Key Max corrections baked in: CF WA can't do custom events; Unsplash attribution encouraged not required; "Start an inquiry" → opens chat (not /inquiry); "Explore the global network" must NOT point to /blog under that wording; 5 modality cards stay informational with ONE lane-seeded CTA (not 5 WA links); bounded history not full resubmission.
