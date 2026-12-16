# Verifying a Consumer-AI Chat Research Dump

Applies when the source material is a chat-style research answer (AI Mode, "deep research"
reply, a pasted summary with a source list) that the user wants acted on — filed to a
knowledge base, used to pick a product, or turned into an email.

The dump mixes three tiers of claim and the work is separating them:

- **Checkable against a primary artifact** — fees, item counts, dates, versions, domain
  weights, eligibility rules. Fetch the artifact.
- **Checkable only for liveness** — whether a route, vendor, or program exists at all.
  Fetch the URL.
- **Uncheckable** — "most of my exam questions came from this vendor", community consensus,
  private outcomes. Label, never launder into advice.

## 1. Batch link-check

```bash
for u in <url1> <url2>; do
  curl -s -o /dev/null -w '%{http_code} %{url_effective}\n' -L --max-time 15 \
    -A 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36' "$u"
done
```

Run it from Python when a URL contains `&` (a shell loop breaks on the unquoted ampersand,
and the failure looks like a syntax error rather than a bad link). `-L` matters: a 301 to an
error page (`?error=true`, `/home`) is a dead posting, not a live one. Compare
`%{url_effective}` against the URL you asked for.

What the statuses mean in practice:

- `200` live. `404` invented or moved. `5xx` often a dead alternate domain when a sibling
domain answers 200.
- `403` bot-wall (Cloudflare/WAF): the page works in a browser. Record "bot-walled,
  unverified" — do not delete the link and do not call it broken.
- A 200 on a marketing page proves reachability only. Anything behind sign-in (a purchase
  button, a download, a partner-tier discount) stays unverified until a signed-in session
  reads it.

## 2. Host and tenant checks

Fetch the URL exactly as given. Products publish the same object on several hosts:

- public tenant vs partner tenant of one LMS (`x.skilljar.com` vs `x-partners.skilljar.com`);
- regional domains (`.io` / `.ai` / `.dev` / `.co` — only one is real);
- `claude.com` vs `claude.ai`, `anthropic.com` vs `anthropic-partners.*`.

A slug that 404s on one host and resolves on another is a finding about access gating: which
SKUs exist for the public, and which only for members. Report the split; it usually answers
the user's real question ("can I even register?").

## 3. Pull the primary artifact out of a gated catalogue

Vendor catalogues (Skilljar, Thinkific, Docebo, Everpath-backed course platforms) are
JS-rendered but leak their document URLs in the page HTML. Fetch raw and grep for `href`
and escaped JSON pairs; guides, policy PDFs, and terms PDFs are typically public on a CDN
(frequently an S3 `everpath-course-content` bucket or equivalent) even when the catalogue
itself needs a login.

```bash
# harvest links (page JSON encodes them with escaped quotes)
curl -sL -A 'Mozilla/5.0' "$PAGE" | grep -oE 'https?://[^"\\ <>]+\.pdf' | sort -u
# then read the artifact instead of paraphrasing
pdftotext -layout guide.pdf - | grep -nE 'fee|items|time limit|passing|weight|prerequisite'
pdftotext -layout policy.pdf - | grep -niE 'confidential|disclos|unauthorized|prohibited'
```

`-layout` preserves the tables that carry the numbers (fee, item count, domain weights);
plain `pdftotext` collapses them into an unreadable column. Two useful greps: `"[0-9]{1,2}%"`
for blueprint weights, and the revision table (`Version 1.0 | Initial publication | <month>`)
to date a "newly released" program.

## 4. Liveness of a status claim

- "Coming soon" / "not yet available" is wrong when a published v1.0 guide, a purchase page,
  and a prep-course listing all exist. Newness is not the same as unavailability.
- "Applications are open / rolling" on a marketing or FAQ page is contradicted by an empty
  board: `curl -s https://boards-api.greenhouse.io/v1/boards/<board>/jobs` and read
  `jobs: 0`. Report both and say which one is current.
- Prefer the vendor's own page over an aggregator for dates and eligibility bars; aggregators
  silently carry last cycle's terms.

## 5. Output shape

A claim → evidence → verdict table, one row per load-bearing claim, with the fetched source
in the evidence cell. Then, separately:

- what remains unverified, and the single action that settles it (usually "sign in and open
the purchase page");
- vendor/community claims kept but labelled unofficial — deleting them hides something the
  user saw and may act on anyway;
- policy checks before a vendor claim becomes advice: a practice-question vendor claiming
  "most of my questions came from this bank" can violate the exam owner's own policy when it
  treats exam content as confidential. The finding is the risk, not the tip.
