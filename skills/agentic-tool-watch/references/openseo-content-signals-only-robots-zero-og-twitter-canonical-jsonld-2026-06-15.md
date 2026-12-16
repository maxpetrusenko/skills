# Daily OpenSEO — Class 5 AEO failure: Content-Signals-only robots + zero OG/Twitter/canonical/JSON-LD across multi-route Next.js App Router

Field-tested 2026-06-15 on `<old-studio-host>` (tantraStudio, Next.js 15 App Router, 19 route directories, 6 public). The root `app/layout.tsx` ships a `metadata` export with **only** `title`, `description`, and `icons` — no `metadataBase`, no `openGraph`, no `twitter`, no `alternates.canonical`, no `robots`, no JSON-LD. Every public route inherits the same barren metadata, so all five AEO surfaces (canonical, OG, Twitter, JSON-LD, contact-email) are zero on every page. The cherry on top: `/robots.txt` is a 1.2KB Vercel "AI Content Signals" file with no `User-agent:` directive, so standard crawlers (Googlebot, Bingbot, DuckDuckBot) treat it as malformed and fall back to "Allow everything".

## AEO failure-class taxonomy (5 classes as of 2026-06-15)

1. **Sitemap `<lastmod>` build-time pinning + contact-email split** (2026-06-10, geo-analyzer.com). Probe recipe in `references/openseo-geo-analyzer-entity-clarity-sitemap-build-pin-2026-06-10.md`.
2. **Root-layout `og:url` / `og:site_name` / `applicationName` hardcoded to a sibling brand** (2026-06-11, social-poster multi-domain). Probe recipe in `references/openseo-social-poster-multidomain-metadata-hijack-2026-06-11.md`.
3. **Empty `<head>` + chrome-stamped 404 (Next.js notFound)** (2026-06-12, socialagent.com) — and the **Vite-SPA variant** (2026-06-14, raspisanie, `404 79B text/plain` discriminator). Probe recipes in `references/openseo-canonical-domain-zero-discovery-assets-2026-06-12.md` and `references/openseo-vite-spa-empty-head-zero-discovery-2026-06-14.md`.
4. **Vercel alias hijacked by an unrelated product** (2026-06-13, healthclaw.vercel.app → careparse.com). 5-probe diagnostic in `references/openseo-vercel-alias-hijacked-by-unrelated-product-2026-06-13.md`.
5. **Content-Signals-only robots + zero OG/Twitter/canonical/JSON-LD across multi-route Next.js App Router** (2026-06-15, <old-studio-host>). This reference.

## How to recognize class 5 (probes that fire in 1–2 minutes)

