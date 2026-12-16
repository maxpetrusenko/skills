# Organiser-submitted events directory — the third event surface

Read when touching `/events`, `/events/<id>`, `/list-your-event`, `site/data/submitted-events.json`,
`site-tools/gen-events.py`, `scripts/publish-events.py`, `src/event-submissions.js`, or
`app/approvals/events`.

Built 2026-09-14 (lane `feat/event-submissions`). Phase 0 + prior-art brief:
`docs/plans/2026-09-14-event-submissions-phase-0.md` and
`docs/presearch-event-directory-directories.md`. Feature doc: `docs/event-submissions.md`.

## The three event surfaces are separate on purpose — never merge them

| Surface | Data | Owner of the facts |
|---|---|---|
| `/calendar` | `site/data/area-events.json` | harvested Bali-area listings, `publish` + `source` + `checkedOn` per entry |
| `/jams` + `/jams/<city>` | `site/data/jams.json` | the studio's OWN jams, info-only |
| `/events` + `/events/<id>`, `/list-your-event` | `site/data/submitted-events.json` | **the organiser submits; the studio only reviews** |

A listing never moves between the files. The studio's own offering is never a submitted listing,
and a submitted listing never enters the calendar's harvested table.

Why a third surface: harvesting private chats is what produced the private-source incident (17 of
19 calendar entries private-only, four private individuals named, one with a medical credential).
Organiser submission inverts the sourcing — the person who owns the event supplies the public URL
that proves it, and the studio only runs the review gate. That is the CI Global Calendar model
(ciglobalcalendar.net: organisers submit, admins curate) Max pointed at when he asked for this.

## Flow

form on `/list-your-event` → `POST /api/public/event-submission` → `store.data.eventSubmissions[]`
as `pending` + ONE Resend email to the studio → reviewer opens `/approvals/events`, opens the
organiser's own URL, approves or denies with a reason → `python3 scripts/publish-events.py`
exports approved records to `site/data/submitted-events.json` → `gen-events.py --write` +
`gen-sitemap.py --write` → commit → CI deploys.

`scripts/publish-events.py` is the ONLY writer of that data file. It reads
`GET /api/approvals/events?status=approved` with the machine admin token (`TANTRA_ADMIN_TOKEN` /
`ADMIN_TOKEN` / `ADMIN_API_TOKEN`). Approving never publishes: the public site is static, so a
commit is the publish.

## Invariants

- Only `publish: true` / `status: "approved"` entries may exist in the data file; `gen-events.py`
exits 2 on anything else. Pending and denied live in the app store only.
- Never hand-seed the file with an invented organiser, date, venue or review — same defect class
as a fabricated review, and worse because it carries someone else's name. Invented organisers live
ONLY in `tests/fixtures/event-submissions/`, every fixture URL pointing at `example.org`.
- The organiser's contact email never leaves the store: not into the data file, not into a log
line, not into a response (a replay returns only id/status/submittedAt, so a guessable dedupe key
cannot be used to read the stored email back).
- Every published field comes from the organiser's submission or the review record. The only
derived value is `countryCode` (a conservative name→ISO map in the publish script); an unmapped
spelling renders as "Region not stated" rather than a guess.
- `rope` / `shibari` / `kink` submissions are refused without `is18Plus: true` AND a consent note,
and the page carries an 18+ badge. The moderation line denies anything selling or implying sexual
services, explicit imagery, no verifiable public page, or a private-DM-only contact.

## Traps that cost real time here

1. **`--update-baseline` must be SCOPED.** Use sd-check ≥ 1.5.2's
`--update-baseline --route /events --route /list-your-event --route /events/<id>`. An unscoped run
rewrites the whole ledger and blesses every other route's current findings in the same commit —
the first version of this lane did exactly that and had to be redone after main shipped the scoped
flag. Every new route needs its own baseline entry or the ENFORCING `coverage` rule fails the
deploy with `coverage-manifest route has no baseline entry`.
2. **A new route needs its `CORE` tuple in `gen-sitemap.py` or the next `--write` deletes it**,
and a per-listing page needs the `site/events/*.html` scan. Diff the URL set both ways after
regenerating.
3. **`web-seo-check.py` needs `--url`.** Run as `--dir site` alone it reports
`canonical-cross-host` on all ~139 pages because the base host defaults to example.com; the real
invocation is `--dir site --url https://tantrastudio.app`. It is not a step in `publish-site.yml`
(it lives in `seo-indexing-gate.yml`), so run it by hand against new pages.
4. **A development-mode server does not test the admin gate.** `authOk()` returns true for ANY
token when `NODE_ENV !== 'production'` and no Supabase URL is configured, so a "wrong token is
refused" check passes falsely. Verify 403 with `NODE_ENV=production` + `ADMIN_TOKEN` set.
5. **Starting the app locally:** `PORT=… APP_URL=http://localhost:PORT DATA_FILE=/tmp/x/store.json
NODE_ENV=development ADMIN_TOKEN=… node server.js`. A fresh worktree may lack `node_modules`:
`pnpm install --offline` links it from the local store.
6. **The app host is noindex by design** (`server.js` sets `X-Robots-Tag` on non-asset paths), so
indexable pages belong on the marketing host. The review queue is on the app host; the directory
is not.
7. **`origin/main` moves fast.** Two lane branches cut from one tip mid-afternoon produced a
conflict in the sd baseline index alone, and the merge re-ran every gate; check
`git log --oneline <base>..origin/main` before claiming a lane is ready.

## Proof commands

```sh
python3 tests/test-events-generator.py      # fields, price guard, render, drift, retraction
python3 tests/test-publish-events.py        # failed read, wipe guard, prune, id collision (30 checks)
node --test tests/event-submissions.test.js # validation, 18+ gate, dedupe, notifier, approve/deny (38)
python3 .github/scripts/sd-check.py --config .github/scripts/sd-gate.toml   # ENFORCING, expect error=0
```
