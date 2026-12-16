# Weekly radar tooling state — 2026-06-22

Update on the Google Flight Deals Beta failure shape documented in
`weekly-radar-2026-06-16-tooling-blocked.md`. The Beta is still
unusable from an unsigned-in Browserbase cron session, but the
visible symptom is **slightly** different now. Worth noting so the
next run does not misdiagnose it as a fresh regression.

## What changed vs. 2026-06-16

- **2026-06-16 finding:** after dismissing the intro modal and
  *typing* a query, the results area immediately showed
  `"Sign in to your Google Account to access this feature"` with no
  deal cards rendered. Typing was enough to trigger the gate.
- **2026-06-22 finding:** after dismissing the intro modal, the
  empty-query state shows the placeholder
  `"0 deals from Austin for a trip in the next 6 months"` and
  `"No deals found for your search"`, with three suggestion chips
  ("Food lovers", "Beach vacation", "Romantic getaway") and the
  FAQ. The sign-in gate is **not** visible yet. After clicking a
  suggestion chip (or submitting a real query), the placeholder
  collapses and the main panel is replaced by a lone **"Sign in"**
  button — i.e. the gate is still there, just gated one click
  later. Typing text alone is *not* enough to trigger it; you have
  to issue an actual search.

## Implication for the weekly radar cron

- The cron cannot satisfy this gate either way. Whether the empty
  state shows the placeholder or the sign-in gate is a Google UI
  detail; both produce the same outcome (no real deal cards).
- Continue to treat Google Flight Deals Beta as opt-in for cron
  runs and rely on the recovery lanes documented in
  `weekly-radar-2026-06-16-tooling-blocked.md`:
  1. signed-in Browserbase profile (one-time),
  2. paid/API lane (Duffel, Kiwi Tequila, Skyscanner Partner),
  3. email/feed digest lane (Going / Scott's / Thrifty Traveler).
- If the cron preflight sees the empty-state placeholder chips
  ("Food lovers", "Beach vacation", "Romantic getaway"), do **not**
  conclude that the lane is now healthy. Click a chip or fire a
  query first; if the result panel collapses to a lone "Sign in"
  button, the lane is still dead.
- The 2026-06-16 symptom checklist is still the right gate; this
  note only refines what the empty state looks like.

## Other lanes (this run)

- `capitalone.com/travel/` and the `/learn/articles/...` tree
  return the Capital One "Page Not Found" template from the same
  Browserbase session, even on routes the public internet still
  resolves (404 is real for `capitalone.com/travel`; the learn
  tree is likely soft-404'ing for unsigned-in Browserbase
  fingerprints). The Capital One Travel / Venture X benefit
  surface has not changed materially since 2026-05-18, so the
  skill's existing references still hold; this is documented as a
  data-fetch quirk, not a product change.
- Headless curl + browser both confirm Google Flights classic and
  Capital One Travel still resolve at the DNS/HTTP layer; the
  data-fetch failure is Bot/Datadome class, not a real outage.

## Action

No skill patch needed. The skill's 2026-06-16 reference and the
existing Flight Deals Beta pitfalls already cover this case. This
note is for the next cron operator so they do not waste cycles
reconfirming the empty-state placeholder before clicking through
to the sign-in gate.
