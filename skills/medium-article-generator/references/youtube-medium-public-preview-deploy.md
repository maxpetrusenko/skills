# YouTube Medium public preview deploy proof

Use this when a YouTube-to-Medium package exports a public noindex preview to `maxpetrusenko.com`.

## Required loop

1. Export the preview from `social-poster`:
   ```bash
   npm run articles:export-public-preview -- \
     --package data/article-workspace/articles/<slug> \
     --article article-vN.md \
     --site-root /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs
   ```
2. In `/Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs`, commit only the intended preview files under `public/medium/<slug>/`.
3. Push `main`.
4. Manually dispatch the Cloudflare Pages fallback deploy. The workflow is `workflow_dispatch`, so a push alone may leave the clean phone URL stale or 404:
   ```bash
   gh workflow run cloudflare-pages-fallback-deploy.yml \
     --repo appDevelopment-tech/maxpetrusenko.com \
     --ref main
   gh run watch <run-id> --repo appDevelopment-tech/maxpetrusenko.com --exit-status
   ```
5. Verify externally from `social-poster`:
   ```bash
   npm run articles:verify-public-preview -- \
     --package data/article-workspace/articles/<slug> \
     --marker '<unique source marker>'
   ```
6. Also do a browser/GStack text+console proof when available: title present, source marker present, no duplicate cleanup artifacts, no console errors.

## Proof to record in `workflow.json`

- `publicPreview.status = verified_external_public_preview`
- clean URL
- `articleFile`
- HTTP status 200
- final title present
- unique source/research marker present
- `noindex: true`
- GitHub Actions run ID/URL and conclusion
- browser/GStack text markers and console error state

## Pitfall caught

A run exported and committed preview files successfully, but the public URL stayed 404 until `cloudflare-pages-fallback-deploy.yml` was explicitly dispatched and watched to success. Treat push-only as insufficient proof for this site.