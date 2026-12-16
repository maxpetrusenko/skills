# Group offerings, new offering surfaces, and interest capture (TantraStudio)

Read when: Max asks to add an offering to the site (group jam, retreat, workshop, a new city or
format) or to "record the interest" in something that has no booking flow behind it yet.

## 1. The studio's own offering is a DIFFERENT surface from other organisers' listings

- `/calendar` + `site/data/area-events.json` list other people's events, and the page says so
  ("Tantra Studio runs none of them", does not book or take payment for them). A studio-run format
  gets its OWN route — e.g. a hub plus one page per city (`/jams`, `/jams/<city>`) — and NEVER an
  entry in `area-events.json`.
- The calendar keeps its disclaimer and gains at most a pointer line to the studio surface.
- Never re-attribute, borrow or paraphrase a third-party listing when describing the studio's
  offering. The Bali calendar already carries a third-party **Tantra Jam** in Ubud, so a grep for
  the word returns the wrong record — read the organiser field before reusing any line of it.
- "Jam" as a format means an open, co-created group practice session (short opening or attunement →
  free-form practice space → closing), distinct from a workshop, a retreat, a training and a private
  session. Ground that description in public sources only — never in Max's private chats or the
  private brain pages.

## 2. An offering greenlit without dates, venues or prices ships INFO-ONLY

- Model the gap in the data file — an `enquiry` state beside a `dated` one — so real details drop in
  later without rewriting the page.
- The page states that date, venue, contribution and facilitation are confirmed in the conversation.
  No invented date, venue, price, facilitator name or attendance figure to fill the layout: an
  invented `Event` is the same defect class as the fabricated `Review`/`aggregateRating` markup that
  was a production incident on this repo.
- CTA = the studio's WhatsApp agent, prefilled with offering + city (`Tantra Jam - Ubud`) so the
  inbound thread self-identifies, plus `data-track` attributes so the click is captured even when
  the visitor never sends.
- Structured data: hub = `CollectionPage` + `ItemList`; city page = `WebPage` (+ `FAQPage` where the
  Q&A is honest). Add `Event` only when a real `startDate` and `location` exist.

## 3. Render it, do not hand-type it

- `site/data/<thing>.json` + `site-tools/gen-<thing>.py` + explicit `<!-- GEN:<THING>-*:START/END -->`
  regions, `--check` wired into `publish-site.yml`, and the generator scanning its own output for a
  price-shaped token before writing (the guard `gen-calendar.py`/`gen-pricing.py` carry).
- Add the route to `gen-sitemap.py`'s `CORE` tuple and regenerate in the SAME commit — an unlisted
  route is silently deleted by the next `--write`, and `gen-sitemap.py --check` red-lights the push.
- `validate-site.py` cross-checks sitemap → file in ONE direction, so a page that is in no sitemap
  and no nav passes every gate and stays invisible. Discoverability is the author's job.

## 4. Capture the interest — two writes, one record shape

