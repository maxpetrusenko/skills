# Search Console pickup for a link mesh

The last mile of backlink work: the links are live, now get the search engine to notice them.

## The API cannot request indexing

Search Console has **no endpoint that requests indexing for a normal URL**. The Indexing API is
restricted to `JobPosting` and `BroadcastEvent`. A Googlebot visit cannot be triggered by an API
call, so do not promise the user one and do not spend a session looking for it.

The only pickup nudge the API can perform is a **sitemap resubmit**, which re-reads the file and
re-queues its URLs. That is worth doing after any mesh deploy.

```http
PUT https://www.googleapis.com/webmasters/v3/sites/{siteUrl}/sitemaps/{feedpath}
Authorization: Bearer <token>

# 204 = accepted. 403 = the credential is not a user on that property.
```

`siteUrl` is URL-encoded and is the property form, e.g. `sc-domain:example.com`.

## Fleet tooling

```bash
export GSC_SERVICE_ACCOUNT_JSON="$(doppler secrets get GSC_SERVICE_ACCOUNT_JSON \
  --project api_keys --config dev --plain)"

python3 manager/scripts/gsc-submit.py --sites                    # what the account can see
python3 manager/scripts/gsc-submit.py --submit default           # Max-owned properties in the list
python3 manager/scripts/gsc-submit.py --submit all               # + the optional set
```

Scope for submitting is `https://www.googleapis.com/auth/webmasters`; the read-only pull/inspect
script uses `webmasters.readonly`. The service-account JSON is never printed — read it on stdin the
way the other fleet scripts do.

An existing pull/inspect script for the fleet lives at `tantraStudio/docs/gsc/gsc.py`
(`pull`, `inspect`, `sites`). It defaults to one brand's property, so always pass `--site`
explicitly and keep each brand's numbers in its own report. Never aggregate a sensitive brand's
Search Console data into a report about a different property.

## Property membership is the usual blocker

The service account is a `siteOwner` on a subset of properties only. `--sites` prints exactly which.
There is **no API endpoint to add a user to a property**, so a property the account cannot see is a
one-action manual UI item for Max: Settings → Users and permissions → add the service-account
address. Say which properties are unregistered and name that action rather than reporting the
sitemap as "submitted" for a 403.

## URL Inspection is read-only — read it as state, not as a pass/fail

`inspect` returns `verdict`, `coverageState`, `indexingState`, `robotsTxtState`, `pageFetchState`,
`lastCrawlTime`, `googleCanonical`, `userCanonical`. How to read the three states that actually come
up after a mesh deploy:

- **`Submitted and indexed` with an old `lastCrawlTime`** is the normal, healthy case: the page is
  in the index and the new links land on the next recrawl. Do not report an indexed page as broken
  because its crawl predates the change.
- **`Crawled - currently not indexed`** means the crawl happened and the page was not selected. The
  canonical and `robotsTxtState` are then the things to check, and the fix is content and internal
  links, not another nudge.
- **`URL is unknown to Google`** means the page is not in the index at all. Check that it is in
  `sitemap.xml`, that `robots.txt` carries the `Sitemap:` line, and that some crawled page links to
  it — a sitemap entry alone is not enough for a page with no inbound internal links.

Inspect the canonical URL exactly as it appears in the sitemap. A trailing slash the site does not
use returns a different, unrelated record and reads as "not indexed" for a page that is indexed.

## Report shape

```text
Resubmitted:  <property> — <sitemap url> — 204
Unregistered: <property> — add <service-account> as a user (manual UI action)
Before:       <url> — <coverageState>, last crawl <date>, canonical <ok|mismatch>
```
