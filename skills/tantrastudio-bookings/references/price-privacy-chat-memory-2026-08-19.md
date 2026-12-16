# Price privacy + chat memory + booking SLA — plan & verified findings (2026-08-19)

Max's directive (2026-08-19): STOP sharing prices on the website AND the WA
chatbot line. Practitioners keep their own prices and share them directly with
the client. Also: fix the WA bot's conversation memory (it re-asks the same
questions), and add a booking SLA rotation. Status: Phase 0 PLAN ONLY (approved,
not built). Plan file in repo: `docs/plans/plan-price-privacy-and-chat-memory.md`.

## Locked decisions (Max, 2026-08-19)

1. No dollar figures on ANY public surface. Site keeps the neutral line:
   "pricing varies by practitioner, confirmed privately."
2. Budget ask DROPPED entirely. Price question → "It depends on the practice —
   I'll connect you with the right practitioner and they'll confirm pricing with
   you directly," then lead to WhatsApp.
3. Booking SLA: after the router sends a lead to a practitioner, the appointment
   must be scheduled within 24h (target 12h). No booking in SLA / practitioner
   backs out / client reports a problem → rotate to next practitioner; exhausted
   rotation → Telegram escalate to Max. Client gets a warm rotation message
   ("let me arrange someone else for you — you'll have a confirmed time
   shortly"), no prices, no budget, no blame.

## Price surfaces found (the full sweep list)

| Surface | Location | What |
|---|---|---|
| WA scripted PRICE reply | mini `wa_pipeline.py` ~line 188 | "$222 for the 90-minute reset, $400 for a longer deep session" — fires on any price word (PRICE_WORDS, ~line 250/286) |
| WA scripted GREET | mini `wa_pipeline.py` ~line 167 | re-introduces Tantra Studio on hi/hello (GREET_RE ~line 257/294) |
| WA LLM path A (hermes -z) | mini `wa-cli-loop.sh` AGENT-ROUTE prompt | "$222 reset / $400 deep session" facts + 15%/10% commission |
| WA LLM path B (DeepSeek fallback) | mini `wa-cli-loop.sh` payload | persona = `~/.hermes/skills/social-media/tantra-reply/SKILL.md` which quotes $222/$400 + practitioner $150–300 |
| Website concierge LLM | `src/concierge.js` buildInstructions line 40 | "from $222 ... Couples from $400, practitioner sessions $150-300" |
| Website handoff example | `src/concierge.js` line 49 | sample includes "budget around $222" |
| Website KB fallback | `site/assets/chat.js` booking block (~line 100) | "Indicative pricing is shown on the sessions pages and varies by practitioner" |
| Sessions page | `site/sessions.html` | 11 `data-ab-price` price rows |
| Session detail pages | `site/sessions/*.html` | `detail-fact price-fact`, `<h2>Price</h2>`, JSON-LD `offers`, meta/og $ mentions |
| A/B test | `site/assets/ab-test.js` + hooks | variant A shows prices, B hides + WhatsApp CTA (now MOOT) |
| LLM index | `site/llms.txt` | summary + 6 session lines "From $222/$400" |
| Store data | `data/tantra-store.json` | real prices (keep as INTERNAL reference only) |

## A/B test "running blind" — the REAL root causes (verified live 2026-08-19)

Two independent wiring bugs, neither deliberate:
1. **Placeholder CF beacon token**: every page's Cloudflare beacon carries
   `ba49437aa7e142328a413b0c8724df88` — publish.sh never swaps in the real site
   token, so the ORIGINAL tracking path (`window.__track` → CF _cf.push) was dead
   from day one. Found 2026-08-14 via
   `curl -s https://tantrastudio.app/ | grep -o 'data-cf-beacon=.[^>]*'`.
2. **Script-order bug (still live after PostHog landed 2026-08-17)**: sessions.html
   loads `<script src="/assets/chat.js" defer>` then `ab-test.js` defer then
   `analytics.js` defer. Defer scripts run in document order, so `ab-test.js`'s
   `init()` fires `track('ab_variant_viewed')` BEFORE `analytics.js` defines
   `window.__track` → the event is silently dropped. CTA clicks (user interaction
   happens after all scripts run) DO reach PostHog.
   Live verification: `browser-use open https://tantrastudio.app/sessions` +
   `browser-use eval` → `posthog.__SV=true`, `captureFn=true`, `trackFn=true`
   AFTER load, variant assigned. General fix pattern for ANY future A/B on this
   site: fire view events on `DOMContentLoaded` (or after analytics boot), never
   at script init; verify with the browser eval above, not endpoint curls.

## WA bot memory — why it "asks the same questions" (root causes, verified from
the 7865436688 thread + mini code)