1. **Robots: Content-Signals vs standard** — `curl -sL -A '<real UA>' <host>/robots.txt`. If the file **starts with `# As a condition of accessing this website, you agree to abide by the following content signals:`** and has **no `User-agent:` line anywhere**, it is a Vercel/Cloudflare/Netlify project-level "AI Content Signals" file. Standard crawlers fall through to "allow everything"; the Content-Signals spec is honored only by AI scrapers that implement it. The fix is to override with `app/robots.ts` returning `{ rules: { userAgent: "*", allow: "/" }, sitemap: "..." }`. (Note: GET works, HEAD returns 404 on Vercel's edge cache for project-level robots — a quirk, not a bug.)
2. **Metadata gap** — on the live homepage, look for all of `rel="canonical"`, `og:url`, `og:title`, `og:description`, `og:image`, `og:site_name`, `twitter:card`, `twitter:title`, `twitter:description`, `application/ld+json`, `<meta name="robots">`. If **all 10 are absent** and the page is Next.js App Router with `app/layout.tsx`, you are looking at class 5. The root layout is the only metadata source — `grep -rE "export const metadata" app/` should return at most the root layout, and that layout's `metadata =` should have no `openGraph`/`twitter`/`alternates`/`metadataBase` keys.
3. **Per-route inheritance** — hit two more public routes (e.g. `/book` and `/invite` on tantraStudio). If they show the same `<title>` and `<meta name="description">` as the homepage and **still** lack OG/Twitter/canonical/JSON-LD, you've confirmed that the root layout is the only metadata source and the fix is one file.
4. **Repo verification** — `cat <repo>/app/layout.tsx | head -50`. Look for `metadataBase:`, `openGraph:`, `twitter:`, `alternates:`, `robots:` inside the `metadata = {...}` object. If those keys are absent, the next.js framework will ship zero of those tags on **every** page that uses the root layout.
5. **Why this matters** — without OG/Twitter, social link previews (LinkedIn, Slack, iMessage, WhatsApp, X) are blank. Without canonical, Google picks one URL out of N for the brand query and shares duplicate-equity. Without JSON-LD, AI search engines (ChatGPT browse, Claude, Perplexity, Google AI Overviews) cannot verify the brand's `SoftwareApplication` / `Organization` / `LocalBusiness` identity. The `ai-input: no` directive in the Content-Signals robots file then locks the site out of the RAG ingestion path that the crawlers would otherwise use.

## The 25-line fix (root layout, one PR)

```ts
// app/layout.tsx
import type { Metadata } from "next";

export const metadata: Metadata = {
  metadataBase: new URL("https://<canonical-host>"),
  title: { default: "<Brand>", template: "%s · <Brand>" },
  description: "<one-sentence value prop, 140-160 chars>",
  alternates: { canonical: "/" },
  openGraph: {
    type: "website",
    locale: "en_US",
    url: "https://<canonical-host>",
    siteName: "<Brand>",
    title: "<Brand>",
    description: "<same description>",
  },
  twitter: {
    card: "summary_large_image",
    title: "<Brand>",
    description: "<same description>",
  },
  robots: { index: true, follow: true },
  icons: { icon: "/favicon.svg", apple: "/apple-touch-icon.svg" },
};
```

Then per-page `metadata = { ... }` for public indexable surfaces (e.g. `/book`) and per-page `metadata = { robots: { index: false, follow: true } }` for tokenized links (e.g. `/invite`). The `og:image` is the only thing that needs a real asset — the Vercel default for missing `og:image` is the favicon, which is fine for a 5-min PR.

## Companion fixes (separate PRs, not blocking the metadata one)

1. **`app/sitemap.ts`** — `export default function sitemap()` returning `[{ url, lastModified, changeFrequency, priority }, ...]` for the public routes. Replaces the chrome-stamped 404 at `/sitemap.xml` with a real XML response.
2. **`app/robots.ts`** — `export default function robots()` returning `{ rules: { userAgent: "*", allow: "/" }, sitemap: "https://<host>/sitemap.xml" }`. **Replaces the Vercel Content-Signals-only file with a real `User-agent: *` + `Sitemap:` file.** The Content-Signals spec is additive; `User-agent: * / Allow: /` does not conflict with the `search: yes / ai-input: no / ai-train: no` declarations, but the file with `User-agent:` is what makes Google/Bing/yandex/Sogou/Applebot parse it as valid.
3. **`app/llms.txt/route.ts`** — short markdown AEO summary, real `## Contact` block. Decide if the project wants a public directory (then include a real contact) or auth-gated (then `Disallow: /auth/callback, /invite` in `robots.ts` and a one-liner in `llms.txt`).
4. **Per-route noindex for auth-gated catch-alls** — when `proxy.ts` matcher includes a catch-all that renders the `notFound` chrome (e.g. `/sitemap.xml` matching the `isAdminPath` list), add `<meta name="robots" content="noindex, nofollow">` at the layout level for those routes, or use the framework's `notFound()` and a `not-found.tsx` that includes the noindex meta.

## Mini SSH reachability — `maxiclaw` plain hostname (resolves 2026-06-15)

Prior daily runs (2026-06-12, 06-13, 06-14) all recorded `ssh maxsmacmini@maxiclaw.{local,lan,home}` and bare `maxiclaw` as **NXDOMAIN** ("Could not resolve hostname"). The 2026-06-15 run discovered that **plain `maxiclaw` (no suffix)** actually works:

```bash
$ for host in maxiclaw.local maxiclaw.lan maxiclaw maxsmacmini.local maxsmacmini; do
    echo -n "$host: "
    timeout 4 ssh -o BatchMode=yes -o ConnectTimeout=3 maxsmacmini@$host 'echo ok' 2>&1 | head -1
  done
maxiclaw.local:   ssh: Could not resolve hostname maxiclaw.local
maxiclaw.lan:     ssh: Could not resolve hostname maxiclaw.lan
maxiclaw:         ok
maxsmacmini.local: ssh: Could not resolve hostname maxsmacmini.local
maxsmacmini:      ssh: Could not resolve hostname maxsmacmini
```

**Default for any next cron that wants to use the mini:** try `ssh maxsmacmini@maxiclaw` (plain hostname, no suffix) first. If the previous `state.json` recorded NXDOMAIN, the prior state is stale — DNS on Max's LAN has changed and the bare hostname now resolves. Update `state.remote_ok = true` and `state.remote_error = ""` when the plain hostname works; do not let the stale `.local`/`.lan`/`.home` chain from earlier runs block the next probe. This is also the first successful mini reach in the recent run history — tantraStudio lives only on the orchestrator's `~/Desktop/Projects/`, not on the mini, so all repo evidence came from the local clone and the live Vercel deployment via `curl`.

## Per-day evidence that defined class 5 (2026-06-15)

- `app/layout.tsx` (35 lines, only metadata is `title` + `description` + `icons`)
- `/robots.txt` 1.2KB GET 200 / HEAD 404, starts with `# As a condition of accessing this website, you agree to abide by the following content signals:`, no `User-agent:` line, no `Sitemap:` directive
- `/sitemap.xml`, `/llms.txt`, `/llms-full.txt`, `/manifest.json` all 404 with Next.js notFound chrome (9-10KB HTML, `<meta name="robots" content="noindex">` — better than 2026-06-12 socialagent because at least Google respects the noindex)
- `/book` and `/invite` 200 with H1 but zero OG/Twitter/canonical/JSON-LD
- Zero visible-body emails anywhere (inverse of the 2026-06-12/06-14 placeholder leaks; the **good** pattern, but means AI crawlers that cross-reference a real contact for entity clarity will return "no entity")
- `proxy.ts` matcher excludes `/sitemap.xml`, so the 404 is the framework default notFound, not an auth-gate redirect
- `.env.example` already declares `APP_URL=https://<old-studio-host>` but the layout doesn't use it for `metadataBase` — the canonical path/OG image URL is unresolved when the layout ships

## One-line summary for the next run

A Vite-SPA / Next.js App Router project whose only `metadata` export ships `title + description + icons`, and whose `/robots.txt` is the Vercel Content-Signals template, is invisible to social link previews, weak on canonical disambiguation, and locked out of the AI RAG ingestion path — fixable in one PR to `app/layout.tsx`.
