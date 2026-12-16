# openseo-class3-github-pages-vanilla-static-variant-2026-06-23

Daily OpenSEO fallback example for **vanilla static HTML on GitHub Pages** (`particle-crate`, maxpetrusenko.github.io/particle-crate/). The third sub-variant of AEO failure class 3 — joining 2026-06-12 (Next.js chrome-stamp leak on Vercel), 2026-06-14 (Vite SPA, alias not bound on Vercel), 2026-06-16 (cleanest Next.js exemplar on Vercel), and 2026-06-21 (Next.js + Content-Signals-only robots on Vercel).

## What was wrong

`https://maxpetrusenko.github.io/particle-crate/` returns **200, 1932B, byte-identical to the repo's `index.html`**, with only `<title>Particle Crate</title>` and a `<link rel="icon">`. Zero `<meta description>`, zero `og:*`, zero `twitter:*`, zero `rel="canonical"`, zero `application/ld+json`. The repo has **zero** `robots.txt`, `sitemap.xml`, `llms.txt`, or `manifest.json` at root or anywhere in the tree (verified with `search_files` against `robots|sitemap|llms` pattern → 0 hits).

The five discovery paths:

| Path | Code | Size | Body |
|---|---|---|---|
| `/` | 200 | 1932B | live home, `Particle Crate` title only |
| `/robots.txt` | 404 | 9379B | GitHub generic 404 |
| `/sitemap.xml` | 404 | 9379B | GitHub generic 404 |
| `/llms.txt` | 404 | 9379B | GitHub generic 404 |
| `/llms-full.txt` | 404 | 9379B | GitHub generic 404 |
| `/manifest.json` | 404 | 9379B | GitHub generic 404 |

The 404 `<title>` is `Page not found · GitHub Pages` — **distinct** from the live-home `<title>Particle Crate</title>`. Per the 06-20 three-bucket discriminator table, this is the **safe** 404 bucket: GitHub Pages' generic chrome does NOT carry production metadata onto 404s. No chrome-stamp leak. No `404.html` override needed.

## Why this is a class-3 sub-variant (not a new class)

The diagnostic surface matches every other class-3 finding: zero `og:*`, zero `twitter:*`, zero canonical, zero `ld+json`, all discovery paths 404. The discriminator between sub-variants is **what 404 looks like** and **how the live page is built**:

| Sub-variant | Date | Example | Live page | 404 chrome | Fix recipe |
|---|---|---|---|---|---|
| Next.js chrome-stamp leak | 2026-06-12 | `social-agent.vercel.app` | Next.js App Router | Chrome-stamped 404 with **production `<title>` and `og:url`** (class-3 leak) | Add `app/robots.ts` + `app/sitemap.ts` + `app/llms.txt/route.ts`; per-page `metadata`; `notFound()` overrides in `app/not-found.tsx` |
| Vite SPA, alias not bound | 2026-06-14 | `raspisanie.vercel.app` | Vite SPA (Razzle) | 79B plain `NOT_FOUND` (alias not bound) | 13-line meta block in `client/index.html` + `robots.txt`/`sitemap.xml`/`llms.txt` in `client/public/` |
| Cleanest Next.js exemplar | 2026-06-16 | `ttb-vision.vercel.app` | Next.js App Router | Chrome-stamped 404 (carries production `<title>` + description) | Six-file PR: layout metadata + per-page metadata on `/submit` `/batch` `/queue` `/queue/[id]` + `app/robots.ts` + `app/sitemap.ts` + `app/llms.txt/route.ts` + `public/og-image.png` |
| Next.js + Content-Signals-only robots | 2026-06-21 | `<old-studio-host>` | Next.js + middleware-served robots.txt | 200 Content-Signals-only body, no `User-agent:` | Overwrite Content-Signals with `app/robots.ts` returning `MetadataRoute.Robots` |
| **GitHub-Pages vanilla static** | **2026-06-23** | **`maxpetrusenko.github.io/particle-crate/`** | **Vanilla static `index.html` (no build)** | **GitHub generic 404** (`<title>Page not found · GitHub Pages</title>`) | **4-file edit: `index.html` `<head>` block + `robots.txt` + `sitemap.xml` + `llms.txt` at repo root. No plugin, no build step, no route handlers.** |

The GitHub-Pages variant is the **simplest** of the family because there is no build pipeline to thread, no `dist/` postprocess, no `proxy.ts` middleware, no Next.js `app/` tree. GitHub Pages serves `index.html` and any plain-text file at the repo root as-is.

## Probe recipe

Standard canonical GET probe (per the 06-20 rule "always probe with GET, not HEAD on Vercel + Next.js" — same rule applies on GitHub Pages since HEAD-mismatch is possible on middleware-rewritten paths):

```bash
UA='Mozilla/5.0 (compatible; HermesOpenSEODaily/1.0; +read-only audit)'
mkdir -p /tmp/atw-2026-06-23
for path in / /robots.txt /sitemap.xml /llms.txt /llms-full.txt /manifest.json; do
  out="/tmp/atw-2026-06-23/$(echo $path | tr '/' '_')"
  curl -sL -A "$UA" --max-time 15 -o "$out" \
    -w "code=%{http_code} size=%{size_download} ctype=%{content_type}\n" \
    "https://maxpetrusenko.github.io/particle-crate${path}"
done
```

