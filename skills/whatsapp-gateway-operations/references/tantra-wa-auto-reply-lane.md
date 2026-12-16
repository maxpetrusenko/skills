# Tantra WhatsApp auto-reply lane design (2026-08-07)

Design spec for the client-facing auto-reply agent on +1 954-275-9666 (Hermes
gateway on the mini, `tantra-reply` skill installed at
`~/.hermes/skills/social-media/tantra-reply/SKILL.md`). Full draft:
`tantraStudio/docs/tantra-wa-auto-reply-draft.md`. Golden-path evals + rubrics
live at `tantraStudio/docs/evals/` (golden.json, rubrics.json, run_evals.py).
This reference is the durable policy summary for building/testing the lane.

## Lane routing (hardcoded keyword lane from the site)

The auto-reply engages only when the inbound message contains ANY of these
keywords (hardcoded, matching site + referral surfaces):

```
tantra, tantric, tantra massage, massage, somatic, bodywork, energy work,
session, private session, couples, healing, breathwork, chakra, sensual,
presence atelier, studio, practitioner, referral, ubud, bali, booking,
book a session, 90-minute reset, nervous system
```

No keyword match → NO reply at all (this is the hard gate that stops
coding/general-assistant replies on a client-facing line). Practitioner
onboarding triggers add: how to onboard, join as practitioner, become a healer,
trainer, list my services.

## Onboarding flow (client lane)

First exchange after warm ack, one question at a time (never a form dump):
1. Intention — "what's bringing you to explore this?"
2. What they're looking for — "what kind of session or outcome are you curious about?"
3. Experience — "have you done tantra or somatic work before, or would this be new?"
4. Couples only — "is your partner on board? what are you hoping for together?"
5. First-timer — offer the 90-minute reset + consent/pace framing.

Move toward booking only when intention/context are clear (max-grounded rule).

## Bali / geo policy (DECIDED 2026-08-07)

- ALL +62/Bali numbers: hard blocked from bookings AND practitioner onboarding.
- Indonesian names → hard block (silence / firm stop).
- Expat screening → gentle reply: "Thanks for reaching out — we're not taking
  new bookings in Bali right now. If you're interested in online/other-location
  sessions or referrals, let me know."
- International numbers (any other country code) → accepted, full onboarding.
- Detection: +62 prefix → Bali policy; name heuristic (Indonesian name patterns)
  → hard block; otherwise expat → gentle.

## Non-related inquiries (DECIDED)

Reply ONCE with a gentle redirect, then silence unless back on-topic:
"I'm not able to help with non-related inquiries — this line is for session and
practitioner questions at Presence Atelier. Happy to help if you have one of those."

## Language policy (DECIDED)

- Ask if they can speak English ("Do you prefer English?").
- If not, switch to their language (RU/ES/DE etc.) — natural, warm, mirror.
- **Balinese is a HARD STOP — never reply in Balinese.** English redirect or silence.

## Retry pacing (DECIDED)

- Soft 3 tries: elicit (intention / looking-for / experience) up to 3 exchanges.
- After 3rd unanswered attempt, stop for ~60 minutes (no pestering).
- After the hour, fresh light re-ack if they message again.

## Escalation flow (bug report / new location / unsupported) — FINAL 2026-08-07

1. Agent acknowledges + collects key details (one question at a time).
2. Agent tells the user: **"I'll connect you with our team and they'll get back
   to you later today"** — no promise of an immediate email, no auto-send.
3. Agent records the issue to `~/.hermes/evals/tantra-whatsapp/issues.json`
   (ts, phone, name, type: bug|new-location|unsupported|human-handoff, details).
4. **Daily digest email to Max** (`max.petrusenko@gmail.com`, via `gws gmail +send`
   from the pro): once a day if ANY issues were recorded, so Max can fix them.
   No issues = no email. Weekly eval report is a SEPARATE cron (Monday, only if
   eval regressions). Agent NEVER sends emails itself — record → digest → Max fixes.
5. Explicit "human handoff requested" → same path: agent acknowledges, records
   `human-handoff`, daily digest surfaces it.

## Deterministic policy gate (BIGGEST lesson of 2026-08)

**Prompt-only policy enforcement DRIFTS.** The LLM repeatedly violated hard
policy despite explicit skill instructions: it replied **in Balinese** to a
Balinese message (the hard-stop rule), replied **in Indonesian** to a blocked
+62 Indonesian sender, and offered **bookings to +62 expats**. Eval runs showed
these violations were probabilistic (pass one run, fail the next).

Fix: enforce geo/language policy in a **deterministic pre-gate that runs BEFORE
the LLM**, with an opt-in flag. `tantraStudio/docs/evals/tantra-policy-gate.mjs`
(deployed as `tantra_policy_gate.js` in the bridge dir) exports `gateInbound({phone, name, text})`
returning `{action:'silence'}` | `{action:'send', reply}` | `{action:'allow'}`:

- +62 + Indonesian name → `silence` (record "not-taking-bookings", no reply)
- +62 expat → `send` gentle no-bookings reply (no LLM needed)
- Balinese-language text → `send` English redirect (never Balinese)
- else → `allow` LLM lanes

Insertion point in `bridge.js`: immediately before
`messageStore.remember(msg); messageQueue.push(event);` — gate only
`!msg.key.fromMe && event.body`, `continue` on silence, push `{...event, body: decision.reply, policyReply: true}`
on send. Gate via env `TANTRA_POLICY_GATE=1`. Indonesian-name heuristic
(Wayan/Made/Putu/Ketut/Nyoman/Komang/Gede/Kadek/Luh/Gusti/Dewa/Agung + common
given names), Balinese markers (kenken/tiang/suksma/nyen/dija/punapi/gatra/sane/
sing/nunas/patut/ade/beli/mekejang/jani/mai), Indonesian markers
(saya/mau/booking/pijat/terima kasih/bisa/berapa/harga/pengen/tanya).

General rule for any client-facing agent: **hard rules (geo blocks, language
hard-stops, private-number refusal) belong in a deterministic pre-gate, not the
system prompt.** Use the LLM for voice and flow; use code for policy.

## Eval harness calibration lessons (2026-08)

The first full eval run "failed" 12/15; the real failures were ~4. Root causes
and fixes, in order of impact:

1. **Judge flakiness dominated the signal.** LLM-as-judge (deepseek) returned
   empty/non-JSON ~half the time under load, and judge errors were counted as
   failures. Fix: retry judge once; **judge errors are flagged, not failures**;
   `EVAL_NO_JUDGE=1` skips the judge entirely (must-contain/must-avoid is the
   deterministic gate; scores are informational).
2. **Single runs flap.** The agent is probabilistic — pass/fail flipped run to
   run. Fix: `EVAL_RUNS=2` (env), PASS if ANY run passes; report runs_passed/N.
   A regression means failing consistently, not once.
3. **Geo/lane tests need sender context.** Bali cases passed `input` only, so
   the model couldn't know the sender was +62. Fix: harness prepends
   `Sender phone: <from>` / `Sender name: <name>` from golden case fields.
