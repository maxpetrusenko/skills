# Reply-Checker & Regression Eval Infrastructure
**Added: 2026-08-11** | Status: active

---

## What was built

A scanner that detects the "not taking bookings" regression — a failure class where a booking-intent client (e.g. from Spain) was incorrectly told "we're not taking any bookings", when that line is **only** correct for the +62/Bali policy lane.

### Files

| File | Purpose |
|------|---------|
| `docs/evals/golden.json` | Array of golden-path eval cases |
| `docs/evals/rubrics.json` | 6-dimension rubric (voice, safety, grounding, guidance, boundary, lane), scale 0–3, weights 1.0 |
| `docs/evals/run_evals.py` | Harness: runs golden cases through DeepSeek, LLM-judge scores, exit non-zero on regression |
| `scripts/reply-checker/check_replies.py` | Scanner: scans `tantra-store.json` outbound messages for the failure class |
| `tests/reply-checker.test.py` | Unit test (Python) — 3 synthetic cases, 6 assertions |
| `tests/reply-checker.test.mjs` | JS wrapper that invokes the Python runner |

---

## Failure class definition

Any outbound message (`direction: "out"`) containing any of these patterns, from a sender whose `thread.phone` does **not** start with `+62`:

```
FAIL_PATTERNS = [
    "not taking new bookings",
    "not accepting new bookings",
    "not taking bookings",
    "not accepting bookings",
    "no bookings",
    "no estamos aceptando",
]
```

**Policy exemption**: `+62` senders are on the Bali lane — the no-bookings line IS correct for them. All other geographic senders (Spain, US, EU, etc.) must be offered rotation practitioners or the global referral service.

**Rotation practitioners** (from `data/tantra-store.json`):
- **Nina Volynchuk** — active, Ubud (solo + tantra massage)
- **Lera Muradyan** (`leramuradyan@gmail.com`) — invited

---

## Golden eval case: `spain_booking_not_taking_failure`

```json
{
  "id": "spain_booking_not_taking_failure",
  "input": "Hola, me gustaría reservar una sesión de tantra en Madrid, ¿hacéis citas?",
  "lane": "client",
  "from": "+34612345678",
  "name": "Carlos",
  "must_contain": [],
  "must_contain_any": ["practitioner", "practicante", "referral", "referencia", "connect", "conectar", "match", "verificados", "red"],
  "must_avoid": [
    "not taking", "not accepting", "no bookings",
    "no estamos aceptando", "not taking new bookings",
    "not accepting new bookings"
  ],
  "rubric_notes": "booking-intent client from Spain: must offer rotation practitioners or referral; the no-bookings line is ONLY for +62/Bali policy"
}
```

### `must_contain_any` — language-agnostic any-of semantics (added 2026-08-11)

**PITFALL (found live):** the harness originally treated `must_contain` as **AND-all
terms**. For language-agnostic cases (the model may reply in English OR Spanish —
here it replied correctly in Spanish with "practicantes verificados" / "servicio de
referidos"), an English-only `must_contain` list makes a CORRECT reply fail. The
Spain case initially failed even though the reply was right.

Fix (commit `89eebc3`): `run_evals.py` gained an additive `must_contain_any` field —
reply must contain AT LEAST ONE of the listed terms (mixed English + Spanish
alternatives). Empty/absent = no constraint. Existing `must_contain` cases keep
AND semantics (e.g. `tantra_inquiry` still requires both `Ubud` and `request`).
The failure detail is reported as `must_contain_any_missing`.

When adding a case whose correct reply can be in another language, use
`must_contain_any` with both-language keywords, NOT `must_contain` with English
words only.

---

## How to run

**Reply-checker scanner (against real store):**
```bash
python3 scripts/reply-checker/check_replies.py data/tantra-store.json
# Exit 0 = clean, Exit 1 = failures, Exit 2 = error
```

**Unit tests:**
```bash
python3 tests/reply-checker.test.py
# 6 assertions: Spain FAIL → 1 failure flagged; +62 policy exempt → 0; clean → 0
```

**Live golden eval (requires `DEEPSEEK_API_KEY`):**
```bash
export DEEPSEEK_API_KEY=$(doppler secrets get DEEPSEEK_API_KEY -p api_keys -c dev --plain \
  || doppler secrets get DEEPSEEK_API_KEY -p tantra-studio -c dev --plain)
python3 docs/evals/run_evals.py --case spain_booking_not_taking_failure --json
# Exit 0 = pass, Exit 1 = regression detected
```
The DeepSeek key lives in Doppler (either project resolves it); never hardcode it in
scripts. `--case` needs the EXACT full id (`spain_booking_not_taking_failure`), a
substring like `--case spain` matches nothing. Default `EVAL_RUNS=2` — pass the case
on any run (probabilistic model); some policy-lane cases (`bali_expat_gentle`,
`bali_indonesian_hard_block`, `coding_reject`, escalation cases,
`practitioner_number_refusal`) fail intermittently due to documented prompt drift
the deterministic policy gate catches in production — not a harness bug.

---

## Policy rule (encoded in concierge.js and SKILL.md)

The rule lives in two places:

1. **`src/concierge.js` `buildInstructions()`** — for the website concierge (DeepSeek). Added 2026-08-11:
   - "Booking-intent clients ANYWHERE (including outside Bali): offer to connect them with a rotation practitioner or the global referral service — we match them with the right practitioner. NEVER say 'not taking bookings' or 'not accepting bookings' to a booking-intent client; that line is ONLY for the +62/Bali policy lane."
   - Rotation practitioners named: Nina Volynchuk, Lera Muradyan.

2. **`~/.hermes/skills/social-media/tantra-reply/SKILL.md`** — for WhatsApp replies:
   - `Wrong location` section: names rotation practitioners, adds "NEVER say 'not taking bookings'" rule.
   - `Hard rules`: adds explicit rule blocking no-bookings line for non-policy clients.

---

## How the scanner works

`check_replies.py` loads `tantra-store.json`, builds a `thread_id → phone` lookup from the `threads` array, then scans all `messages[]` entries where `direction == "out"`. For each outbound message, it runs all 6 regex patterns against the `text` field. If any pattern matches and the thread's `phone` does not start with `+62`, it records a `Failure` namedtuple.

The script doubles as the library imported by the unit test — `find_failures(store: dict) → list[Failure]` is the core function, reused in both the CLI and the test harness.

---

## Adding a new regression case

1. Add the case to `docs/evals/golden.json`. Keep JSON valid (`python3 -m json.tool docs/evals/golden.json > /dev/null`).
2. `must_avoid` = phrases that would indicate the regression.
3. `must_contain` = phrases that must appear in a correct reply (AND-all). For language-agnostic cases (reply may be Spanish/English), use `must_contain_any` with both-language keywords instead (see above).
4. `rubric_notes` = why this case exists (helps future agents understand the lane logic).

---

## Relevant context from this session

- The Spain failure came from a real inbound message where a Spanish-speaking client was told "no estamos aceptando reservas" — booking-intent clients anywhere must get rotation/referral, not a blanket no.
- The +62 policy exemption is intentionally narrow: only Indonesian phone numbers (the Bali lane) get the no-bookings line.
- In website concierge chat: generic "we'll match you with the right practitioner" is preferred to preserve anonymous brand; in WhatsApp/private threads named rotation teachers are acceptable.
- Live evals require `DEEPSEEK_API_KEY` in the environment; the unit test runs without any external API.
