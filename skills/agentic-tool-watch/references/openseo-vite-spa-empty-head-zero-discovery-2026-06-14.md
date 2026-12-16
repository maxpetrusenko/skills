# 2026-06-14 OpenSEO daily: raspisanie — Vite-SPA empty `<head>` + zero discovery assets (a new variant of AEO failure class 3)

Daily OpenSEO scan hit a **fourth AEO failure-class-3 variant** on the `raspisanie`
project (`~/Desktop/Projects/raspisanie/`, Vite + React + Express SPA deployed
to Vercel). The 2026-06-12 reference documented the Next.js variant
(`socialagent.com` / `social-agent.vercel.app`); today the same class appeared
on a **Vite SPA** — different source layout, different fix recipe, but
identical crawler-visible symptom (empty `<head>`, no discovery assets).

## Why this is a new variant, not a repeat

The 2026-06-12 class-3 reference describes a Next.js App Router failure: a
canonical Next.js page ships without metadata, and a separate Vercel alias
serves a Next.js `notFound` chrome-stamped 404 on every discovery path. The
fix recipe is `app/robots.ts` + `app/sitemap.ts` + `app/llms.txt/route.ts`
in the Next.js source.

`raspisanie` is a **Vite SPA**, not Next.js. There is no `app/` directory,
no `next.config.*`, no react-helmet, no chrome-stamped 404 to deal with.
The "no metadata" symptom is identical, but the cause is structural: the
**entire SEO/GEO surface is the static `client/index.html` head, copied
byte-for-byte to `dist/public/index.html` on build**. Today that head
contains:

