# Medium preview deploy and title-gate proof notes

Use for Social Poster YouTube-to-Medium cron/package work.

## Public preview deploy on max-mini

When exporting a public preview from Social Poster to the `maxpetrusenko.com/nextjs` site, the exporter default site root may point at `/Users/maxpetrusenko/...`. On max-mini, pass the explicit site root:

```bash
cd /Users/maxsmacmini/Desktop/Projects/social-poster
npm run articles:export-public-preview -- \
  --package data/article-workspace/articles/<slug> \
  --article article-vN.md \
  --site-root /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs
```

Then build and deploy the public site from the Next.js repo. If `node scripts/deploy.mjs` exits without useful output even though Doppler has a Cloudflare token, the verified direct deploy path is:

```bash
cd /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs
npm run pages:build
doppler run --project api_keys --config prd -- \
  npx wrangler pages deploy .vercel/output/static \
    --project-name maxpetrusenko-nextjs \
    --branch main \
    --commit-dirty=true
```

Verify from the public custom domain, not the local filesystem:

```bash
cd /Users/maxsmacmini/Desktop/Projects/social-poster
npm run articles:verify-public-preview -- \
  --package data/article-workspace/articles/<slug> \
  --marker "<unique source/research marker>"
```

A valid proof includes HTTP 200, `noindex`, the final title, and one unique source/research marker.

## Title/subtitle gate repair pattern

A title eval can be internally inconsistent: e.g. `gatePassed: true` while chosen `titleScore`/`subtitleScore` are below the hard threshold. Treat this as failed packaging even if the body score is high.

Repair pattern:

1. Generate at least 10 title/subtitle pairs after the final body exists.
2. Record `candidateCount`, `chosenTitleScore`, and `chosenSubtitleScore` in the latest `evals/title-vN.json`; the exporter reads these fields.
3. Require title >= 9.2 and subtitle >= 9.2 before preview export.
4. If only the title/subtitle changed, create a new article version anyway so metadata, preview, and notification all point at one canonical file.
5. Run the standalone voice scan again after title-only or packaging changes; fixing the title can surface previously tolerated recap scaffolding in the public body.
6. Re-export, rebuild/deploy, and verify the public custom-domain preview before notifying Matrix.

## Standalone voice scan reminder

Before Matrix review, scan the final article body for recap scaffolding and timestamp residue:

```text
Mic says|Mic explains|Mic describes|Mic starts|Mic gives|Greg says|Greg's analogy|in this video|the episode shows|the viewer learns|[09:55]|youtube.com/watch
```

Source links are allowed in the Sources section, but public body claims should be direct claims rather than `Mic says...` narration.