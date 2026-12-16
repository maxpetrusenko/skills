# GEO-Analyzer stale Netlify Durable cache (AEO failure class 7)

**Field-tested 2026-06-19 on `https://geo-analyzer.com/` (Next.js 14 App Router / Tailwind / Supabase / Netlify).**

## The finding

The live site was **frozen at the 2026-04-22 Netlify deploy** for 57.7 days. The repo had commits as recent as 38 days ago (last commit `2026-05-12 e6de4fd chore: preserve local signin and main guard`), and at least five commits between the deploy and the latest commit had not reached the live site — including `8a1241b fix: unify site URLs and restore sitemap coverage` and `da12cf8 feat: add 7 PAA blog articles with hero images and GEO-optimized content`, both of which were un-shipped.

This is the seventh AEO failure class. Distinct from class 1 (sitemap `<lastmod>` build-clock pin) because the cause is the deploy-cache, not the code. Distinct from class 3 (empty `<head>` + chrome-stamped 404) because every URL returns 200 with the production layout intact. The signal lives in the **response headers**, not the response body.

## Canonical probe recipe

```bash
UA='Mozilla/5.0 (compatible; HermesOpenSEODaily/1.0; +read-only audit)'
HOST=geo-analyzer.com
for path in / /sitemap.xml /llms.txt /robots.txt /llms-full.txt; do
  echo "=== $path ==="
  curl -sI -A "$UA" --max-time 12 "https://$HOST$path" | \
    grep -iE '^(HTTP/|age|cache-status|cache-control|x-nextjs-date|date|content-type):'
  echo
done
echo "=== repo ==="
git -C ~/Desktop/Projects/GEO-Analyzer log -1 --format='%ct %ci %s'
```

## What the headers actually said (2026-06-19 13:21 UTC)

| Path | `age:` | `cache-status:` | `x-nextjs-date:` | `content-type:` |
|---|---|---|---|---|
| `/robots.txt` | `4994954` (57.7 d) | `Netlify Edge; hit` | (Next.js page-router header only on dynamic pages) | `text/plain` |
| `/sitemap.xml` | `4993853` (57.7 d) | `Netlify Durable; hit; ttl=26542146` | `Thu, 11 Jun 2026 10:13:06 GMT` | `application/xml` |
| `/llms.txt` | `4994953` (57.7 d) | `Netlify Durable; hit` | — | `text/plain; charset=utf-8` |
| `/llms-full.txt` | (404 chrome-stamp) | — | — | `text/html; charset=utf-8` (20091 B) |

`ttl=26542146` seconds = **307 days**. That is Netlify's `Durable` cache TTL for the build artifact. Until the next `netlify deploy --prod` runs, every route keeps serving the 2026-04-22 build no matter how the repo changes.

## Diagnostic cross-checks

1. **`age: 4994954` on three independent routes (sitemap, llms, robots)**. If only one route were stale, it would be a per-route caching issue. Three routes with the same `age` value (within seconds of each other) means the *underlying build* is stale, not any individual response.
2. **`cache-status: Netlify Durable; hit; ttl=26542146`**. Netlify Durable is a build-level cache, not an edge cache. Edge hits would say `Netlify Edge; hit` without the `ttl`. Durable cache invalidates only on a new build, a manual purge, or TTL expiry (307 d).
3. **`x-nextjs-date: Thu, 11 Jun 2026 10:13:06 GMT`**. This is the Next.js page-router header — not the build time of static assets. It tells you when the *page* was last rendered server-side, which is the build time for ISR/SSG routes. 8 days before the audit = the build has been re-rendered at least once since 2026-04-22, but the static asset cache has not been refreshed.
4. **`git log -1: 2026-05-12 12:48:16 -0400 e6de4fd chore: preserve local signin and main guard`** (38 d ago). The repo has moved forward; the deploy has not. The 19-day gap between the live build (2026-04-22) and the latest repo commit (2026-05-12) is un-shipped work.

## Why this matters for AEO audits

Three reasons this class is its own thing, not a sub-symptom of class 1:

1. **Code-shape vs deploy-cache distinction.** Class 1's `staticPages.map(() => ({ lastModified: new Date() }))` is a real code defect: the sitemap is regenerated with the same build time on every deploy. Patching the code rebuilds the sitemap with a fresh build time. Class 7 has no code defect — the deploy hook simply stopped firing. Patching the code does nothing.
2. **The probe recipe is response-headers-first, not URL-content-first.** Class 1 surfaces as `22/135 URLs at one timestamp` in the sitemap body. Class 7 surfaces as `age: 4994954` on every cached route. If the audit only reads the body, class 7 looks like class 1 (same build-time pin in the sitemap). The header probe is what disambiguates.
3. **The fix recipe is `netlify deploy --prod`, not a file edit.** When the audit recommends a 4-file contact-split edit to `components/Footer.tsx`, `lib/schema-data.ts`, `app/contact/page.tsx`, and `app/llms.txt/route.ts`, the edit is correct — but without a redeploy it lands in `main` and the live site is unchanged. The umbrella fix is the redeploy; the file edits are the sub-fix that ships in the same PR.

