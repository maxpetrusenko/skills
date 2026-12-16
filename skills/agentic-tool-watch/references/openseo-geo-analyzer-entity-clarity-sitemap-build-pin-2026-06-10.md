# Daily OpenSEO fallback — geo-analyzer.com (2026-06-10)

Domain: https://geo-analyzer.com/
Project: `~/Desktop/Projects/GEO-Analyzer` (Next.js 14 App Router; live on Netlify + Vercel configs present)
Last repo commit: `e6de4fd 2026-05-12 12:48:16 -0400 chore: preserve local signin and main guard`
Live build timestamp on sitemap dynamic routes: `2026-04-22T18:10:04.816Z` — **20 days behind the repo**
Public URL source: `.env` line 25 → `NEXT_PUBLIC_SITE_URL=https://geo-analyzer.com`; mirrored in `lib/site-url.ts`. No public URL in `package.json` homepage; netlify.toml + .vercel/ configs both present.

This run surfaced three class-level diagnostic patterns that future OpenSEO scans should look for on Next.js / App Router sites. Each one is broader than a single repo and worth keeping in the playbook.

## Pattern A — Python `urllib` 403s on bot-aware Next.js sites

`geo-analyzer.com` returns **HTTP 403** to the default Python `urllib` user agent, but serves the same URLs with HTTP 200 to `curl` carrying a real-looking UA. Reproducible:

```python
# FAILS — 403 on every geo-analyzer.com path
urllib.request.urlopen('https://geo-analyzer.com/contact', timeout=15)
```

vs.

```bash
# WORKS — 200, full body
curl -sL -A 'Mozilla/5.0 (compatible; HermesOpenSEODaily/1.0; +read-only audit)' \
  -o /tmp/atw-pg.html https://geo-analyzer.com/contact
```

**Why it matters:** `~/.hermes/state/openseo-daily/remote_audit.py` already uses a custom UA, so the homepage + robots + sitemap probes work fine. But ad-hoc cross-page checks (e.g. comparing footer vs JSON-LD emails across 9 URLs) done inline with plain `urllib.request.urlopen` will silently fail and report zero evidence. The audit will look "complete" and produce a green report with empty data.

**Default to `curl -sL -A '<real UA>' -o /tmp/atw-pg.html` for any HTTP probe in the daily scan**, then read the file with `read_file`. Reserve `urllib` for cases where you genuinely need a Python-native client and the site is known to accept it.

**Existing skill pitfall coverage:** none. Add to the SKILL.md body under the `openseo-daily` workflow: "Use `curl` with a real UA, not `urllib.request`, for any HTTP probe; the default Python UA returns 403 on bot-aware Next.js sites behind Cloudflare/CDN WAFs (e.g. geo-analyzer.com, observed 2026-06-10)."

## Pattern B — Sitemap `<lastmod>` build-time pinning on Next.js dynamic routes

`https://geo-analyzer.com/sitemap.xml` carries 135 URLs and 89 distinct `<lastmod>` values. The diagnostic tell is **a cluster of dynamic routes stamped with an exact `next build` timestamp**, in this case:

- 22 URLs at `2026-04-22T18:10:04.816Z` (build-time stamp on `/`, `/pricing`, `/docs`, `/faq`, `/blog`, `/authors`, `/compare`, `/about`, `/contact`, `/privacy`, `/terms`, and 10 more)
- 14 URLs at `2026-02-23T00:00:00.000Z` (the entire `/compare/*` library, stamped ship-day)
- 8 URLs at `2026-03-18T00:00:00.000Z` (category/author pages)
- 14 URLs at `2026-01-*T00:00:00.000Z` (older blog posts)

**Two distinct smells, one remediation:** the 22 build-time stamps indicate `app/sitemap.ts` is emitting `new Date()` (or the build clock) for dynamic routes instead of per-page frontmatter `dateModified`. The 14 `/compare/*` stamps at `2026-02-23` are hard-coded frontmatter that nobody has touched in 4 months. The repo's last commit is 3 weeks newer than the live build.

**Why this is high-leverage on a product that sells freshness:** the product's own README advertises an "Update Frequency by Topic Volatility: AEO Refresh Policy" playbook and a `BlogPosting` JSON-LD example. The same site's `/blog/generative-engine-optimization-strategy-framework-examples` page carries `BlogPosting.dateModified: 2026-04-29` in the schema but `2026-04-22T18:10:04.816Z` in the sitemap — the two dates disagree on the same page, which is the exact failure mode the playbook warns about.

**Reproduction recipe:**

```bash
curl -sL https://geo-analyzer.com/sitemap.xml -o /tmp/sm.xml
python3 -c "import re,collections; t=open('/tmp/sm.xml').read(); \
  lm=re.findall(r'<lastmod>([^<]+)</lastmod>', t); c=collections.Counter(lm); \
  print('distinct=', len(c), 'top10=', c.most_common(10))"
```

