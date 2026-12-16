# Google Preferred Sources badge — verified rollout (2026-08-26)

Live-verified on maxpetrusenko.com and tantrastudio.app. Both shipped to
production and the badge markers confirmed live on the custom domains.

## The marker to verify (on any site)
The badge is client-rendered by Google's loader (needs JS), so curl-verify the
SERVER HTML carries both markers, not the rendered button:
```bash
curl -s https://<custom-domain>/ | grep -o 'google-add-preferred-source-btn\|news.google.com/swg/js/v1/publisher.js' | sort | uniq -c
```
Expect `google-add-preferred-source-btn` ≥1 AND `news.google.com/swg/js/v1/publisher.js` ≥1.

## maxpetrusenko.com (Next.js 15 App Router, CF Pages)
- `nextjs/app/layout.tsx`: add `import Script from "next/script";` and render
  `<Script src="https://news.google.com/swg/js/v1/publisher.js" strategy="afterInteractive" />`
  in the body (next/script hoists; afterInteractive is the default strategy).
- `nextjs/components/layout/Footer.tsx`: add a centered wrapper div containing
  `<div google-add-preferred-source-btn></div>` before `</footer>`.
- Ship via the Worktree clean-ship pattern (see maxpetrusenko-site skill):
  create the worktree ON branch `main` (NOT `origin/main` — that gives a
  detached HEAD → deploys to preview), `git fetch origin && git merge --ff-only
  origin/main` if stale, symlink `nextjs/node_modules` from the main repo,
  edit, `npx tsc --noEmit` (clean after node_modules), then
  `CLOUDFLARE_ACCOUNT_ID=f56dca6ee3b28dba800f82fb63f548e0 npm run deploy`.
- Confirm `npx wrangler pages deployment list --project-name maxpetrusenko-nextjs`
  shows `Environment=Production, Branch=main`, then curl www for the markers.
- MUST commit the edited files in the worktree and push main, or the next
  origin deploy rolls the badge back (deployment list records the pre-edit HEAD).

## tantrastudio.app (static CF Pages, 73 HTML files)
- Add the loader to the `<head>` and the badge before `</footer>` on EVERY
  .html (top-level + `blog/*` + `sessions/*`). Scripted edit (python), skip
  files already carrying `google-add-preferred-source-btn`:
  ```python
  script='<script async src="https://news.google.com/swg/js/v1/publisher.js"></script>'
  badge='<div class="preferred-badge" style="text-align:center;padding:4px 0;"><div google-add-preferred-source-btn></div></div>'
  # s=s.replace('</head>', script+'\n</head>',1); s=s.replace('</footer>', badge+'\n</footer>',1)
  ```
- CI gates (both must pass before push): `python3 site-tools/validate-site.py`
  (VALIDATE OK) and `python3 site-tools/check-analytics-wiring.py site`
  (ANALYTICS-WIRING OK — the publisher.js in <head> is NOT a test script, so it
  does not trip the "test scripts before analytics.js" check; analytics.js is
  loaded later in the page).
- Commit ONLY `site/` (repo has scratch dirs; never `git add -A`), push →
  "Publish Marketing Site" CI runs Validate→Deploy→IndexNow (~30s). Verify
  curl on the homepage AND a nested `blog/*` page for the markers.

## Remaining eligible owned sites (roll when asked)
agent-persona.org (Coolify), geo-analyzer.com (Next.js), unfollow-x.com
(Netlify), smmagent.app/smmclaw.app/clawposter.app (Coolify), wiki/studio
subdomains. SKIP client/down/dead: southfloridaqigong.com (client),
mindfoldsanctuary.com (CF 525), immigratefulmail.com (dead).