## The umbrella fix (1 command, ~5 min)

```bash
cd ~/Desktop/Projects/GEO-Analyzer
netlify status                                              # confirm deploy hook is healthy
netlify build && netlify deploy --prod                      # flush Durable cache, ship current main
```

`netlify build && netlify deploy --prod` is preferred over `netlify deploy --dir=.next` because the build step also re-emits the sitemap and llms.txt routes with fresh module-load timestamps, immediately closing the class-1 sub-symptom as well.

If `netlify status` shows the deploy hook is broken, the next step is the Netlify dashboard → Site settings → Build & deploy → Continuous deployment, re-link the GitHub repo, and re-deploy. This is a user-attended action — do not silently retry on a different hostname.

## The sub-fix (4 files, ships in the same PR as the redeploy)

Once the redeploy is wired, the contact-split edit closes the class-1 sub-symptom too. Single source of truth at `lib/contact.ts` (new file):

```ts
export const SUPPORT_EMAIL = "[REDACTED EMAIL]"; // one canonical address
```

Then swap literals in:

- `components/Footer.tsx:59` — `mailto:[REDACTED EMAIL]` → `` `mailto:${SUPPORT_EMAIL}` ``
- `lib/schema-data.ts:19` — `"[REDACTED EMAIL]"` → `` `${SUPPORT_EMAIL}` ``
- `app/contact/page.tsx:61, 156, 170` — both `[REDACTED EMAIL]` and `[REDACTED EMAIL]` literals → `${SUPPORT_EMAIL}`
- `app/llms.txt/route.ts` — the live 20663-byte `/llms.txt` body that ends with `Email: [REDACTED EMAIL]` → `${SUPPORT_EMAIL}`
- `app/privacy/page.tsx:204, 263` and `app/terms/page.tsx:251` — the `[REDACTED EMAIL]` literals → `${SUPPORT_EMAIL}`

## Verification recipe (after the redeploy)

Re-run the canonical probe; expect all three rows to show single-digit seconds, not 5,000,000:

```bash
UA='Mozilla/5.0 (compatible; HermesOpenSEODaily/1.0; +read-only audit)'
HOST=geo-analyzer.com
for path in /sitemap.xml /llms.txt /robots.txt; do
  age=$(curl -sI -A "$UA" --max-time 12 "https://$HOST$path" | awk '/^age:/ {print $2}' | tr -d '\r')
  echo "$path age=$age"
done
```

Pass: all three ages are < 3600 seconds. Fail: any age is still in the millions — the Durable cache was not flushed; check `netlify deploy --prod` output for warnings, re-run with `--build` flag, or check the Netlify dashboard for a stuck deploy.

## Reuse recipe for the next audit

Apply the class-7 header probe on every Netlify / Vercel / Cloudflare Pages deployment. The probe is ~6 lines and runs in < 30 seconds against a single host. If `age >> git_last_commit_age` (rule of thumb: `age` more than 24× larger than the seconds-since-`git log -1`), the umbrella fix is a redeploy — not a metadata edit, not a sitemap rewrite, not a llms.txt rewrite. State this in the report before recommending any file-level fix, because the file-level fixes are useless until the deploy hook re-fires.

## Related session evidence

- `references/openseo-stale-deployment-url-fallback-2026-05-22.md` — daily OpenSEO fallback for a Railway URL that 404ed while the README advertised it as live. Class-7 adjacent (stale deploy, different platform), but the signal there was the HTTP body (404) not the headers.
- `references/openseo-geo-analyzer-entity-clarity-sitemap-build-pin-2026-06-10.md` — the 2026-06-10 audit that first flagged the contact split and the sitemap pin. Both findings remain true today, but the root cause is now class 7 (deploy cache), not class 1 (code shape) — the same `2026-04-22T18:10:04.816Z` timestamp has been in the sitemap for 57 days because the build has not been re-run.
- `references/openseo-canonical-domain-zero-discovery-assets-2026-06-12.md` — class-3 family root cause. Class 7 is the inverse failure: every URL returns 200 with a valid body, but the body is the wrong body (an old build's body).
- `~/.hermes/state/openseo-daily/reports/2026-06-19.md` — the daily audit that produced this evidence.
