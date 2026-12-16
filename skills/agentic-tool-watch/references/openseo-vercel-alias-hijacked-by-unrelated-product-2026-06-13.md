# OpenSEO daily scan — 4th AEO failure class: Vercel alias hijacked by an unrelated product

Companion to `references/openseo-canonical-domain-zero-discovery-assets-2026-06-12.md` (3rd class) and `references/openseo-social-poster-multidomain-metadata-hijack-2026-06-11.md` (2nd class).

## Symptom

A project's README or `package.json` advertises a `*.vercel.app` URL as the public surface (or a custom domain that resolves to a `vercel.app` alias). When probed:

- The Vercel alias returns 200 with a **completely unrelated product's content** — different brand, different `og:url`, different `ld+json` SoftwareApplication, different `/llms.txt` body, often no canonical link, no body mention of the expected project, no contact email.
- Byte-for-byte the alias is identical to some other `*.com` / `*.app` domain that is the *real* canonical of the new resident. The "200/42658B on both, body match" comparison is the identity proof.
- The original target (e.g. a Railway URL still in the README) is also dead — every path 404s with a JSON `Application not found` envelope.

## Why it happens

Vercel aliases (`<project-name>.vercel.app`) are claimed by whoever deploys first under that project name. If a team:

- Deletes a Vercel project without removing the alias, the alias goes back into Vercel's free pool and the next person to create a project with that name (or claim the alias) gets it.
- Transfers a project to a new team/org, the alias may detach and be re-claimable.
- Uses a project name that another Vercel user has been quietly squatting for staging tests, that other user's deploy wins once your project's deploy is gone.

Crawlers and AI bots that resolve the alias see whatever Vercel is currently serving, which is now the wrong brand entirely. The wrong brand ships `og:url` pointing at its *real* canonical (some other domain), so the brand-fragmentation failure is reinforced on every fetch.

## 2026-06-13 evidence (healthBuddy / healthClaw)

| Path | healthclaw.vercel.app (advertised) | visual-health-monitor-production.up.railway.app (README) | careparse.com (current resident) |
|---|---|---|---|
| `/` | 200 / 42658B, `<title>peptide-stack — the fastest legal path to GLP-1s…</title>`, `og:url=https://careparse.com`, 1 ld+json for SoftwareApplication "peptide-stack", no canonical, no healthClaw mention, no contact email | 404 JSON `Application not found` | 200 / 42658B (byte-identical to the Vercel alias — identity match) |
| `/llms.txt` | 200 / 3065B, body advertises peptide-stack / careparse.com | 404 JSON | 200 / 3065B (identical to the Vercel-alias body) |
| `/robots.txt` | 404 | 404 | n/a |
| `/sitemap.xml` | 404 | 404 | n/a |

Repo signals that this is real (not just a stale deploy):

- `/Users/maxpetrusenko/Desktop/Projects/HealthBuddy/package.json` → `name: "healthclaw"`, Next 15.5.15, App Router
- `/Users/maxpetrusenko/Desktop/Projects/HealthBuddy/README.md` → live url advertised as the Railway URL (now dead)
- `/Users/maxpetrusenko/Desktop/Projects/HealthBuddy/vercel.json` → 4 crons (workers/extract, workers/shadow, workers/drift, workers/alert) — so a Vercel project *did* exist at some point
- `/Users/maxpetrusenko/Desktop/Projects/HealthBuddy/app/layout.tsx` → `title: "healthClaw"`, `description: "Agent-led longitudinal visual health monitoring for providers"`, but no `metadataBase`, no `og:url`, no canonical, no `robots` meta
- `/Users/maxpetrusenko/Desktop/Projects/HealthBuddy/docs/architecture.md` ADR-006: *"Vercel deployment (staging only)"* — Vercel was always staging; production target was Railway (now dead)
- Git remote: `https://github.com/balance-vision/visual-health-monitor.git` (org=`balance-vision`, not `maxpetrusenko` — client/team-owned)
- `.env.example` placeholder signals: `RESEND_FROM=onboarding@healthclaw.example.com`, `NEXT_PUBLIC_HEALTHKIN_TELEGRAM_BOT_URL=https://t.me/HealthKinBot` (the Telegram bot name is from a parallel/older brand)

## 2nd occurrence: 2026-06-11 social-poster

Different product, same fingerprint. See `references/openseo-social-poster-multidomain-metadata-hijack-2026-06-11.md` for the full case. Pattern: the inferred Vercel URL was hijacked by an unrelated product (CareParse / peptide-stack) at the same time social-poster's own deployment went stale. So this isn't a one-off — it's a class.

## Default probes for any audited site (extend the existing empty-`<head>` + Vercel chrome-stamp probe pair)

