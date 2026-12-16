# Recrawl and submission channels — what is actually API-able

Answers "the fix is deployed; is it submitted so the search engine recrawls?" without inventing a
capability. Establish the channel BEFORE promising an outcome, and report which channels ran.

## Decision table

| lever | reaches | API-able? | notes |
| --- | --- | --- | --- |
| sitemap `lastmod` freshness | every engine | n/a (it is the artifact) | The only lever fully under your control. Must be DERIVED from git, never a literal — see `seo-geo-discovery-audit` §16. |
| sitemap submission | Google (+Bing etc.) | yes: `PUT /webmasters/v3/sites/{siteUrl}/sitemaps/{feedpath}` | The identity must already own/have access to the property, and `siteUrl` must be the EXACT property string (`sc-domain:<domain>` or `https://<domain>/`). Check access with `GET /webmasters/v3/sites` first. |
| GSC "Validate fix" (rich-results issue) | Google only | **NO — UI-only** | No endpoint exists for requesting validation of an Enhancement issue. Never report it as done from the API side. |
| GSC "Request Indexing" (URL Inspection) | Google only | **NO — UI-only** | The URL Inspection API (`urlInspection.index.inspect`) is READ-ONLY; it reports Google's verdict, it does not ask for a crawl. |
| Indexing API (`urlNotifications:publish`) | Google | yes, but **only JobPosting / BroadcastEvent** | Using it for other content types violates the policy. An `Event` page is not eligible. |
| sitemap ping (`/ping?sitemap=`) | — | retired (2023) | A client that still gets 200 proves nothing about indexing. |
| IndexNow (`POST https://api.indexnow.org/indexnow`) | Bing, Yandex, Seznam, Naver | yes | **NOT Google.** Immediate; the practical recrawl nudge for the non-Google engines. |

Google's recrawl therefore rests on: a fresh sitemap, plus — only when a human is available for the
click — Validate fix / Request Indexing. Say that plainly instead of implying an API submission.

## IndexNow: prove the key file, or every ping is silently refused

The request body carries `host`, `key`, `keyLocation`, `urlList`. Acceptance depends on the key file:

- `keyLocation` must serve the key itself, HTTP 200.
- The **file NAME must equal its own CONTENT**. A file named `indexnow-<timestamp>.txt` containing the
  key serves 200 and is still rejected; only a file named `<key>.txt` whose body is `<key>` verifies.
- Check it without ever printing the secret: list the deployed `*.txt`, compare `Path(name).stem`
  against `Path(name).read_text().strip()`, and print only `name-matches-content` plus the live status code.

Capture the response code of the ping itself: `curl -s -o /dev/null -w '%{http_code}'`. A CI step that
uses bare `curl -s` prints nothing on success AND nothing on refusal — the two are indistinguishable in
the log, which is how a broken submission stays invisible for months. IndexNow answers 200/202 when
accepted; 403/422 means the key did not verify.

## A Google verdict is dated evidence, not a live fact

URL Inspection reports the state of Google's **LAST crawl**. A `FAIL` can describe markup that was fixed
after that crawl, so carry `lastCrawlTime` / `crawlAgeHours` next to the verdict and print a STALE VERDICT
line when the crawl predates the last deploy — otherwise you "fix" working code. Mechanism and the full
result shape: `structured-data-ci-gate` rule 24.

## Order of operations after a fix

1. Deploy, and verify the live artifact with a cache-buster and a PARSER (not a regex on a plain fetch).
2. Make the sitemap's `lastmod` reflect the change (derived from git).
3. If the host has an IndexNow step, confirm it ran on THAT SHA and that its status was captured.
4. For Google, the fresh sitemap is the signal; a Validate-fix click is a human step — never claim it.
5. Report which of these happened. "Deployed with a dated sitemap" and "submitted to Google" are
   different sentences and only one of them is true without a click.
