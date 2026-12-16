# Automating Search Console end to end (no UI clicks)

Measured on 2026-09-12 for `maxpetrusenko.com`, `tantrastudio.app` and
`geo-analyzer.com`. Every step below was executed; nothing here is inferred.

## Why this exists

The Search Console API has **no user-management endpoint**, so "add the service
account as a user" reads like a manual step. It is not: ownership can be *claimed*
programmatically through the **Site Verification API** whenever you control DNS for
the property — which you do, because the zones are on Cloudflare.

The script that does it: `manager/scripts/sd-gsc-inspect.py` (stdlib-only, mints its
own RS256 JWT — import it and override `SCOPE` to reuse the credential path).

## The chain

```bash
# 1. project + service account + key (once)
gcloud projects create max-seo-inspection --name="Max SEO Inspection"
gcloud services enable searchconsole.googleapis.com --project max-seo-inspection
gcloud services enable siteverification.googleapis.com --project max-seo-inspection
gcloud iam service-accounts create gsc-inspection --display-name="GSC URL Inspection sampler" \
    --project max-seo-inspection
gcloud iam service-accounts keys create /tmp/gsc-key.json \
    --iam-account gsc-inspection@max-seo-inspection.iam.gserviceaccount.com

# 2. store the key where the jobs read it (never on a command line that gets logged)
doppler secrets upload --project api_keys --config dev /tmp/gsc.env   # GSC_SERVICE_ACCOUNT_JSON='...'
gh secret set GSC_SERVICE_ACCOUNT_JSON --repo <owner>/<repo> < /tmp/gsc-key.json
```

```python
# 3. per domain: token -> DNS TXT -> verify   (scope: https://www.googleapis.com/auth/siteverification)
POST https://www.googleapis.com/siteVerification/v1/token
     {"site": {"type": "INET_DOMAIN", "identifier": "example.com"},
      "verificationMethod": "DNS_TXT"}                      # -> {"token": "google-site-verification=..."}

#    publish it at the APEX via Cloudflare (ttl 300 so Google sees it fast)
POST https://api.cloudflare.com/client/v4/zones/<zone_id>/dns_records
     {"type": "TXT", "name": "example.com", "content": "google-site-verification=...", "ttl": 300}

POST https://www.googleapis.com/siteVerification/v1/webResource?verificationMethod=DNS_TXT
     {"site": {"type": "INET_DOMAIN", "identifier": "example.com"}}   # -> dns%3A%2F%2Fexample.com
```

```python
# 4. bridge verification -> Search Console   (scope: https://www.googleapis.com/auth/webmasters)
PUT https://searchconsole.googleapis.com/webmasters/v3/sites/sc-domain%3Aexample.com
GET https://searchconsole.googleapis.com/webmasters/v3/sites      # -> sc-domain:example.com
```

That last `PUT` is the step that looks optional and is not: verification produces a
`dns://` resource, while Search Console tracks domain properties as `sc-domain:`.
A successful `sites.add` also proves the verification took, because it only succeeds
for an identity that already owns the domain.

## Operating notes

- **Quota:** URL Inspection is 2,000/site/day, 600/min, 15,000/min per project. Cap
  any sampler run (`--max`) and never let a loop set its own bound.
- **The account is an owner.** A leaked key can act on the property. Scope tokens to
  `webmasters.readonly` for inspection, keep the key in Doppler + a repo secret, and
  rotate it like any other credential.
- **Separate properties.** This creates `sc-domain:` properties even when the human's
  Console has a URL-prefix property for the same site. They are distinct entries with
  distinct data. Fine for inspection; say it out loud so nobody thinks history moved.
- **A verdict is not a finding without its date.** Always read `lastCrawlTime` and
  `coverageState` from `indexStatusResult`, carry them in the report, and print a
  `STALE VERDICT` line when a `FAIL` is older than the last deploy. See rule 24.
- **Exit contract:** a missing credential or a dry run exits **3**, never 0. "Google
  says it is clean" and "Google was never asked" must never share an exit code.
- **Version the harness.** A proof left in a gitignored directory rots unobserved: one
  of these went on reporting 5 failures after a contract change because nothing ran it.
  `tests/gsc-sampler-proof.py` is the versioned harness (8 cases, runs with no real
  credential by using a throwaway key).

## Which gate goes where — input in every repo, outcome in exactly one

Two different questions, two different homes, and putting either in the wrong one wastes
money or protects nothing.