1. **Expected-vs-actual `<title>` substring match.** Read the `<title>` from the advertised URL. Grep for one distinctive substring from the project's `package.json` `name` or the README's product description. No match → assume hijack or stale.
2. **Byte-match the alias against candidate real canonicals.** When the advertised URL is `*.vercel.app`, also probe the most likely real canonicals (`<product>.com`, `<product>.app`, `<product>.io`, `<product>.dev`, the parent org's domain). If `<advertised>.vercel.app` returns the same `size_download` and same `etag` as a non-Vercel host, you've found the resident.
3. **Check `og:url` direction.** The hijacker's `og:url` points at *their* canonical, not at the project under audit. If `og:url` resolves to a domain the project README doesn't mention, you have a hijack.
4. **Check `ld+json` SoftwareApplication `name`.** The hijacker ships a real `SoftwareApplication` schema block with their own brand. A `<title>` mismatch combined with a present `ld+json` block for a different product is a definitive hijack.
5. **README-advertised alternate target is also dead.** Both 2026-06-11 and 2026-06-13 cases had the README pointing at a Railway URL that returned 404 JSON. Don't accept "well, the Vercel alias is wrong but the Railway URL works" — probe both. If both are dead, the project has *no* public surface.

## Default fix shape (NOT runnable from cron — daytime ask)

1. Re-claim or re-create the Vercel project. If the original `<name>.vercel.app` alias is Vercel-locked, deploy under a fresh alias (`<name>-app.vercel.app`) and migrate DNS to a custom domain Max actually owns (the parked `.com`/`.io`/`.app`).
2. Restore or migrate the alternate target (Railway in both 2026-06-11 and 2026-06-13 cases). Either restore the service or cut over to the new Vercel target.
3. Once a live URL exists, ship discovery assets: `app/robots.ts` + `app/sitemap.ts` + `app/llms.txt/route.ts`.
4. Then add `metadataBase`, `alternates.canonical`, `openGraph.url`, and `robots` to `app/layout.tsx` (or the page-level `metadata`/`generateMetadata`).
5. Reconcile placeholder-domain signals in `.env.example` (the `.example.com` and `HealthKinBot` signals in 2026-06-13 are template-default smells — a different brand name is being referenced in env config that should be either committed-to or removed).

## Working AEO-failure-class taxonomy (4 classes as of 2026-06-13)

1. **Sitemap `<lastmod>` build-pin + email split** — see `references/openseo-geo-analyzer-entity-clarity-sitemap-build-pin-2026-06-10.md`. Multiple timestamps collide because a build-clock time is stamped; visible-body, JSON-LD, and `/llms.txt` disagree on the support email.
2. **Root-layout `og:url` hijack** — see `references/openseo-social-poster-multidomain-metadata-hijack-2026-06-11.md`. A multi-brand Next.js app's root `layout.tsx` hardcodes `metadataBase` and `applicationName` to one public brand while the visible body uses a different host-aware brand; the live app domain ships the wrong `og:url` and `og:site_name` to AI crawlers.
3. **Empty-`<head>` + chrome-stamp 404** — see `references/openseo-canonical-domain-zero-discovery-assets-2026-06-12.md`. Canonical domain has no `<title>` / no `<meta description>` / no `og:*` / no canonical / 0 `ld+json` blocks; Vercel alias stamps its `notFound` page with the full production chrome on every 404 path.
4. **Vercel alias hijacked by an unrelated product** (this reference). The `*.vercel.app` URL advertised in the README is now serving a completely different product; the real canonical has moved elsewhere; the alternate target (Railway) is also dead; the brand has no working public surface.

Add to this list when a new class appears. The taxonomy's purpose is to bias fix recommendations toward the *highest-leverage* class for the audited site — 2 of the 4 classes (3 and 4) require infrastructure work that no static asset change can substitute for.

## Field-test checklist for the next occurrence

When the empty-`<head>` probe or the Vercel chrome-stamp discriminator fires on a `*.vercel.app` URL:

- [ ] Probe the README-advertised alternate target (Railway / Fly / Netlify) — does it 404?
- [ ] Grep the homepage `<title>` for an exact substring from `package.json` `name` or the README's product description.
- [ ] Compare `size_download` of the Vercel alias against candidate real canonicals (`<product>.com`, `<product>.io`, `<product>.app`).
- [ ] Read `og:url` and check whether it points at a domain the project README mentions.
- [ ] Check `ld+json` blocks for a `SoftwareApplication` whose `name` matches the `<title>` (vs. matches the project under audit).
- [ ] If all five fire → class 4. Don't recommend `app/robots.ts` etc. — recommend re-claiming the Vercel alias or attaching a custom domain.
