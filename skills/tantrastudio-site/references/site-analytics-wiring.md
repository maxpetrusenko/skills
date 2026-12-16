# Site analytics wiring (PostHog) + generator/shipping discipline

Applies to the static marketing site (`site/`, Cloudflare Pages) and any generated page.

## Rule 1 - the pairing: analytics bundle WITHOUT the SDK snippet = silent total loss

`assets/analytics.js` always pushes to a local `window.__events` array, and pushes to
`window.posthog` only when it exists. A page that loads the bundle but not the SDK init
snippet has no `posthog`, so events go into the local array and die with the tab. The page
renders, the console is clean, the `data-track` hooks look wired, and nothing is ever sent.

Symptoms of this class (recognise it, don't re-derive it):

- one event family looks healthy (`page_view` style events fire on the majority of pages)
  while the product/conversion families are empty for weeks - the blind pages are the
  minority of templates, so the aggregate looks normal
- the affected pages are exactly the ones a *generator* owns (course/magnet pages, profile
  and localised practice pages), because hand-pasted pages got the snippet and generated
  ones never did
- a query for any of the conversion events over all time returns zero rows

Detect: `scripts/audit-tracking-blindspots.py <site-dir>` (exit 1 when blind pages exist).

Prevent:

1. The snippet lives in ONE shared helper (`_tracking.py` style: the snippet constant plus
   `with_tracking(html)`), and every generator calls it on every page it renders.
2. Apply that transform at the single choke point where the rendered page is finalised,
   **before** the drift/`--check` comparison - if the write path and the check path build the
   page differently, `--check` reports drift forever and the generator proof test fails with
   "--check --diff disagrees with --check".
3. The wiring gate must assert **both directions**: (a) a page loading the chat bundle also
   loads the analytics bundle, (b) a page loading the analytics bundle also carries the SDK
   snippet. The one-directional version is what let this ship: 29 pages stayed invisible while
   every gate stayed green.
4. Run the gate as a negative control - remove the snippet from one page, confirm the gate
   fails with its message, restore. A gate you have never watched fail is not a gate.

## Rule 2 - a generator run can revert live work; diff before you commit its output

Before committing generated pages, run the generator's `--check` and `--diff` and READ it.
A stale template quietly deletes live content: navigation links, footer columns, copy
sections added by a different change, and cache-bust tokens.

- Generators must take cache-bust tokens from the asset-version lock file (e.g.
  `_assets.py` + `sync_asset_versions()`), never a literal `?v=4` in a template. The bump
  tool rewrites pages but not templates, so the next generator run undoes the bump.
- Reverting a token is not cosmetic: browsers keep the old asset for the cache TTL, so a fix
  silently stops reaching returning visitors even though the deployed file is correct.
- Copy decks/fixtures are part of the generator: when a hand-edit lands on a generated page,
  the fix belongs in the deck/template, or the next run reverts it again.

## Rule 3 - prove an analytics change on production before saying it is done

1. Fetch the exact URL the HTML references, **including its `?v=` token**, and confirm the new
   content (hash or grep). A cache-buster query string of your own hides a stale CDN copy and
   makes a correct deploy look broken.
2. Real browser on the live page: hook the events, perform the action, assert the custom event
   fires WITH its expected properties and the capture request returns 200.
3. Read the event back from the API (timestamp + property values) - ingestion is only proven by
   reading it, not by a 200 on the request.
4. Do the negative control first (Rule 1.4), then claim.

Zero events for a surface before the fix is the strongest statement you can make; get it with a
single query over ALL time, not a 30-day window.

## Rule 4 - shipping: never merge on pending checks, never hand-deploy as the routine fix

- `main` is deployed by CI on push, and the gates run **before** the deploy step. One red gate
therefore blocks every deploy while the run list looks like a queue, a slow runner, or a broken
deploy job. When merges land and production stays behind, find the RED gate by running the gates
locally from a fresh worktree on `origin/main` - diagnosing the queue instead wastes the hour.
- Run the same gates locally before opening the PR, then let CI publish. A hand-deploy is
acceptable only to unblock a live bug, and it must be followed by fixing the gate and letting CI
re-deploy `main` - otherwise production drifts from the committed tree and the next deploy
reverts the hotfix.
- Read the run list for what it actually says: `cancelled` on a `cancel-in-progress: false`
workflow means something else cancelled it (not self-inflicted), whereas a job that never starts
is a runner fact and a run that fails at a gate is a code fact. Report which one it is.
- A permanently red gate is very often a stale generator: fix the template/copy deck, not the
generated pages (Rule 2). Never "fix" a drift gate by re-running the generator and committing its
output without reading the diff - it deletes live content and rolls cache-bust tokens back.

## PostHog private API + HogQL - facts that cost time

- Base: `https://us.posthog.com/api/projects/<project-id>/`. `POST /query/` needs
  `{"query": {"kind": "HogQLQuery", "query": "..."}}`. The `SQL` kind is **rejected** for
  personal API keys.
- Do not alias with reserved words (`max(timestamp) last` breaks the parser).
- Filter by time inside the query. A bare `ORDER BY timestamp DESC LIMIT n` on `events` can
  return stale ordering right after a new event lands.
- Missing-property test: `coalesce(properties.x, '') IN ('', 'null')`. `has(properties,'x')` is
  the ClickHouse array function - wrong tool. `properties.x IS NULL` is the strict form.
- Required properties are **per event**. A matrix that checks every property on every event is
  100% false positives (a chat-only property is correctly absent on page views) and will get the
  watchdog ignored - keep an explicit per-event required list.
- "Event went silent" checks need an expectation list of surfaces that SHOULD convert;
  unscoped they flag every blog/article page as broken.
- Count events, not `uniq(distinct_id)`, while persistence is memory-scoped: the SDK mints a new
  distinct id per page load, so unique counts are meaningless (1,223 page views = 1,223 ids).
- Verified reachable with a personal key: `GET /alerts/`, `/annotations/`, `/insights/`,
  `/dashboards/`. Threshold alerts do exist (trends, funnels, SQL/HogQL insights only - not
  retention/paths/lifecycle). `GET /api/personal_api_keys/` returns **403**: key scope changes
  are a UI job, so a read-only key for unattended cron is a human step.
- `ip: false` in the JS snippet is deprecated and does nothing: verified that 100% of events
  still carried `$ip` and `$geoip_*`. The real control is the project-level "Discard client IP
  data" setting - check it before describing a site as banner-free/privacy-first, especially
  with EU traffic.

## First-hour checklist for a "why is this metric empty" report

1. Run the blind-page audit (Rule 1) - this is the most common cause and looks like healthy data.
2. Look for a deleted event dispatcher/listener in a recent refactor of the page bundle.
3. Open the project's ingestion-warnings view: dropped events surface ONLY there (invalid
   timestamp, payload too large, illegal distinct id).
4. Check funnel step definition - "first-ever occurrence" silently excludes users whose first
   event does not match the step filter.
5. At low volume, check whether your own visits are the data (exclude localhost/staging).
