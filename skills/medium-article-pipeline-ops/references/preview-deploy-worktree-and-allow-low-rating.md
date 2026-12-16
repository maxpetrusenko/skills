# Hosted review preview: worktree and verification recipe

Use this recipe to place a V6-reviewed article preview on the public review site
without disturbing unrelated work in a shared checkout. It covers transport and
deployment proof. The shared framework and the V6 formatter decide article
readiness; this recipe does not introduce a rating threshold or an editorial gate.

## Preconditions

- Website repo: `Path.home() / "Desktop/Projects/maxpetrusenko.com"`, with the app
  under `nextjs/`.
- Package source: `Path.home() / "Desktop/Projects/medium-automation/articles/<slug>"`
  or the Social Poster article workspace.
- Exporter: `social-poster/scripts/export-medium-public-preview.mjs`.
- `gh` and the configured Cloudflare deployment credentials are available in the
  controlling environment. Never print credential values.

Before export, run the V6 formatting verifier, complete the required semantic prose
review, verify the selected assets, and compute the final article hash. The review
preview may be created before publication approval; label it clearly as a review
copy.

## Export a review copy

```bash
node scripts/export-medium-public-preview.mjs \
  --package data/article-workspace/articles/<slug> \
  --article article-vN.md \
  --site-root <site-root>/nextjs
```

The exporter writes `<site-root>/public/medium/<slug>/index.html` and copies
referenced relative local assets. Some legacy exporter versions expose an
`--allow-low-rating` compatibility flag when review metadata is absent. If the
current exporter requires it for a review-only artifact, use it only after V6 proof,
record that it was a transport bypass, and never present it as an editorial result.
Do not fabricate review JSON or scores to satisfy the exporter.

Verify before serving:

- The rendered title and article body come from the exact final Markdown.
- The source hash in the preview metadata matches the final file.
- Each referenced image exists and is reachable from the preview.
- The review copy's robots and status metadata match its intended visibility.

## Land the preview without unrelated WIP

Use a detached worktree from the latest `main`. Resolve the exact slug directory
before copying, stage only that directory, and inspect the staged diff. Keep unrelated
changes in the active checkout untouched. Commit and push only when deployment is
explicitly authorized for the review site; a public preview still does not authorize
Medium publication.

## Dispatch and verify deployment

Push alone may not rebuild Cloudflare Pages. Use the repository's documented
workflow-dispatch path, then wait for a completed run. Verify the latest completed
run's head commit contains the intended slug before trusting the URL.

Follow the URL redirect to its final `index.html` and verify HTTP 200, the final
title, an article-unique body marker, the source hash, expected links, and every
image. A stale page can return 200, so compare a distinctive marker or asset hash to
the local package. Report review deployment separately from Medium transfer,
scheduling, and publication.

## Shared-repo pitfalls

- Another deploy can win a concurrency group. Check the latest running/completed
  head SHA and verify the slug content on the branch before reporting success.
- Re-export can replace the output directory and remove manually copied assets. Keep
  Markdown image references relative when the exporter expects to copy them.
- A preview URL can be current while `version.json` or a queue snapshot is stale.
  Reconcile package metadata after proof exists; do not use stale state as deployment
  evidence.
- Never use a successful workflow badge, HTTP 200, or worker self-report alone as
  proof of current content.

## CORRECTION 2026-09-15: the pages.dev aliases are dead, use a dedicated no-custom-domain project

Measured: every Cloudflare Pages project with a custom domain attached now 301s its
`*.pages.dev` host to that domain, so a preview deployed to a branch alias is
unreachable. `seo-improvements-og-testimon.maxpetrusenko-nextjs.pages.dev` and even the
per-deployment hash URL `76f97cfc.maxpetrusenko-nextjs.pages.dev` both return
`301 -> https://www.maxpetrusenko.com/...`, and an OLD preview slug that used to work
redirects the same way. The redirect is a property of the PROJECT, not of the new
deployment: `tantra-studio.pages.dev` 301s to `tantrastudio.app` for the same reason,
while a project with NO custom domain (`hermes-plans.pages.dev`) serves 200 directly.
Because `www` only serves the production branch, following the redirect lands on a 404
for any preview slug. Do not chase the alias and do not deploy the maxpetrusenko.com
branch build with `--branch=main` to "fix" it: that repo's working branch can sit
hundreds of commits behind `origin/main`, so a full-site upload from it would regress
production.