Then `grep -oE '<title>[^<]+</title>'` each file to discriminate live-home vs 404-chrome `<title>`. Match → class-3 leak. Mismatch → safe bucket, apply metadata fix only.

## 4-file fix recipe (full content)

### 1. `index.html` `<head>` (replaces lines 1-12 of the existing file)

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Particle Crate — human-controlled browser physics sketch</title>
    <meta name="description" content="Particle Crate is a small CPU-only browser physics lab: pile of compound 2D discs, 3D crate objects, and 3D particle field with frozen idle, hand-written solvers, Three.js. Nothing moves unless you touch it." />
    <link rel="canonical" href="https://maxpetrusenko.github.io/particle-crate/" />
    <meta property="og:title" content="Particle Crate" />
    <meta property="og:description" content="Human-controlled browser physics sketch. Idle objects stay frozen until you tilt, shove, or open the crate." />
    <meta property="og:type" content="website" />
    <meta property="og:url" content="https://maxpetrusenko.github.io/particle-crate/" />
    <meta property="og:image" content="https://maxpetrusenko.github.io/particle-crate/docs/assets/particle-crate-2d-freeze-demo-frame.png" />
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:title" content="Particle Crate" />
    <meta name="twitter:description" content="Human-controlled browser physics sketch. Idle objects stay frozen until you touch them." />
    <meta name="twitter:image" content="https://maxpetrusenko.github.io/particle-crate/docs/assets/particle-crate-2d-freeze-demo-frame.png" />
    <script type="application/ld+json">
      {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "Particle Crate",
        "url": "https://maxpetrusenko.github.io/particle-crate/",
        "applicationCategory": "BrowserApplication",
        "operatingSystem": "Any (modern browser, WebGL)",
        "description": "Human-controlled browser physics sketch. Pile of compound 2D discs, 3D crate objects, and 3D particle field with frozen idle and hand-written solvers.",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "creator": {"@type": "Person", "name": "Max Petrusenko"}
      }
    </script>
    <meta name="theme-color" content="#f4efe2" />
    <link rel="icon" href="favicon.svg" type="image/svg+xml" />
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet" />
    <link rel="stylesheet" href="styles.css" />
    <script type="importmap">
      {
        "imports": {
          "three": "./vendor/three/build/three.module.js",
          "three/addons/": "./vendor/three/examples/jsm/"
        }
      }
    </script>
  </head>
```

### 2. `robots.txt`

```
User-agent: *
Allow: /
Sitemap: https://maxpetrusenko.github.io/particle-crate/sitemap.xml
```

### 3. `sitemap.xml`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://maxpetrusenko.github.io/particle-crate/</loc>
    <lastmod>2026-06-21</lastmod>
    <changefreq>monthly</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>
```

### 4. `llms.txt`

```
# Particle Crate

> Human-controlled browser physics sketch. Pile of compound 2D discs, 3D crate objects, and 3D particle field with frozen idle and hand-written solvers. Nothing moves unless you touch it.

## What it is
Particle Crate is a small CPU-only browser physics lab (Three.js + hand-written 2D compound-disc solver). Three modes:
- `FIELD`: 3D particle field with locked voxel clusters.
- `3D`: Boxy crate objects with camera orbit, pull, stir, sleep.
- `2D`: Fast compound-disc pile inside an open crate.

## Source
- Repo: https://github.com/maxpetrusenko/particle-crate
- Live demo: https://maxpetrusenko.github.io/particle-crate/

## Contact
- Author: Max Petrusenko
- GitHub: https://github.com/maxpetrusenko
```

## Verification

After landing all four files at the repo root, commit to `main` (GitHub Pages auto-publishes on push), then re-probe with the same canonical GET recipe. Pass state:

| Path | Expected | Expected body size |
|---|---|---|
| `/` | 200 with title + description + canonical + og:* + JSON-LD | ~3-4KB |
| `/robots.txt` | 200 with real `User-agent: *` and `Sitemap:` | ~80B |
| `/sitemap.xml` | 200 with one `<url>` block | ~280B |
| `/llms.txt` | 200 with `## What it is`, `## Source`, `## Contact` | ~900B |
| `/llms-full.txt` | 404 (no `llms-full.txt` is fine; canonical llms.txt is sufficient) | 9379B chrome |

## Reuse

Applies to every vanilla-HTML GitHub-Pages project in Max's portfolio: `maxpetrusenko-profile`, anything else served from `*.github.io/*`. No plugin, no React refactor, no Next.js route handlers — just `index.html` edit + 3 plain text files.

Also applies (with light adaptation) to any static site hosted on Cloudflare Pages, Netlify static, or Vercel static deploys where `index.html` ships as-is from the repo root.

## Cadence

Last commit `99a6a18 docs: polish github readme` (2026-06-21). AEO surface unmaintained alongside docs. 7-day re-audit window opens **2026-06-30** to confirm the 4-file edit shipped and the 5-path probe passes.