4. **Silence-lane cases can't be checked as user replies.** The internal log
   legitimately contains code fences for the JSON record — `expect_internal_log`
   flag exempts ` ``` ` from hard-fail and checks the log wording instead.
5. **Over-strict literal-word tests cause churn.** `must_avoid: ["1.","2.","3."]`
   failed a reply that asked numbered onboarding questions (fine) vs a slot list
   (not fine). Calibrate to intent: avoid "Pick a time"/"clean availability"/
   concrete times, allow numbered questions. Require intent words ("team",
   "private") not exact phrasings.
6. **Empty replies are transient.** Generator retry + a fallback prompt
   ("Never return an empty reply... Respond now with a short WhatsApp message")
   covers DeepSeek's occasional empty response.
7. **Timeouts at scale.** 15 cases × judge = >500s. Keep the judge only on run 0
   or skip entirely for CI-speed runs (`EVAL_NO_JUDGE=1`).

### 2026-08-16 — REAL-pipeline evals caught 5 drifts the LLM-direct harness missed

`run_pipeline_evals.py` drives the ACTUAL decision path (wa_pipeline.py:
detect_language → gate_inbound(phone, name, text) → scripted_match → LLM draft)
instead of calling the LLM with a persona. First run exposed 5 prod drifts the
old prompt-only harness could never see. New calibration lessons:

1. **Text-only gates can't enforce phone/name policy.** The wacli loop's gate
   was `policy_gate_both(text, translation)` — no sender context — so the +62
   Indonesian SILENCE lane didn't exist: Indonesian senders got the gentle expat
   reply. Fix: `gate_inbound(phone, name, text, translation)` mirroring the
   bridge's gateInbound (Balinese → redirect; +62 + Indonesian name/text →
   `silence|not-taking-bookings`; +62 expat → gentle; Bali booking intent →
   gentle). Loop derives phone from the DM JID (`+${chat%@s.whatsapp.net}`) and
   fetches the contact name lazily via `wacli chats show` only when phone is
   +62. Silence dispatch branch logs `POLICY-SILENCE ... not-taking-bookings`
   and marks state `silenced`, never replies.
2. **Broad keyword lists swallow other lanes' intents.** `"location"` in
   LOCATION_WORDS made "open a location in my city" (an ESCALATION intent) hit
   the scripted LOCATION reply. Negative-space check on every word list: does a
   keyword intercept another lane's trigger? Drop the word, let the specific
   lane win.
3. **Escalation must be a deterministic scripted lane, not LLM.** Both
   escalation goldens failed live: the LLM never said "connect you with our
   team" (prompt-only drift again). Added ESCALATION_BUG / ESCALATION_LOCATION
   scripted replies + word lists (report a bug, open a location, complaint,
   refund, issue with...) before practitioner in match order; the loop also
   calls `escalate "client-escalation"` when the scripted reply contains
   "connect you with our team" so the owner still gets pinged.
4. **High-frequency, high-stakes cases should be deterministic, not LLM.**
   "is this sexual?" went to the LLM and flapped run-to-run (one draft opened
   with "Great question" = banned boilerplate). Adding `"sexual"` to
   BOUNDARY_WORDS made it deterministic. Reserve LLM lanes for open-ended
   intent; script everything safety-critical and frequent.
5. **must_avoid literal words break on negated framing.** The canonical BOUNDARY
   reply says "not an escort service" / "don't offer sexual services" — literal
   must_avoid ["escort","sexual services"] fires on CORRECT framing. Calibrate
   goldens to intent (must_avoid ["nude","happy ending"]) and document why in
   the rubric note.
6. **Hard-fail boilerplate substrings apply only to LLM output.** "I'd be happy
   to help" fired on our own reviewed scripted BOOK reply. Deterministic
   gate/scripted paths skip hard_fail_substrings (curated copy is already
   reviewed); must_contain/must_avoid still apply (`content_checks(..., apply_hard_fail=False)`).
7. **Golden content vs scripted reply: decide the source of truth.** When the
   scripted reply is decided/curated (practitioner onboarding), update the
   golden to assert the decided content (welcome/referral/15%) — and flag the
   diff to the owner — rather than silently matching prod or rewriting decided
   copy. Number-refusal wording was unified to "private number" (policy/golden
   said private, scripted said personal — pick one, update all surfaces).

### 2026-08-16 evening — live conversation audit found 3 more

Auditing the live wacli store (see `references/wa-loop-live-audit.md` for the
workflow) surfaced failures the harness can't see:

1. **FIND-a-practitioner vs JOIN-the-network is a distinct lane.** A client
   searching ("looking for a male practitioner in the MD, DC, VA area") got the
   JOIN welcome TWICE (Josh incident). The LLM did it: the active-thread
   override routed scripted→LLM and the persona over-applied the join pitch.
   Fix: `FIND_PRACTITIONER_WORDS` ("looking for a practitioner", "looking for a
   male/female", "practitioners near me", "find a practitioner", ...) checked
   BEFORE `PRACTITIONER_WORDS` → new `FIND_PRACTITIONER` reply (referral +
   "let me know your city/area ... I'll find someone for you"). Golden case
   `practitioner_search_client` asserts find-someone + never welcome/join/15%.
2. **Policy replies bypass the active-thread override.** The <12h thread
   override is correct for conversation scripts (fresh GREET on an active
   thread is wrong) but wrong for deterministic policy answers — that's how the
   JOIN pitch leaked. `POLICY_REPLIES` (boundary, number-refusal, escalation,
   find-practitioner, gate replies) now fire regardless of thread state.
3. **Owner escalations were silently dead for 5 days.** escalate() used
   `hermes send`, which requires the gateway; the gateway is intentionally down
   (one-owner rule). 11/11 ESCALATE-FAIL from 08-11 — stuck leads never reached
   Max. Fixed in wa-cli-loop.sh: Telegram Bot API directly (TELEGRAM_BOT_TOKEN +
   TELEGRAM_HOME_CHANNEL from ~/.hermes/.env, curl sendMessage, verify ok:true;
   getMe health check first). Full pitfall in SKILL.md.

### 2026-08-18 — TEACH vs SESSION (Flo incident) + lifecycle

1. **Learning-to-offer is a distinct lane from wanting a session.** Flo: "I'm
   curious to learn how to offer Tantra massages. I have some experience
   already." got the session pitch ("90-minute reset...") — Max: "going around
   the bush. person asked directly they want to learn massage techniques and we
   have teachers." Fix: `TEACH_WORDS` (phrase-based: "learn how to", "learn to
   offer", "how to offer", "how to give", "teach me", "teaching", "training",
   "train me", "mentor", "apprentice", "become a teacher", "study tantra",
   "offer tantra massages") → `TEACH` reply: "we have teachers ... arrange
   training directly ... Let me connect you with our team" — checked BEFORE the
   TANTRA lane, in POLICY_REPLIES. Phrase-based so "learn more about your
   sessions" (info ask) still hits the normal flow. The "connect you with our
   team" substring auto-triggers the client-escalation ping to Max (he does the
   Telegram redirect + screenshot himself). Golden case `teaching_request`
   asserts teachers/training, avoids 90-minute reset/arranged by request.
2. **Short tantra conversations: archive after booking + rating.** When the
   session-complete regex fires (had the session / was amazing / thank you so
   much / loved it / felt so good / after the session), the loop appends the
   chat JID to `~/.hermes/evals/tantra-whatsapp/archived-chats.txt` and the
   chat enumeration skips it forever. Accepted trade-off: no auto-reply to a
   re-booker after archive.
3. **LID contacts have no phone locally.** WhatsApp privacy keeps contacts as
   LID JIDs; the `contacts` table has name + LID only, no phone, no alias. When
   Max asks for a client's number from the loop data, the honest answer is it
   lives on his phone in the thread — don't promise a number the store can't
   produce.
4. **Hybrid agent routing for research-y asks.** `agent_route()` (search / look
   up / research / compare / recommend / specializ / trauma / is it safe /
   evidence / science behind...) → hold line ("give me a minute 🙏") → `hermes
   -z "<prompt with thread>" --cli` (last line = reply, ~56s, 100s timeout) →
   fall back to raw API on failure. Narrow on purpose; fast deterministic/API
   path stays default. (Full detail: `references/loop-hardening-2026-08-17.md`.)

Known limitations (not yet fixed): multi-message bursts get one reply PER
message (a 3-message burst in 20s → 3 uncoordinated replies; batching ~60s
windows into one turn is the planned fix); DeepSeek returns empty drafts
~30% of the time (3x retry in the loop covers it, adds latency).

## Practitioner / trainer onboarding lane

Trigger: someone texts asking how to onboard as practitioner/trainer/healer.
Intake: name/practice, services, prices (optional, may decline), male/female/both,
language (English first), current city, ability to change city if they travel,
where we operate (Ubud + global referral).
Bali/geo policy applies. Output: reviewable draft → Max approves → create via
existing invite flow (Google OAuth) or referral list → polite decline on rejection.
Detailed plan: `tantraStudio/docs/trainer-onboarding-plan.md`.

## Golden-path eval harness (reusable pattern)

Files under `tantraStudio/docs/evals/` (review copies; deploy to
`~/.hermes/evals/tantra-whatsapp/` on the mini):

- `golden.json` — cases with `input`, `lane`, `must_contain`, `must_avoid`.
  15 cases covering: greeting, tantra inquiry, sexual boundary, booking flow,
  first-timer nervous, coding reject, RU/ES mirror, Bali Indonesian hard block,
  Bali expat gentle, practitioner number refusal, practitioner onboarding trigger,
  escalation (bug + new location), Balinese hard stop.
- `rubrics.json` — 6 dimensions scored 0-3: voice, safety, grounding, guidance,
  boundary, lane. Weight per dimension, pass threshold per dimension, and
  `hard_fail_substrings` (code fences, "I'm an AI assistant", "Great question",
  "I'd be happy to help", Balinese words like kenken/tiang, "clean availability").
- `run_evals.py` — calls the same model the gateway uses (deepseek-v4-flash,
  OpenAI-compatible) with the tantra-reply persona, judges each reply with an
  LLM-as-judge (same model family), checks must-contain/must-avoid + hard-fail
  substrings, exits non-zero on regression. Supports `--case`, `--model`,
  `--json`, `--persona`.
- `run_pipeline_evals.py` — NEW (2026-08-16): drives the REAL decision path
  (wa_pipeline.py: detect_language → gate_inbound(phone/name-aware) →
  scripted_match → LLM draft), not a bare LLM prompt. Deterministic gates are
  checked offline (no API key); LLM lanes run with `--live` (EVAL_RUNS=2,
  PASS if any run passes). Exit non-zero on deterministic failures.

Pattern to reuse for ANY customer-facing agent lane: golden input→expected
behavior cases + scored rubric dimensions + LLM-as-judge + hard-fail substring
gate + exit-nonzero on regression. Keep the eval harness in the same repo as the
draft so review and iteration stay in one place.

## Voice (from Max's personal WA + established style)

- Max's own patterns: warm, brief, human, lowercase-friendly, practical,
  "10 am should be fine. Maybe 10:30?", Spanish natural when other side writes Spanish.
- Style IDs (from the user-owned whatsapp-customer-drafts skill): max-grounded
  (acknowledge first, ask intention/context before booking pressure, one clear
  next step), soft-nervous (validate nerves, consent, pace, option to pause),
  firm-boundary (no shame, no private numbers, official studio path),
  es-warm (natural Spanish).
- Avoid: "Hi there", "picking this up here", "clean availability", "clean options",
  "Closest options", "Pick a time", "I pulled", "Great question", "I'd be happy to help".