Working recipe for a hosted review copy (verified live this date):

1. Export normally with `--allow-low-rating` into the site repo's
   `public/medium/<slug>/`. Note that the exported HTML references its assets with an
   ABSOLUTE path (`/medium/<slug>/assets/hero.png`), so the file must be served under a
   `/medium/<slug>/` prefix or the hero 404s.
2. Stage a standalone tree: `serve/index.html` (a small noindex landing page linking each
   preview) plus `serve/medium/<slug>/` copied from the export.
3. `npx wrangler pages project create <review-project> --production-branch=main`, then
   `npx wrangler pages deploy serve --project-name=<review-project> --branch=main
   --commit-dirty=true`. Set `CLOUDFLARE_ACCOUNT_ID` explicitly; `wrangler pages deploy`
   refuses with a multiple-accounts error in a directory that has no wrangler config.
4. Verify with `curl` per path, including `content_type` and byte size, and md5-compare
   the served hero against the package asset with a cache-buster query. Then check
   horizontal overflow in a real 390px viewport: `browser-use` eval cannot await a
   promise (it returns `{}`), so add a 390px iframe in one eval call, sleep, and measure
   `scrollWidth`/`clientWidth` and any element wider than the viewport in a second call.

A preview deployed this way is a public URL. Label it a review copy, keep it noindex, and
do not treat it as Medium-transfer or publication proof.

## Two deploy mechanics that bite (2026-09-15, both hit in one session)

**Deploy one canonical tree.** `wrangler pages deploy <dir>` uploads the CONTENTS of
`<dir>` as the site root, replacing the whole deployment snapshot. Uploading a directory
that contained only a new side page therefore took the article preview offline (a 404 one
minute after a successful deploy). Keep a single root holding the landing page,
`medium/<slug>/`, and every side page, and deploy that.

**Pages propagation is not instant, so one curl proves nothing.** Six seconds after a
successful deploy the article URL still served the PREVIOUS deployment (old
`source-article-sha256`, old hero reference) while a newly added asset 404'd. Wait ~20-30s,
then re-verify with a cache-buster and compare the served `source-article-sha256` against
the package hash. A wrangler success line is not live-content proof, and a single early
fetch will read as a broken deploy when nothing is wrong.

**A hero swap is a hash change.** Replacing a hero re-hashes the article, so re-export and
re-verify the served hash; a placeholder hero name that never gets written is the most
common silent rc=1 in the export step.

## Direct upload to a branch preview alias (verified path)

For this site the preview alias is served by a DIRECT `wrangler pages deploy` upload of
the local build, not by a git commit of the branch. The preview alias therefore serves
untracked `public/medium/<slug>` files, which is why the git status shows them as `??`
while the alias already returns 200 — do not treat "untracked" as "not deployed".

```bash
cd maxpetrusenko.com/nextjs
npm run pages:build   # Next-on-Pages -> .vercel/output/static
npx wrangler pages deploy .vercel/output/static \
  --project-name=maxpetrusenko-nextjs --branch=<current-branch>
```

- Confirm the exported slug is in `.vercel/output/static/<slug>/index.html` before
  uploading; a `pages:build` copies `public/medium/*` into the static output.
- Read the deployed alias from the `Deployment alias URL` line of the wrangler output.
  Cloudflare truncates long branch names (branch `seo-improvements-og-testimonials`
  becomes alias `seo-improvements-og-testimon.maxpetrusenko-nextjs.pages.dev`); never
  assume the alias equals the full branch name.
- Deprecate the git-worktree commit/push path for this repo when the working tree is
dirty and far ahead of origin — the direct upload reaches the same preview alias and
  leaves the shared branch alone.
- Verify after upload with `curl -sL` plus a `<title>` grep. A bare HTTP 308 is just the
  trailing-slash->`index.html` redirect and proves nothing.