If `distinct_lastmod << url_count` and the top value is a `T...Z` build timestamp, the site has build-time pinning on dynamic routes. Compare to `git log -1 --format='%ci'` in the repo: a `live_lastmod < repo_last_commit` gap is the AEO freshness smell.

## Pattern C — Multi-source contact-email split (entity-clarity failure)

`geo-analyzer.com` ships **three different support emails** on the very site that scores "Entity Clarity" at 30% in its own `lib/analyzer.ts` `SCORING_PROMPT`:

| Source | Email |
| --- | --- |
| Footer visible body (every page) | `leramuradyan@gmail.com` |
| Organization `JSON-LD` `contactPoint.email` | `valerie@weblydev.com` |
| Footer template placeholder (leaks on `/` and `/contact`) | `you@example.com` |
| `https://geo-analyzer.com/llms.txt` last line | `Email: leramuradyan@gmail.com` |

A crawler or LLM extracting a "support contact" for the brand will pick one and lose the others. Worse, two of the three are personal Gmail/weblydev addresses, none of them is a role alias (`support@…`, `hello@…`).

**The repo already has the right pattern:** `lib/site-url.ts` exists as the single source of truth for `SITE_URL`. A sibling `lib/contact.ts` exporting `SUPPORT_EMAIL` (with `process.env.NEXT_PUBLIC_SUPPORT_EMAIL` override) would let the Footer, root-layout JSON-LD, and `llms.txt` generator all import the same constant. The patch is ~10 lines across 3–4 files.

**Audit recipe:** for any audited site, extract emails from three sources and diff:

```bash
UA='Mozilla/5.0 (compatible; HermesOpenSEODaily/1.0; +read-only audit)'
curl -sL -A "$UA" https://geo-analyzer.com/ -o /tmp/p.html
# 1. visible body emails
python3 -c "import re; print('visible:', sorted(set(re.findall(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', open('/tmp/p.html').read()))))"
# 2. JSON-LD only emails
python3 -c "import re,json; h=open('/tmp/p.html').read(); bs=re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', h, re.DOTALL); print('jsonld:', sorted(set(e for b in bs for e in re.findall(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', json.dumps(json.loads(b))))))"
# 3. llms.txt contact
curl -sL -A "$UA" https://geo-analyzer.com/llms.txt | grep -E '^[Ee]mail:'
```

If the three lists disagree on more than one email, the brand has an entity-clarity failure that crawlers and LLM evaluators will pick up — and the patch is usually a 1-file `lib/contact.ts` mirror of `lib/site-url.ts`.

## Cross-cutting recommendations for the daily OpenSEO skill

1. **Add a "bot-aware UA gate" to the workflow.** Before relying on `urllib` for any HTTP probe, do one `curl -sL -A '<real UA>' -o /dev/null -w '%{http_code}\n' <url>` to confirm 200. If curl gets 200 and urllib gets 403, switch the rest of the run to curl.
2. **Add a sitemap `<lastmod>` distribution check** as a standard probe alongside robots/sitemap/llms presence. One line: `python3 -c "import re,collections; t=open('/tmp/sm.xml').read(); lm=re.findall(r'<lastmod>([^<]+)</lastmod>', t); c=collections.Counter(lm); print('distinct=', len(c), 'top5=', c.most_common(5))"`. If `distinct_lastmod/url_count < 0.6` or any single timestamp covers >15% of URLs with a `T...Z` build format, flag the build-time-pinning smell.
3. **Add a contact-email diff probe** (visible / JSON-LD / llms.txt) as a standard AEO check. One PR, ~10 lines, catches the most embarrassing entity-clarity failure mode in the playbook.

## Other notes from this run

- `https://geo-analyzer.com/llms.txt` is the best `llms.txt` on the desk (137 priority + 13 comparison links with real descriptions). `llms-full.txt` is correctly 404 — do not add a stub.
- `WebSite.potentialAction.target.urlTemplate = "https://geo-analyzer.com/api/analyze?url={search_term_string}"` is a fabrication. Google deprecated `SearchAction` sitelinks in 2024; consider removing the block or wiring it to a real `/search?q=…` page.
- Home page renders one `<h1>` (`Is AI Recommending Your Website?`) split by an `<!-- -->` HTML comment around the `Your Website?` italic span. The audit script's `findall` regex counted it as 2 H1s; in the DOM there is exactly one. Keep it.
- Head is healthy: 23 metas, 10 OG, 4 Twitter, 3 JSON-LD on home, 7 on the priority blog, one canonical, viewport present. Far better shape than `weblydev.com` (last report).
- SSH to mini still unreachable (`maxiclaw.local` and `maxsmacmini.local` both fail DNS). Free static audit ran on the local clone + curl against the live site.
