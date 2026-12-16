# Reading the app-side funnel

Product events tell you what was clicked; the app store tells you what happened
afterwards. For a lead/booking style funnel the store is where the real drop-off
shows up, and it is usually the only place a source attribution exists.

## Self-hosted Supabase (PostgREST) behind Cloudflare

A plain `urllib`/`curl` request carrying only `apikey`/`Authorization` gets the
edge bot block (`403` with `error code: 1010` in the body, "banned your access
based on your browser's signature"). That reads like an auth failure and is not.
Send a browser-like header set:

```python
headers = {
    "apikey": KEY, "Authorization": f"Bearer {KEY}",
    "Content-Type": "application/json", "Accept": "application/json",
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36",
}
# GET <supabase>/rest/v1/<table>?select=*     /  ?id=eq.<row>&select=body
```

## State-blob stores are keyed by environment

Apps that persist a whole JSON state blob keep **one row per environment**. A
query for the table without a filter returns whichever row sorts first and is
routinely the wrong one:

- list first: `?select=id,updated_at` → e.g. `development`, `production`;
- then fetch the intended one explicitly: `?id=eq.production&select=body`.
- Confirm freshness from `updated_at` before reporting anything from it; a stale
  row makes a live app look dead.
- The rest of the row is metadata — `{id, body, updated_at}`. The collections live
  **under `body`**, so a reader that treats the row itself as the state dict
  reports an empty store and sends you hunting for a data problem that is not there.
- A repo-shipped puller script usually resolves the state id from `.env*`, and that
  default can be a non-production id. Read the script's default before trusting its
  numbers, and pass the production id explicitly.

## Aggregate, never dump

These blobs carry real people: names, phones, emails, message bodies. Report
counts, statuses, and date histograms only — never message content, never contact
fields. Then EXPLAIN the funnel rather than listing it: which state means the
drop-off happened.

What to extract, in order of value:

1. **Counts per collection** and a per-day histogram for the last ~3 weeks, so a
   bulk import or a CI burst is visibly different from organic growth.
2. **Status counters** on the funnel objects (e.g. `pending` vs `completed` vs
   `disabled`). 100% in one state is the finding; go read the writer next.
3. **Source attribution** — handoff/lead/lead-intent packets frequently store an
   `observedSource` + confidence (referrer host, UTM). This is usually richer
   than the web analytics referrer table, and AI-assistant sources (`chatgpt.com`)
   appear here early and in numbers.
4. **Field completeness** — counts of which routing fields arrived empty
   (timing, language, service) point straight at friction in the chat/form flow.
5. **Test-vs-real separation** — filter out synthetic identities
   (`ci-*`, `hermes-*`, golden-path harness visitors) before quoting any rate, or
   the harness inflates every stage. **Check which collection actually carries the
   identity first:** thread/message rows in a normalised store often keep only a
   hashed client id, so a prefix filter works only on the records that expose it
   (handoff/lead packets). Where the identity is unavailable at the level you are
   counting, your stage histogram is an UPPER BOUND — say so, and bound it against
   the real-vs-synthetic split on the record that does carry the id.
6. **The current step, if the store keeps it.** When each entity carries its own flow
   state (a thread's `state` / `conciergeState`-style object with `profile` plus
   `lastQuestionId` / `lastStep`), that one field IS the drop-off curve: an entity
   resting on step N stopped there, because answering would have advanced it. Pair
   it with the profile's per-field fill rates and you have per-question friction with
   no event tracking at all — the cheapest funnel read available, and it still works
   when the client event layer is quiet.

## Two store locations, often disagreeing

A repo-local state file and the production store are different data sets; never
quote the local one as production. Find the production location from the app's
load chain (remote DB → remote API → local file → seed) and confirm it from the
running container's env var names, not from the repo.
