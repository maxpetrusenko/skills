# Private-channel sourcing, the Tantra Jams surface, and generated-chrome ownership

Read when touching `/jams`, `/calendar`, anything sourced from Max's chats, or any
sitewide nav/footer edit. For the THIRD event surface — organiser-submitted listings at
`/events` + `/list-your-event` — see `event-submissions-lane.md` in this folder. (SKILL.md is at its 100k limit, so this knowledge lives here.)

## 1. PRIVATE-CHANNEL SOURCING RULE (Max, 2026-09-14)

The studio's jams, and most of the surrounding scene, are announced ONLY in Max's
WhatsApp tantra groups, Telegram groups and Instagram. Those details are never
public. Max's words: *"only name names if this is public information"*, *"dont post
anything from private groups"*.

Rule: publish an organiser, person, date or venue only when a public source exists,
was actually FETCHED, and supports the printed facts. Never feed private-group detail
to a public surface, including the site-side concierge.

Measured consequence: the `/calendar` dataset was **17 of 19 published entries
PRIVATE-ONLY** (the page's own prose admitted entries came from "a Telegram group or
a WhatsApp group"), and four private individuals were named, one with a medical
credential. Fix pattern: `publish: false` + `exclusionReason` per entry, reword the
JSON-LD **and** the visible prose, re-capture the structured-data baseline, and keep
`gen-calendar.py` non-empty (it exits 2 rather than rendering zero events). Audit:
`docs/calendar-private-source-audit.md`.

Distinguish three classes when auditing a harvested dataset: PUBLIC-SOURCED (a
reachable public page corroborates the printed facts), PRIVATE-ONLY (origin is a
private group or a non-public channel — unpublish), UNKNOWN (citation unclear). A
public page proving an organiser exists does NOT source a printed date or venue.

## 2. TANTRA JAMS surface (built 2026-09-14)

`site/data/jams.json` → `site-tools/gen-jams.py` → `/jams` + four city pages
(`jams/ubud`, `goa`, `koh-phangan`, `miami`), rendered into `GEN:JAMS-*` marker
regions. `--check` runs in `publish-site.yml`.

Published facts, enquiry-only (no dates, venues, prices or facilitators):

- every jam is different — never claim one shared format or running order;
- anyone can join and no experience is needed, because a jam is guided;
- a jam may be **free, by donation, or paid** (no figure ever published);
- **levels 1-5**; the level of a given jam is confirmed in the conversation. The ladder
  itself IS published since 2026-09-14, as the studio's own framework, each rung stated
  with its boundary — `/blog/tantra-jam-levels`, see §4;
- cuddle jams, tagged `cuddle-jam-<city>`: guided, consent-led, fully clothed,
  non-sexual group cuddle practice;
- details live in the private channels and the studio's agent answers in the
  conversation, for people who booked.

The generator hard-aborts on a price-shaped token (`$`, `€`, `£`, `N USD`,
`per session`) and on the removed false claims ("four cities, one format", "the shape
is the same in every city"). Interest is recorded per city: the site CTA click posts
`POST /api/public/jam-interest`, inbound WhatsApp jam messages write the same array,
both into `store.data.jamInterests[]` (read: `scripts/jam-interest-report.sh`).

## 3. GENERATED-CHROME OWNERSHIP (two blocked CI deploys, 2026-09-14)

A sitewide nav/footer edit is not finished until the generators that OWN those blocks
are updated. `gen-courses.py` re-renders the Practice dropdown and the footer Practice
column of `site/courses.html`, `site/sessions/tantra-guide.html` and
`site/sessions/shibari-guide.html` from `site-tools/courses-templates/*.tmpl`:
hand-edit those three and `test-courses-generator.py` reports drift and fails the
deploy. Put the change in the templates, regenerate, then `gen-courses.py --check`.

Second trap: the structured-data gate runs ENFORCING with `site/sitemap.xml` as its
coverage manifest, so every new route needs a baseline entry —
`python3 .github/scripts/sd-check.py --config .github/scripts/sd-gate.toml --update-baseline`
rewrites the per-route baseline JSON **and** `_index.json`; both halves are required
and either one missing re-raises the `coverage` errors. This is step 18 of the publish
job, so it blocks the deploy even when every earlier gate is green. **After a rebase onto
a moving main the entries your commit added can be silently dropped** (a sibling lane
rewrites the same `_index.json`), so re-capture ONLY your route with
`--update-baseline --route /your/route` — it carries every other route's entry through
unchanged and adds single-digit findings instead of rewriting 1,400. Confirm with a bare
`--check` afterwards: error=0.

Also: `check-analytics-wiring.py` fails any page that loads `chat.js` without
`analytics.js` declared BEFORE it (both `defer`), and any page carrying the
placeholder Cloudflare beacon token.

## 4. THE 1-5 LADDER IS THE STUDIO'S OWN CONSTRUCTION (Max, 2026-09-14)

Max supplied the five rungs himself — presence (no touch) / non-intimate touch over
clothes, neutral areas / clothed sensual touch / nude skin-to-skin without penetration /
penetrative contact within agreed boundaries — and said the studio does NOT run the top
of the ladder: the page describes a framework, it is not an offer. Live at
`/blog/tantra-jam-levels` (blog card, `llms.txt`, `images.json`, `sitemap-images.xml`,
`sitemap.xml`, sd baseline all wired, `Learn · New to tantra` group, tag `Novice`).
Rung wording is Max's, clinical register, with the consent mechanics carrying the piece
(agreement before contact, per-person and per-moment consent, stepping down, level 3 as
a legitimate place to live) and an explicit line that the studio runs none of the top.

PROVENANCE — two verification passes, docs in
`manager/brain/max-private/tantra/tantra-*-2026-09-14.md`:

- **No published source reproduces this ladder.** Zero exact matches across consent
  education, cuddle-party rulebooks, contact improv, theatrical intimacy, BDSM
  negotiation, clinical sex therapy and tantra space-holding. Publishable as the
  studio's own; nothing to misattribute. Every component has precedent — Presence as
  rung 1 from the pleasure-ladder literature, staged touch with penetration withheld
  from Sensate Focus, revocable per-act consent from the Wheel of Consent, per-rung
  consent inside a group container from theatre intimacy policy. Cite those. Never cite
  the nearest lookalike (an AI content farm) and never adult-service SEO pages: they are
  the only pages anywhere that pair "level 5" with penetration.
- **The Level 4/5 text Max first pasted is a lift from AAdi Tantra Studio (Mumbai)**,
  which publishes SEVEN rungs — "Contingent Tantra" is their Level 4, and the
  Lingam/Nitambam/carrier-oil wording traces to that page — and their Level 5 is Nuru,
  described by them as non-penetrative. The word "penetrative" is an unsourced
  editorial insertion: never attribute it.
- **Never publish in service copy:** penetration/intercourse framing on a session or jam
  page, Lingam/Yoni/Nitambam/Nuru/gel vocabulary, minute-level session breakdowns. Risk
  chain (Indonesia UU 44/2008 + KUHP 411-412; Florida FS 796.07 solicitation, ch. 480
  licensing) and the full must-stay-internal list are in the private brain doc. Open gap:
  the Fort Lauderdale / Miami-Dade massage-advertising ordinance text is unverified.

CITATION HYGIENE: a research doc's "citable" list is not a verified list — curl EVERY
external link before shipping. Three of eight were dead for a reader (one
Cloudflare-walled even in a real Chrome, one HTTP 500, one 403); all eight on the page
now return 200. Also fix the read-time claim when you change the body (12 min claimed
for 1,674 words, sibling pages run ~200-270 wpm).

SURFACE INCONSISTENCY TO WATCH: `/jams` says the studio's jams run at "levels 1 to 5"
while the article says the studio does not run the top of the ladder. Max has not
settled which is true; do not resolve it by guessing — ask, then align `/jams`, the
article and the agent prompt in one pass.

## 5. THE CONCIERGE IS THE ANSWERING SURFACE — TWO FILES, ONE DRIFT TEST

- The knowledge lives SERVER-SIDE in `src/concierge.js` `buildInstructions()`. There is no
  KB array in `site/assets/chat.js` (removed 2026-09-03; re-adding one is dead code).
  Three jam blocks: public-safe facts, JAM DETAILS ARE NEVER PUBLISHED (hard limit), JAM
  COPY IS NEVER SEXUAL (hard limit). Verify what the model actually receives by stubbing
  the provider and reading the system message through `websiteChatReply` — the function
  itself is not exported (~9.7k chars with the blocks present).
- `scripts/hermes-reply-agent/agent.py` mirrors the same blocks for the WhatsApp agent.
  They HAD drifted (Python kept "no genital touch" after the JS moved to "no
  intimate-area touch", and carried no jam guidance, so the two channels told clients
  different things). `tests/concierge-mirror-parity.test.mjs` now pins the three blocks
  verbatim, the boundaries line, and a sexual-vocabulary ban scoped to the jam region —
  edit both files or the suite fails.
- WHICH QUESTIONS REACH THE LLM is gated by `PROVIDER_TOPIC_PATTERN` in
  `src/public-chat-handler.js`: a topic with no token there gets a canned boundary reply
  no matter what the prompt says. Jam/cuddle/level questions were dead until the tokens
  went in, and booking DECLARATIONS that name a jam need the separate
  `JAM_BOOKING_TOPIC_PATTERN` carve-out or the session-intake short-circuit swallows
  them. `levels?` and bare `cuddle` are deliberately NOT routed — they would flip
  session cases like "book me in, I am a beginner level" out of the intake.


<!-- Preserved during the 2026-09-14 skill split: verbatim lines from the pre-split copy of this file that the current revision does not carry. Nothing was dropped. -->
- **levels 1-5**; the level of a given jam is confirmed in the conversation, and no
  syllabus is published. The only 1-5 ladder found in the scene groups belongs to a
  DIFFERENT Ubud collective and is inferred from their calendar — never publish it as
  the studio's system or as scene-universal;