- **Input validation** (robots, sitemap, canonical, JSON-LD over the built artifact) belongs
  in EACH consumer repo's CI, pre-deploy, because that is the only place it can block a bad
  deploy and the rule it enforces is a property of that repo's own build.
- **Outcome validation** (Index Coverage states from the URL Inspection API) belongs in ONE
  central repo on a schedule. It is a post-deploy fact about Google's crawl, it cannot block
  anything, and duplicating it per repo multiplies Actions minutes for zero extra signal.
- **An outcome gate left in report-only forever is a log, not a gate.** Promote the classes it
  can actually act on fail-closed, and name in the config the classes it cannot — a page Google
  has crawled and declined to index is a content/authority verdict, not a code defect. Naming
  the exception per class is what stops the next reader from silencing the whole gate because
  it went red on something no commit could fix.

## The sweep: bucket coverage states, then re-probe every error LIVE

- **Bucket on the leading clause of `coverageState`, never on a `not indexed` substring.**
  `Crawled - currently not indexed` and `Discovered - currently not indexed` are opposite
  facts: the first means Google fetched the page and chose not to index it (content/quality,
  or duplicate clustering), the second means it was never fetched at all (crawl budget, no
  internal links). Match the full prefix; collapsing them into one bucket hides the single
  most actionable distinction in the report. Other states worth their own row:
  `Submitted and indexed`, `Alternate page with proper canonical tag`, `Duplicate without
  user-selected canonical`, `Duplicate, Google chose different canonical`, `Page with redirect`,
  `Soft 404`, `Not found (404)`, `Blocked by robots.txt`, `Excluded by 'noindex' tag`,
  `URL is unknown to Google`.
- Report per property as a state TABLE with counts, never as a single "N problems" number —
  the distribution is the finding.
- **Every error-band verdict must be re-probed against the live URL before it becomes a
  finding.** Measured: all 9 `404`/`noindex` verdicts on one property answered 200 with the
  correct canonical on the live URL, and the export was ~119 days old. Classify each verdict
  LIVE DEFECT vs STALE REPORT, print the crawl age beside it (rule 24), and never "fix" a page
  because a verdict is red — fix only what a live probe reproduces.
- **A property absent from `sites.list` is invisible, not clean.** Name it as a gap; a
  host that carries a `google-site-verification=` TXT but is unreadable by the account is one
  ownership add away from being measurable.
- **A host the platform cannot serve `robots.txt`/`sitemap.xml` for is excluded from the lane,
  not silently passing it** — say which hosts are out and why (a Google Sites property hosts
  neither file).

## Google picking a DIFFERENT DOMAIN as canonical is not a markup bug

Symptom: `Duplicate without user-selected canonical` where the canonical Google selected is a
third-party host — not the site's own sibling domain. Triage in this order, and stop as soon as
one step explains it:

1. **Prove there is no cloaking.** Fetch the same URL twice, once with a browser UA and once with
   `Googlebot` (and `Googlebot-Smartphone`), and compare bytes and length. Identical bytes kill the
   on-site hypothesis outright.
2. **Inspect the EDGE, not just the app.** Per-user-agent rewriting is an edge/CDN feature, not a
   framework one. On Cloudflare, `GET /zones/<zone_id>/rulesets` is where transform rules,
   dynamic redirects and worker routes live; if the only rulesets are Normalization + the managed
   WAF + DDoS L7, there is no per-crawler variation and the app is clean by construction. Delete
   the hypothesis rather than restating it.
3. **Read what the HTML actually serves** — `<link rel="canonical">` and any `X-Robots-Tag`.

If 1-3 are clean, this is off-site link clustering: Google has decided another domain owns the
cluster. **Nothing in the markup fixes it, and editing a canonical that is already correct makes
the site worse.** The only levers are off-site (the links that created the cluster) and a UI
re-index request — say that instead of shipping a change that cannot move the number.

- **There is no "request indexing" API.** The Indexing API accepts only `JobPosting` and
  `BroadcastEvent`; the URL Inspection API is read-only. Asking Google to recrawl is a Console UI
  action — never promise it programmatically, and never report it as done.
- **Zone-level settings need their own scope.** Bot Fight Mode and security level live behind
  `Zone Settings:Read`; a DNS-scoped token answers `9109 Unauthorized` on `/settings` and returns
  nothing for worker routes. That is an UNMEASURED variable, not a clean bill — report it as a named
  unknown with the dashboard check, and never as "verified no bot interference".
- **Never conclude "not cloaking" from the app layer alone when the edge was unreadable** — say what
  was measured (bytes, rulesets) and what was not (zone settings), separately.
