# Content lanes, article framing rules & the session-completion trigger

> Moved verbatim out of SKILL.md in the 2026-09-10 size split (SKILL.md was 109,289 chars). Content is unchanged.

**Content lanes (2026-08-13) — SHIPPED 2026-08-14** (commits `831c2fc`,
`a3355e5`, live): 4 new articles `/blog/shibari`, `/blog/gong`,
`/blog/private-movement-practices`, `/blog/sadhu-nails` + 'Sound & movement'
lane block on sessions.html + 'Safe space & trust' copy on sessions/trust +
concierge buildInstructions safety lane (women, first-time,
trauma-informed, no judgement, consent-led, couples) + SERVICE_KEYWORDS
additions in `src/client-match.js` (shibari, rope, gong, sound bath,
private movement, sadhu). Telegram "Yoni Healing Journey" channel
(yoni_healing_bali, tdl id 1831378611) mapped vs site:
`docs/telegram-yoni-channel-analysis.md` → its top-6 recommended articles
ALL SHIPPED (commit `c7b4a03`, live): `/blog/good-girl-syndrome`,
`/blog/orgasm-gap`, `/blog/body-holds-trauma`, `/blog/after-session-integration`,
`/blog/couples-massage`, `/blog/private-vs-group-tantra` + yoni-healing.html
gained a post-session integration section + Good Girl Syndrome mention.
Framing rules for these: educational/non-explicit, 'no outcome goal',
consent-led, never claim the studio hosts community events (Tantra
Jam/Cuddle Cinema are OTHER operators'), never fabricate testimonials.
Flow diagrams: `docs/plans/diagrams-teacher-onboarding-client.{html,md}`.

**Max directives (2026-08-14) — encode in any content work:**
- **Sadhu nails CONFIRMED**: a 1–2 hour practice with a teacher (not a
  niche disclaimer). Article + sessions card updated (commit `a75a251`).
- **"Optional things are not optional"** — every practice lane is a REAL
  bookable session: each new lane card gets a direct wa.me book CTA
  (prefilled message), never just a 'Details →' article link.
- **Trustpilot = LATER** (Max deferral). The completion trigger below is the
  hook that will fire the review ask once the account exists.

**Session-completion trigger (2026-08-14, wa-cli-loop)**: when a client
texts after a booking saying they had the session and liked it / it helped
(keywords: 'had the session', 'session was great', 'loved it',
'it helped me', 'thank you so much', 'felt so good'...),
`flag_session_complete()` in `~/.hermes/scripts/wa-cli-loop.sh` (mini) sends
the normal warm reply AND pings Max on Telegram + appends chat/mid/text to
`~/.hermes/logs/session-complete-reports.txt` so the booking can be marked
complete in the CRM. Deployed with backup `.bak2-20260814`.
Full session detail: `references/content-lanes-completion-2026-08-14.md`.