Thread evidence (17865436688 / LID 122024466882596, Max's own test number):
- 08-16 20:09 client "Hi. Did you listen to audio" (thread had 9 days history) →
  bot re-introduced itself fresh ("Hi! Thanks for reaching out — this is Tantra
  Studio... What brought you to us today?").
- Audio notes got repeated canned ack "Thanks for your message — I'll get back
  to you shortly" (03:59, 04:00, 23:50).
- 23:54 "I'm looking for male for Tantra massage for tomorrow" → bot asked "let
  me know your city/area" (referral canned line) — client replied "I didn't
  understand".

Root causes:
1. **12h active-thread window** (wa-cli-loop.sh): scripted GREET/fresh-intake
   replies are only suppressed if an agent reply happened in the last 12h. A
   client returning next day gets the fresh greeting instead of the LLM path.
   The LLM paths DO pass the last 20 messages (sorted ascending — the 08-16 fix);
   the problem is the DECISION GATES bypass the LLM for old-but-known threads.
2. **Audio notes have no text** in `wacli messages list` output → history block
   shows "[Audio]" gaps. Whisper transcription (classify_audio / RECENT_AUDIO)
   exists but is not appended into the history passed to the LLM.
3. **No "already asked" ledger**: nothing tracks collected facts (city/gender/
   intention), so the bot re-asks freely.
4. **No no-re-intro rule** in any persona prompt.

The flow Max LIKES (target voice — "gentle, caring continuity"):
> "Sorry for the confusion! I meant: great, you're in Ubud. I'll find a male
> practitioner for a tantra massage tomorrow and let you know once I have a
> match. Any preferred time?"
> "Thank you so much for the 9 — and even more for being honest about the
> uncomfortable parts. That kind of honesty is exactly what helps us grow..."
Pattern: apologize + restate what you understood + one clear next step;
acknowledge discomfort honestly; never silently re-ask (if a fact is missing,
say why you're asking).

## Website chat memory (secondary finding)

`POST /api/public/chat` (server.js ~line 894) DOES merge persisted thread history
(`store.getWebsiteChatMessages(visitorId)` + `latest_message`) and caps at 20
messages via `sanitizeChatMessages`. So the website bot has per-browser memory
across refreshes. Gaps to fix: buildInstructions() runs the qualification flow
with no "don't re-ask answered questions" guard; widget re-shows GREETING on
every panel open (DOM not persisted).

## Verification commands used

- Thread inspection (mini): `sqlite3 ~/.wacli/wacli.db "SELECT datetime(ts,'unixepoch','localtime'), from_me, substr(COALESCE(text,''),1,300) FROM messages WHERE chat_jid LIKE '%7865436688%' OR chat_jid LIKE '%122024466882596%' ORDER BY ts DESC LIMIT 40;"`
- Live browser check: `browser-use open https://tantrastudio.app/sessions` then `browser-use eval "(() => {...})()"` reading posthog.__SV / capture / __track / variant.
- LLM prompt history depth: grep `wa-cli-loop.sh` for `history = ""` blocks — both LLM paths sort msgs ascending and take `msgs[-20:]` as "Recent thread:".
