# WA lane hardening batch (2026-08-17/18) — full messages, escalation transport, intent lanes, archive, agent route

Session detail behind the 2026-08-17/18 tantra WA lane changes. Read before
touching `wa-cli-loop.sh` / `wa_pipeline.py` / the marketing site JSON-LD.

## Full-message guarantees (Max: "make sure we get the full message every time when interacting with models")

DeepSeek returned EMPTY drafts (len=0, 3x in a row at 23:50) and TRUNCATED
replies ("Great, you're in U" — 18 chars, cut mid-word, sent to a client).
Three-layer fix, all in `wa-cli-loop.sh` draft step:

1. `finish_reason` parse: capture the raw response once into `DRAFT`, parse
   `choices[0].finish_reason`; `length` = token cap hit mid-sentence →
   force `GOOD=0` (retry) regardless of length/punctuation.
2. NO `max_tokens` in the payload (Max directive 2026-08-17: "remove token
   budget on this. our conversations are very short for tantra"). Omit the
   field entirely; DeepSeek defaults to the model max.
3. Reply guard: accept only `len>=15 AND (len>=40 OR ends with [.!?…])` plus
   the forbidden-substring checks. Catches mid-word stops where
   finish_reason="stop" but output is garbage. Post-retry check uses the same
   `GOOD` flag (was `len<15` — could still send an 18-char truncated reply).

PITFALL (bit us, cost a deploy): patch-tool fuzzy matching + display
redaction. `read_file`/terminal output masks `Bearer $key` as `Bearer ***`,
but the FILE has `$key`. Copying the redacted line into patch old/new strings
wrote literal `Bearer ***` into the DeepSeek curl. Verify after ANY edit near
a secret line by count: `grep -c '\*\*\*' file` = 0 and `grep -c '\$key'`
≥ 1; include surrounding non-secret lines in old_string. (Also in
secret-handling-in-terminal-pipelines.)

## Escalation transport: Telegram Bot API, NO gateway (11/11 ESCALATE-FAIL)

`escalate()` in wa-cli-loop.sh used `/usr/local/bin/hermes send` — which
requires the Hermes gateway. The gateway is INTENTIONALLY down on the mini
(starting it re-owns WhatsApp and fights the wacli loop), so every stuck-lead
notification failed since 08-11 (11/11, silent — only in the log). Fix:
escalate via Telegram Bot API directly (`curl -X POST
https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage` with
`chat_id` from `TELEGRAM_HOME_CHANNEL` in `~/.hermes/.env`, fallback
`${ESCALATE_TO#telegram:}`). Verified with getMe (health) + a labeled test
send (ok:true). When the gateway is down, `hermes send` is a dead path —
use the Bot API for any fleet host with TELEGRAM_BOT_TOKEN configured.

## Intent lanes added (wa_pipeline.py — all in POLICY_REPLIES so they fire even in active threads)

- `gate_inbound(phone, name, text, translation)` — phone/name-aware policy
  gate (supersedes text-only `policy_gate_both` in the loop): +62 +
  Indonesian name/text → `silence|not-taking-bookings` (no reply, logged);
  +62 expat → gentle no-bookings; Balinese markers → English redirect. Loop
  derives phone from the DM JID (`+${chat%@s.whatsapp.net}`), fetches name
  lazily via `wacli chats show` only for +62.
- FIND vs JOIN (Josh incident): "looking for a male practitioner in
  MD/DC/VA" got the JOIN-network welcome TWICE — the LLM drafted it because
  the active-thread override routed scripted→LLM. Fix: `FIND_PRACTITIONER`
  lane (looking-for/find/near-me → referral + "I'll find someone") placed
  BEFORE practitioner-join words, plus POLICY_REPLIES exempts deterministic
  policy answers from the active-thread override.
- TEACH lane (Flo incident): "I'd love to learn how to offer Tantra
  massages" got the session pitch ("going around the bush"). Phrase-based
  TEACH_WORDS ("learn how to", "how to offer", "teach me", "training",
  "mentor", ...) → direct "we have teachers... connect you with our team"
  reply; the reply contains "connect you with our team" so the existing
  client-escalation hook auto-pings Max on Telegram for the manual redirect.
  "learn more about" (info ask) does NOT hit the lane.
- LOCATION_WORDS dropped bare "location" — "open a location in my city" is
  an escalation intent, not a location inquiry (routes to ESCALATION lane).
- Escalation replies (`ESCALATION_BUG`/`ESCALATION_LOCATION`) are
  deterministic now — the LLM never reliably said "connect you with our
  team" (prompt-only drift, the 2026-08 lesson).

## Archive after booking + rating (Max directive 2026-08-17)

Conversations are short; once a client reports session-complete + thanks
(the `flag_session_complete` regex), write the chat JID to
`~/.hermes/evals/tantra-whatsapp/archived-chats.txt`; the chat-enumeration
step skips archived JIDs forever. Trade-off accepted by Max: post-archive
follow-ups ("book another") are not auto-answered.

## Hybrid agent route (Max: "why api call instead of agent?")

Raw API stays the default (fast, deterministic, policy-locked — the agent
mode was tried and lost: gateway crashes, ghost sessions, duplicate replies,
policy drift). NEW: `agent_route()` in wa_pipeline — narrow research-y
triggers (search/look up/research/compare/recommend/specializ/trauma/safety/
evidence/science behind) route to a one-shot Hermes agent on the mini:
send hold line ("give me a minute 🙏") → build prompt with 20-msg thread →
`/opt/homebrew/bin/timeout 100 /usr/local/bin/hermes -z "$PROMPT" --cli |
tail -1` (~56s wall for trivial reply) → min-length guard → fallback to raw
API on any failure/timeout. Agent prompt: "Produce ONLY the WhatsApp reply
text... NEVER invent practitioner names/prices/availability."

## Timezone correlation (cost 15 min)

wacli store `ts` is UTC; the loop log timestamps are local (mini EDT).
Correlating "did the loop process chat X at 12:53?" → grep the log at
08:53 (UTC-4). Always convert before concluding a message was sent by a
ghost transport.

## LID-only contacts (Flo)

WhatsApp privacy: contacts can exist ONLY as LID JIDs locally — the
`contacts` table (jid/phone/push_name/full_name/first_name/business_name/
updated_at/system_name) may have `phone` empty and `contact_aliases`
(jid/alias/notes/updated_at) empty. A client's real phone number is then
NOT resolvable from the mini store — it lives only on Max's phone in the
thread. Don't burn cycles hunting; say so and hand the summary.

## GSC "Unparsable structured data" fix (2026-08-18)

Search Console email: 1 unparsable structured data issue on tantrastudio.app
("Parsing error: Missing '}' or object member name"). Root cause: trailing
comma after the last property in the WebSite JSON-LD block
(`"url": "https://tantrastudio.app/",`) on 5 pages (approach, inquiry,
modalities, research, trust). Technique: scan ALL site HTML for
`<script type="application/ld+json">` blocks and `json.loads` each
(homepage looked clean; the error was page 5). Fix = drop the comma, re-run
scan (0 invalid), `python3 site-tools/validate-site.py` (VALIDATE OK), commit
only the 5 files, push → CI publish-site.yml (success, ~33s) → verify LIVE
per-page block counts. Then Max clicks "Validate fix" in GSC (his login).

## Test counts (keep current)

`tests/test_wa_pipeline.py` is at 76 checks (was 43). `docs/evals/run_pipeline_evals.py`
drives the REAL pipeline (deterministic gates offline, LLM lanes `--live`,
EVAL_RUNS=2 pass-if-any) — 15/15 deterministic goldens.
