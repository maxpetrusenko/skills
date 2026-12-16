# wa-cli-loop hardening batch (2026-08-17/18) — single-agent router era

Lessons from the post-v3-router batch: escalation transport, truncated replies,
policy-reply exemption, FIND/TEACH lanes, archive lifecycle, agent routing.
Applies to `wa-cli-loop.sh` + `wa_pipeline.py` on the mini (954 number).

## 1. Escalation transport: `hermes send` silently fails when the gateway is down

The loop's `escalate()` originally used `/usr/local/bin/hermes send --to telegram:...`.
When the Hermes gateway is intentionally NOT running (single-agent router era —
starting it would re-own the WhatsApp number and fight the wacli loop), `hermes
send` has no transport and fails. Observed: **11/11 escalations failed silently
for 5 days** (08-11 → 08-16) — stuck leads (draft-failed, no-intent,
practitioner-intake) never reached Max. The `ESCALATED` dedup file still got the
row, so retries never fired either.

Fix (deployed): `escalate()` now calls the Telegram Bot API directly:

```bash
TKEY=$(python3 -c "..." )   # TELEGRAM_BOT_TOKEN from ~/.hermes/.env
TCHAT=$(python3 -c "...")   # TELEGRAM_HOME_CHANNEL from ~/.hermes/.env; fallback ESCALATE_TO#telegram:
curl -s -m 15 -X POST "https://api.telegram.org/bot${TKEY}/sendMessage" \
  --data-urlencode "chat_id=${TCHAT}" --data-urlencode "text=${body}"
# ok:true in response → ESCALATED; else ESCALATE-FAIL with response tail
```

Verification pattern: `getMe` (no side effects) then one labeled `sendMessage` —
check `"ok":true` + message_id. The bot token/chat live in `~/.hermes/.env`
(`TELEGRAM_BOT_TOKEN`, `TELEGRAM_HOME_CHANNEL`) even though the gateway is down.
Rule: **any alert path that depends on the gateway transport is dead when the
gateway is dead — use a gateway-free transport (Bot API / matrix) for
escalations.**

## 2. Truncated LLM replies: "Great, you're in U" (2026-08-17)

DeepSeek returned an 18-char reply cut mid-word ("Great, you're in U") and the
old `>=15 chars` guard let it through to a client. Fixes (all deployed):

- **finish_reason check**: capture the raw response, parse `finish_reason`;
  `"length"` = the model hit the token cap mid-reply → force retry regardless
  of length/punctuation. Empty on parse error (transport cut) → retry too.
- **Punctuation guard**: accept only `>=40 chars` OR short-but-complete (ends
  with `[.!?…]`). Catches mid-word stops where finish_reason still says "stop".
- **max_tokens removed** for the tantra lane (conversations are short; no cap =
  no token-cap truncation). Keep the `GOOD` flag consistent across retries:
  the post-retry check must use the same guard, or a short truncated reply
  still slips out after retries exhaust (then: polite ACK, never the cut text).

## 3. Policy replies must bypass the active-thread override

The loop routes scripted replies → LLM in active threads (agent replied within
12h) so canned answers don't break conversation memory. But the LLM DRIFTS on
hard/deterministic answers. Observed twice (Josh, 2026-08-16): "looking for a
male practitioner in MD/DC/VA" got the JOIN-network welcome pitch twice.

Fix: `wa_pipeline.POLICY_REPLIES` = frozenset of deterministic answer strings
(BOUNDARY, NUMBER_REFUSAL, ESCALATION_BUG/LOCATION, FIND_PRACTITIONER, TEACH,
EXPAT, BALI_REDIRECT). The loop's thread-override checks the reply against the
set first; policy replies fire even in active threads. Any new deterministic
lane MUST be added to POLICY_REPLIES or it silently reverts to LLM drift.

## 4. Intent disambiguation that mattered (both live incidents)

- **FIND vs JOIN**: "looking for a practitioner / find a practitioner / near me"
  = client SEARCHING (referral find-someone reply). "join as / become /
  how do I onboard" = practitioner JOIN (welcome + 15%/10% terms). A bare
  `practitioner` substring matched BOTH — order FIND before JOIN.
- **TEACH vs SESSION** (Flo, 2026-08-18): "I'd love to learn how to offer tantra
  massages" got the session pitch ("90-minute reset...") — roundabout. New TEACH
  lane (phrase-based: "learn how to", "how to offer", "teach me", "training",
  "mentor", "apprentice"...) replies direct: we have teachers + connect with
  team. Phrase-based so "learn more about your sessions" (an info ask) still
  hits the normal flow. TEACH sits BEFORE the TANTRA lane in the matcher.

## 5. Chat archiving after booking + rating

Tantra conversations are short. When the session-complete regex fires (had the
session / was amazing / thank you so much / loved it / felt so good...), the
loop appends the chat JID to `~/.hermes/evals/tantra-whatsapp/archived-chats.txt`
and the chat enumeration skips archived JIDs forever. Trade-off: a client who
writes again after archiving gets no auto-reply — that is the intended
lifecycle (Max's spec).

## 6. Context window (LLM draft)

History passed to the model: last 20 messages (was 8), each up to 600 chars
(was 200), fetched with a 30-message window, sorted OLDEST→newest (wacli
returns newest-first; unsorted `[-8:]` showed the wrong thread order — the
original "agent has no memory" bug). Audio notes still appear as "[Audio]"
until the audio lane stores transcripts.

## 7. Hybrid agent routing (research-y asks)

`wa_pipeline.agent_route(text)` — narrow regex (search|look up|research|
compare|recommend|specializ|trauma|is it safe|evidence|science behind...).
When it fires, the loop: sends a hold line ("give me a minute 🙏"), runs
`/opt/homebrew/bin/timeout 100 /usr/local/bin/hermes -z "<prompt with thread>" --cli`,
takes the LAST line as the reply (min-length guarded), falls back to the raw
API on any failure. Measured ~56s wall for a trivial prompt on the mini — the
hold line is essential. Agent has full tools on the mini; prompt pins it to
"reply only, never invent practitioners" (safe-mode not enabled).

## 8. LID contacts have no phone locally

WhatsApp privacy: contacts arrive as LID JIDs; the `contacts` table stores only
the LID + name (e.g. `207953776918640@lid | Flo`), no phone, no alias mapping.
When Max asks for a client's phone number from the loop data, the honest answer
is: not in the store — it lives on Max's phone in the thread. Don't promise a
number you can't extract.

## 9. Timestamp timezone trap when debugging the loop

wacli DB timestamps are UTC; `wa-cli-loop.log` lines use local time (EDT).
Grepping the log for "12:53" when the DB said 12:53 found nothing → looked like
a ghost transport was sending. It was the same event 4h apart. Always convert:
12:53 UTC = 08:53 EDT. Check `date` on the mini before correlating log lines
with DB rows.
