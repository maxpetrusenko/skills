# Multi-Site SEO/GEO Content Rollout (Sturm tactics across Max's fleet)

Validated 2026-08: rolling "honest reviews + full transcripts" and "reddit-suffix pages" across
tantrastudio.app, maxpetrusenko.com, unfollow-x.com, geo-analyzer.com, southfloridaqigong.com,
social-poster (smmagent/smmclaw/clawposter). The tactics are secondary — the durable lessons are
the per-framework deployment traps.

## Verify the site's REAL URL scheme before testing routes

A 404 on a fresh page may be the wrong URL prefix, not a failed deploy:
- tantrastudio.app serves blog posts at `/blog/<slug>` — bare `/<slug>` 404s even when live.
- Static Vite/HTML sites often have route dirs (`dist/<route>/index.html`) vs flat `dist/<route>.html`.

List actual files/route registrations first (`ls`, sitemap, route config), then curl.

## Next.js: `title.absolute` is required for suffix-ending titles

Layout templates append the brand suffix to titles. For a page whose title must END in "Reddit"
(or any controlled word), set `metadata: { title: { absolute: "Geo Analyzer Reddit" } }` —
otherwise the rendered `<title>` becomes "...Reddit – Brand" and the tactic silently fails.
Always grep the SERVED HTML for `<title>`, not just the source.

## Vite SPA prerender: "All routes rendered successfully" can ship EMPTY shells

`vite-plugin-prerender` printing "All routes rendered successfully" does NOT mean content was
captured. Verify `dist/<route>/index.html` contains the page body text, not just the shell.

Root cause seen: the bundled puppeteer Chromium (~2020 revision) cannot parse a modern Vite JS
bundle — page throws `SyntaxError: Unexpected token '?'` at mount, React never renders, and the
prerender captures the static shell. Every route ships as an empty `<div id="root"></div>`.
That breaks the whole point of prerendering (indexable content) silently.

Fix — point the renderer at real Chrome (renderer options pass straight to `puppeteer.launch`):

```ts
renderer: new vitePrerender.PuppeteerRenderer({
  renderAfterTime: 1000,
  executablePath: "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
}),
```

Diagnose with a manual puppeteer probe against `vite preview`:

```js
await page.goto(url, { waitUntil: "networkidle0" });
page.on("pageerror", e => console.log("PAGEERROR:", e.message)); // SyntaxError = old Chromium
console.log("TITLE:", await page.title(), "BODYLEN:", await page.evaluate(() => document.body.innerText.length));
```

## SPA per-page titles: parent provider effects override child page effects

React fires child `useEffect`s BEFORE parent effects. So a page component setting
`document.title` gets silently overwritten by a layout/LanguageContext provider effect that runs
after it (`document.title = t.seo.title`). Fix in the PROVIDER: bail out for the SEO route paths
before setting title/meta, and let the page set its own:

```ts
const seoPaths = ["/reviews", "/...-reddit"];
if (seoPaths.includes(window.location.pathname)) return;
```

Before debugging prerender output, grep the whole src for `document.title` — the override may not
be in the page you're editing.

## Next.js host-based landing branches: one component patch does NOT cover all domains

A single app serving multiple brands can branch the landing by host
(`SITE_DOMAINS.product` vs `smm` vs `smmAgent` in `lib/site-domains.ts`). Patching only the
SMM-brand landing leaves the generic product landing (e.g. clawposter.app) without the new section.
Map every public domain to its branch first; verify each domain's served HTML separately.

## Repo hygiene: `git commit` commits the WHOLE index

In shared/multi-agent repos, `git add <my-paths>` then `git commit` is NOT safe if other agents'
WIP is already staged — the commit sweeps in their files. If it happens:
`git reset --soft HEAD~1 && git restore --staged <their paths> && git commit` (working tree
content is preserved, just unstaged). Never `git add -A`; verify `git show --stat HEAD` after
committing. This bit us: a "4 files" commit silently contained 8 (4 were another agent's WIP).

## Deploy mechanics quick reference (fleet, 2026-08)

- Cloudflare Pages with `source: None` (no git connection): manual `wrangler pages deploy dist
  --project-name=<name> --branch=main`. Check via CF API:
  `curl -H "Authorization: Bearer $CF_TOKEN" accounts/<acct>/pages/projects/<name>`.
- Netlify monorepo: deploy the website subdir explicitly (`--dir` + correct site id) — the root
  config may point elsewhere.
- GEO-Analyzer repo convention: PRs merge into `main` directly (recent merges base=main);
  main-guard blocks direct pushes but allows PR merges.
- Verification: HTTP 200 is not proof of content. Grep served HTML for `<title>` + page markers.
  First request after a deploy may hit a stale edge — re-curl before concluding.