- `<title>Расписание тренировок</title>` (generic Russian; the manifest has a
  more useful `description` but crawlers don't read the manifest)
- `theme-color`, `apple-mobile-web-app-capable`, 26-fonts preconnect
  stylesheet, `notranslate` — none of which tell crawlers or AI bots what
  the site is or who it's for
- **no `<meta name="description">`, no `<link rel="canonical">`, no
  `og:title/description/url/locale/site_name`, no `twitter:card/title/description`,
  no `<meta name="robots">`, no JSON-LD**
- `client/public/` has only `icon-192.svg`, `icon-512.svg`, `manifest.json`,
  `sw.js` — **zero `robots.txt`, zero `sitemap.xml`, zero `llms.txt`**
- `find dist -type f -name '*.txt'` returns 0 results
- `<body>` is `<div id="root"></div>` — the entire React UI renders
  client-side from `assets/index-DZYD1jBm.js`. Crawlers and AI bots see only
  the static `<head>` and a single empty `<div>`

The Vercel alias for this project is also a different failure from the
2026-06-12 chrome-stamp 404. Live probe of `https://raspisanie.vercel.app/`:

```
code=404 size=79 ctype=text/plain; charset=utf-8 path=/
code=404 size=79 ctype=text/plain; charset=utf-8 path=/robots.txt
code=404 size=79 ctype=text/plain; charset=utf-8 path=/sitemap.xml
code=404 size=79 ctype=text/plain; charset=utf-8 path=/llms.txt
code=404 size=79 ctype=text/plain; charset=utf-8 path=/favicon.ico
```

That's Vercel's **plain** 404 (79B, `text/plain`), not the 9.6KB Next.js
chrome-stamped 404 from 2026-06-10/11/12/13. The 404 size is the
**discriminator**: 79B `text/plain` = alias not bound at all, no foreign
product serving it. Confirmed by `.vercel/.env.production.local`:

```
VERCEL_URL=""
```

`VERCEL_URL=""` is the **smoking gun**: Vercel built the deployment but never
recorded a hostname, which means no alias was added to the project after
link. So the live canonical is unreachable. Same unreachable-canonical
problem as 2026-06-12 socialagent, but the Vercel alias is **empty**, not
**hijacked by an unrelated product** (which is the 2026-06-13 healthBuddy
class — different fix).

Probe of 7 more candidate aliases all returned `404 107B text/plain` (Vercel
"alias not found"):

```
raspisanie-kv.vercel.app                 → 404 107B
raspisanie-petrusenko.vercel.app         → 404 107B
raspisanie-petrusenkokv.vercel.app       → 404 107B
raspisanie-zeta.vercel.app               → 404 107B
raspisanie-gym.vercel.app                → 404 107B
training-raspisanie.vercel.app           → 404 107B
petrusenkokv-raspisanie.vercel.app       → 404 107B
```

For a Vercel project owned by a **personal team** (`team_WCfZS5EpcIX9vUScnLLWp4CN`
with no public org handle), the default alias is something like
`raspisanie-<team-slug>.vercel.app` or a hash — not guessable from the repo.

## Probe recipe (reuse for every Vite SPA in Max's portfolio)

1. **Static-`<head>` is the entire SEO surface** for a Vite SPA. The
   source `client/index.html` is the only place to put metadata, and Vite
   copies it byte-for-byte to `dist/public/index.html`. Always check
   both, and treat the static head as the canonical source.
2. **`client/public/` is the Vite equivalent of `public/` in Next.js** —
   Vite copies every file in it to `dist/public/` on build. So the
   `robots.txt` / `sitemap.xml` / `llms.txt` fix is to drop plain text
   files in `client/public/`; no plugin, no Vite config change, no
   runtime route handler.
3. **Vercel 404 size discriminator.** 79B `text/plain` = alias not bound
   (Vercel 404 plain). 2KB–50KB `text/html` = chrome-stamped 404 from
   Next.js `notFound` (see 2026-06-12 reference). 9.6KB-42KB `text/html`
   with `<title>` matching the live homepage = Vercel alias hijacked by
   an unrelated product (see 2026-06-13 healthBuddy reference). Always
   record `code=`, `size=`, and `ctype=` for every 404 probe.
4. **`VERCEL_URL=""` in `.vercel/.env.production.local`** is the durable
   signal that no alias is bound to a Vercel project. When this is
   empty, the canonical is unreachable until Max opens the Vercel
   dashboard and adds a domain or copies the auto-generated alias.
5. **Placeholder contact email leak.** `client/public/sw.js` and
   `.replit` `[userenv.shared]` both reference
   `mailto:admin@gym.local` — a placeholder. Don't ship `llms.txt`
   until the trainer's real email is substituted, or AI search engines
   will quote the placeholder. Cross-reference with
   the same address in any JSON-LD `contactPoint`/`email` and any
   future `llms.txt` `## Contact` block.

## Recommended fix (one PR, ~5 min, no plugin)

This is the highest-leverage AEO fix for any Vite/React SPA in Max's
portfolio. Reuse for `chatbox`, `manager`, `life-agent-os`,
`mission-control`, `medium-automation`, `oss` once those rotate in.

1. **`client/index.html` head** — add this block (between `<title>` and the
   apple-touch-icon link, or at the end of `<head>`):

   ```html
   <meta name="description" content="Расписание тренировок и онлайн-запись на занятия в зале: слоты, документы, карточки учеников, напоминания." />
   <link rel="canonical" href="https://<host>/" />
   <meta property="og:type" content="website" />
   <meta property="og:title" content="Расписание тренировок — онлайн-запись на занятия" />
   <meta property="og:description" content="Запись на слоты, карточки учеников, документы и согласия, push-напоминания." />
   <meta property="og:url" content="https://<host>/" />
   <meta property="og:locale" content="ru_RU" />
   <meta property="og:site_name" content="Расписание тренировок" />
   <meta name="twitter:card" content="summary" />
   <meta name="twitter:title" content="Расписание тренировок" />
   <meta name="twitter:description" content="Запись на слоты, карточки учеников, документы и согласия." />
   <meta name="robots" content="index, follow" />
   ```

   Replace `<host>` with the real Vercel deployment URL (open the Vercel
   dashboard for project `prj_84QeyvqdLOLbg2zVn7ZKvqlBpOvg` — the project
   was linked and built but the URL is `VERCEL_URL=""` today). Don't ship
   `og:url` to a host that doesn't serve the code; that's the
   2026-06-11 `smmagent.app` failure mode.

2. **`client/public/robots.txt`** (new file, Vite copies it
   automatically):

   ```
   User-agent: *
   Allow: /
   Sitemap: https://<host>/sitemap.xml
   ```

3. **`client/public/llms.txt`** (new file, optional but free AEO win):

   ```
   # Расписание тренировок
   ## Описание
   Веб-приложение для управления расписанием тренировок: запись на слоты, карточки учеников, документы и согласия, push-напоминания. Целевая аудитория — тренер и ученики одного зала.
   ## Маршруты
   - / — расписание (день/неделя/месяц) и запись
   ## Стек
   Vite + React 18 (wouter), Express + Drizzle ORM + PostgreSQL, Vercel deployment.
   ## Контакт
   <mailto:real-trainer@example.com>  (replace admin@gym.local with the trainer's real address before publishing)
   ```

`vercel.json` already rewrites `/api/* → /api/index` and sets
`Cache-Control: no-cache, no-store, must-revalidate` on `/` and
`/index.html`, so the next deploy shows the new metadata instantly. No Vite
config change, no React refactor, no new dependency.

## Mini SSH unreachable — durable state shape

The Mac mini SSH returned `Could not resolve hostname` across **four**
hostnames (`.local`, `.lan`, `.home`, bare `maxsmacmini`) — same as the
2026-06-12 run and the 14 days before that. Per the procedure, fall back
to local clone + public HTTP probes and write the failure into
`~/.hermes/state/openseo-daily/state.json` under `remote_ok: false` and a
clear `remote_error` string. Do not silently retry or use a different
user — the failure is the durable signal that the orchestrator-to-mini
lane is broken and a daytime user is needed to fix networking (or provide
a static IP / Tailscale hostname). The next session reads `remote_ok`
from state and decides whether to fall back automatically again.

## AEO failure class taxonomy (updated working list)

Four classes of AEO failure observed in 10 days of daily scans. Add to
this list when a new one appears so the next session can spot it from a
single sentence:

1. **Sitemap `<lastmod>` build-time pinning + multi-source email split**
   (2026-06-10, `geo-analyzer.com`). Tells: 15 colliding timestamps in
   `<lastmod>`, `support@` in body differs from `llms.txt` `## Contact`
   and from JSON-LD. Fix: drop the `T00:00:00.000Z` round-trip, expose
   real per-page `publishedAt`, and add a `llms.txt`.
2. **Root-layout hardcoded brand / cross-domain `og:url` hijack**
   (2026-06-11, `social.maxpetrusenko.com`/`smmagent.app`, and
   2026-06-13 `careparse.com`/`healthclaw.vercel.app`). Tells: visible
   body says brand A, `<meta property="og:url">` says brand B's host,
   `<meta property="og:site_name">` says brand B. Fix: host-aware
   `metadataBase` in root layout.
3. **Canonical-domain zero-discovery-assets** (2026-06-12
   `socialagent.com` / `social-agent.vercel.app`; 2026-06-14
   `raspisanie`).
   - **Next.js variant (2026-06-12):** 200 page with empty `<head>`,
     discovery paths return Next.js `notFound` rendered with the
     layout's full chrome (2KB–50KB `text/html` with `<title>` matching
     the live homepage). Fix: `app/robots.ts` + `app/sitemap.ts` +
     `app/llms.txt/route.ts` + flip `og:url` to the host you actually
     ship.
   - **Vite-SPA variant (2026-06-14, this reference):** static
     `client/index.html` (copied byte-for-byte to `dist/public/index.html`
     on build) has empty `<head>`; `client/public/` has zero discovery
     assets. Vercel alias is **not bound** (`VERCEL_URL=""` in
     `.vercel/.env.production.local`; probe shows `404 79B text/plain`,
     not the chrome-stamped 404). Fix: edit `client/index.html` static
     head, drop plain text files in `client/public/`; no plugin, no
     React refactor. The discriminator between the two variants is the
     404 size on the Vercel alias (79B plain = alias not bound; 2KB–50KB
     HTML with chrome = Next.js `notFound`).
4. **Vercel alias hijacked by an unrelated product** (2026-06-13,
   `healthclaw.vercel.app` → `careparse.com` / `peptide-stack`).
   Tells: 200/42KB page on the alias with `<title>` for product B, the
   README-alternate Railway target is `Application not found` JSON, the
   alias is byte-equivalent to product B's real canonical (size match).
   Fix: re-claim the Vercel alias or attach a custom domain, restore
   the Railway/Vercel target, and ship discovery assets on the real
   canonical.
