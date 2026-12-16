# Duplicate `*.pages.dev` hosts — and what can actually neutralise them

Topic: a Cloudflare Pages project is reachable at BOTH its `*.pages.dev` hostname and its custom
domain, serving byte-identical bytes. This file records which remediation mechanisms work, which
provably cannot, and how to grade the real risk per host instead of treating every host as an
emergency.

## Mechanisms, tested

- **Pages serves identical bytes per host.** `robots.txt` and page HTML hash the same on both hosts
  (sha256 across two projects). Consequence: a per-host `robots.txt`, and a host-conditional `meta
  noindex`, are impossible at the content layer — fix it above the content, not in it.
- **A missing `robots.txt` returns 200 HTML from the SPA fallback**, which a crawler reads as a
  valid file. "robots returned 200" is not evidence that a robots file exists; read the body.
- **A zone-level Redirect Rule cannot match `pages.dev` at all.** Zone dynamic-redirect rulesets only
  evaluate for traffic proxied by that zone, and `*.pages.dev` is Cloudflare's own zone. Eliminate
  this option first — it looks like the obvious fix and is unavailable.
- **A `_redirects` file cannot match on the request host.** The source must be a PATH, so an
  absolute-URL source is silently dropped and never fires; a path-only `/*` rule fires on the custom
  domain too, redirecting the real site. That is why a "canonicalise the pages.dev host" rule that
  reads correctly in the repo does nothing in production.
- **Working mechanism:** a Pages Function (`functions/_middleware.js`) that reads the request `Host`
  and 301s to the custom domain with the path preserved. Verified with an inverted-condition control
  returning 200 + marker. It fires only on the `pages.dev` host, needs no DNS change and no extra
  credential, and leaves the custom domain untouched by construction.
- **Alternatives that need a scope** (ranked): account-level Bulk Redirects (needs `Mass URL
  Redirects Write`), Cloudflare Access scoped to the `*.pages.dev` host (needs `Access: Apps and
  Policies Edit`, carries custom-domain risk, and needs a write probe to confirm it is even
  possible).
- **The deployment record tells you whether a project can be bypassed:**
  `wrangler pages project list` prints a Git Provider column, and
  `wrangler pages deployment list --project-name <n>` shows whether deployments are direct uploads
  or git-sourced. Direct-upload means anyone holding the token can deploy straight past CI.

## Grade the risk before calling duplicates a fleet-wide problem

Fetch each host and read its `<link rel="canonical">`:

| What the host serves | Grade |
|---|---|
| canonical → the real domain, content matches | LOW — a canonicalised mirror; Google consolidates; fix in bulk when convenient |
| **no canonical at all** | **HIGH — the genuine duplicate**, nothing says which URL is real, and the `.pages.dev` host is often crawled first |
| already `noindex,nofollow` | NONE |
| no custom domain behind it | orphan host — decide whether it should exist |

A typo'd project **subdomain** is a live duplicate pretending to be a dead entry: a host that fails

to resolve under the name you expect can be serving content under a misspelled one. Read the
project's own subdomain from the API rather than assuming it matches the project name.

## Probe recipe

    wrangler pages project list                       # domains + Git Provider per project
    wrangler pages deployment list --project-name X   # last deploy + source type
    curl -sI https://<host>.pages.dev/                # 200 vs 301
    curl -s  https://<host>.pages.dev/ | grep -o '<link rel="canonical"[^>]*>'
    shasum -a 256 <(curl -s https://<host>.pages.dev/robots.txt) \
                  <(curl -s https://<domain>/robots.txt)

Record the pre-state (domains, deployment id, last deployment sha) before touching a project, and
restore it afterwards: a probe on a stale preview must leave that preview working.
