# Content lanes completion + session-completion trigger (2026-08-14)

Session record for the tail of the teacher-onboarding/content expansion work.

## Telegram analysis → 6 articles shipped (commit c7b4a03, live)

From `docs/telegram-yoni-channel-analysis.md` (channel yoni_healing_bali,
tdl id 1831378611 — Russian-language, male practitioner Georgiy, Bali;
sample = last 100 msgs). All 6 recommended articles were built + wired:

| Article | Category | Notes |
|---|---|---|
| /blog/good-girl-syndrome | Somatic | 'Good Girl Syndrome' psychographic — why women arrive disconnected |
| /blog/orgasm-gap | Somatic | Educational, 'commonly cited research ranges' phrasing only |
| /blog/body-holds-trauma | Novice | Psychosomatics + therapy caveat |
| /blog/after-session-integration | Novice | 72h post-session care |
| /blog/couples-massage | Couples | Answers the couples-demand signal |
| /blog/private-vs-group-tantra | Novice | NEVER claim the studio hosts Tantra Jam/Cuddle Cinema (other operators) |

Also: yoni-healing.html gained a 'What happens after a session?' section +
Good Girl Syndrome paragraph (dateModified bumped).

Wiring done for each: sitemap.xml + sitemap-images.xml + blog/images.json +
llms.txt + blog index retag + cross-links + concierge buildInstructions
topic clusters (one compact paragraph per cluster).

## Framing rules that held (verified by grep before push)

- Zero identity leaks (grep -liE 'petrusenko|max petrusenko' → 0).
- Zero fabricated testimonials/stars.
- Zero false event claims (group events framed as other collectives').
- Therapy/medicine caveat on trauma/psychosomatic articles.
- Prices kept off articles (booking CTA only); sessions pages carry
  indicative prices.

## Max directives (2026-08-14)

1. Trustpilot account = LATER. Build the ask flow; account creation is a
   Max action (email verify on business.trustpilot.com).
2. Sadhu nails = **1–2 hour practice with a teacher** (confirmed). Article
   + sessions card reframed from 'specialist lane / not widely available'
   to bookable-with-trained-teacher (commit a75a251).
3. **"Optional things are not optional"** — every lane must be a real
   bookable session. Sound & movement cards (gong/private-movement/shibari/
   sadhu) got a direct wa.me book CTA (prefilled 'Book a sound or movement
   session') below the grid; each card keeps its price row + Details → link.

## Session-completion trigger (wa-cli-loop.sh on mini)

Client post-booking feedback ("i had the session and liked it" / "it
helped me" / "thank you so much" / "session was great" / "felt so good")
now triggers `flag_session_complete()`:

- Detection regex inserted in the candidate loop right after the INBOUND log
  (before the policy gate), so the normal warm LLM reply still sends.
- On match: dedup by chat+mid against
  `~/.hermes/logs/session-complete-reports.txt`, append a line
  (ts \t chat \t mid \t text), and ping Max via the existing hermes send
  path (`hermes send --to telegram:183258200`), DRY_RUN-honoring.
- Purpose: gives Max the signal to mark the booking complete in the CRM —
  the hook that will fire the future Trustpilot review ask.
- Deploy method: scp to /tmp, `cp` backup `.bak2-20260814`, copy into place,
  `bash -n` both ends. Cron-driven → live next tick, no restart.

## Operator gotchas from this batch

- The site CI ('Publish Marketing Site') fails ~12s if ANY sitemap URL has
  no file — stale /sessions/lingam-healing entries (articles live at
  /blog/) blocked a deploy and made new articles 404. Fix: remove stale
  entries, run `python3 site-tools/validate-site.py` locally (expect
  'VALIDATE OK — N blog articles fully wired, M sitemap URLs resolve'),
  push, re-verify 200s.
- A 404 probe of /sadhu-nails vs /blog/sadhu-nails is a URL mistake, not a
  deploy failure — probe with the /blog/ prefix.
- A delegated content worker committed `5147ce4` fixing mirror import paths
  it broke/encountered — always review interleaved commits from other
  agents; verify the build-relevant paths yourself.