- **Site side:** `POST /api/public/<offering>-interest` with `{visitorId, offeringId, city}`, written
  in `server.js` AND mirrored under `app/api/public/**` (a lane that adds only the mirror ships
  nothing — main's `server.js` answers every `/api/*`). Key it on `visitorId + offeringId` so a
  replay is idempotent (`{ok:true, alreadyRecorded:true}`), and store into a dedicated
  `store.data.<offering>Interests[]` array added to EVERY array-init / state-import / state-export
  path in `src/store.js`; prove the save+load round-trip in a test (production's authoritative
  snapshot is the Supabase `tantra_state` row, not the container's JSON file).
- Record it on the CTA **click**, not only in the conversation: a visitor who never presses send is
  still demand, and the consent basis is the one `recordWebsiteHandoffConsent()` already uses
  (`website_whatsapp_click`).
- **Agent side:** the inbound WhatsApp path writes the same record with `phone`/`threadId`, tags the
  thread, and the offering keyword goes into `DEFAULT_INTENT_KEYWORDS` so a one-word "jam?" is not
  gated as no-intent. Additive only — it must not change draft, auto-reply, rate-limit or spam
  behaviour, and it must swallow its own errors rather than block a real client.
- **Do NOT repoint the CTA at `POST /api/public/waitlist`.** It requires an email + city and sends
  nothing, so it turns a working "text us for details" handoff into a dead form.
- A click is interest, not consent to be marketed to, and not a booking. Never let an interest
  record migrate into the email list, and never report "there is demand" from click counts alone —
  read the conversation records beside them. A dashboard for the interests is a separate card; do
  not grow the capture lane into UI.

## 5. The lane split that survives this shared tree

- `site/**` has no nav include: ~130 pages, ~90 sharing one canonical `<header>` and the rest drifted
  variants, 118 carrying the "Area calendar" footer link. Content lanes own **NEW FILES ONLY** and
  hand back wiring notes; ONE wiring owner applies nav + footer + `sitemap.xml`/`CORE` + `llms.txt`
  + blog index/`images.json` in a wave AFTER the content files exist, in the same commit —
  `check-links.py` fails the deploy when nav points at a file that is not on disk yet.
- Before any nav edit, hash the `<header>` block across `site/**/*.html` and check how many distinct
  variants exist; a naive replace either misses the drifted pages or clobbers another lane's edit.
- Orchestration shape that works here: a Phase 0 doc holding the binding decisions (routes, data
  file, markup policy, capture model) → parallel lanes on explicit disjoint file lists, told not to
  commit → one wiring lane → one read-only QA lane that re-runs every gate and measures the 390px
  viewport. The orchestrator stages only the listed files.
- Give each parallel lane its OWN git worktree, cut from `origin/main`, with an explicit disjoint
  file list: two lanes in one worktree collide on the shared index, and a lane that owns only one
  side of the static/app boundary (e.g. `site/**` vs `src/**` + `server.js`) can be run and verified
  without waiting on the other. Cut the worktree from the remote ref, never from the shared tree —
  that tree can sit far behind `origin/main` while its files still look current.

## 6. Organiser-submitted listings are a THIRD surface — never merge the files

Read when: building a directory that accepts submissions from the public (events, jams, workshops),
not when adding the studio's own offering.

- Three data files, three owners, and a listing never moves between them: `site/data/jams.json` =
  the studio's OWN offerings; `site/data/area-events.json` = Bali-area events the studio HARVESTS;
  a public submission directory gets its own file, its own generator and its own route family.
- Harvesting does not scale past one area, and every harvested entry carries a citation debt.
  Organiser submission inverts it: the submitter supplies the public URL that proves their own
  event, and a submission is not a source until the REVIEWER has actually fetched that URL. Keep
  the two sourcing models physically separate so a harvested entry can never inherit the
  credibility of a reviewed one.
- What a public submission endpoint adds on top of the interest-capture shape in §4: a honeypot
  field plus a minimum elapsed-time check, a per-IP rate limit, dedupe on organiser + title + start
  date so a replay is not a second queue item, strict field whitelists with max lengths, and the
  submitter's contact email stored ONLY in the store — never in any file under `site/`.
- Review mirrors the existing `/approvals` queue: pending records, the organiser's public URL shown
  as a link the reviewer must open, approve, or deny with a reason recorded on the record.
  **Approving does not publish.** On a static host publishing is data file → generator → commit →
  CI deploy, so an approval that never reaches that path is invisible to the public — say that on
  the review screen instead of implying the listing went live.
- Never seed the public data file with an invented organiser, venue or date to make the layout look
  real: an invented organiser is the same defect class as the fabricated review that was a
  production incident on this repo. Ship an honest empty state.
- Content line for the kink end of the directory (rope/shibari/kink listings): in scope as EVENTS,
  out of scope as services — deny anything selling or implying sexual services, escort or
  "happy ending" framing, explicit imagery, listings whose only contact is a private DM handle, and
  anything without a public page. Rope/kink entries carry a consent-forward line and an 18+ mark,
  and the hub states on-page that the studio runs none of the listings.
