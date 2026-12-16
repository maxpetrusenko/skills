# Live Medium preview mirror on Cloudflare Pages

Use when an explicitly authorized task needs to deploy a reviewed article mirror to
`maxpetrusenko.com/medium/<slug>/`. This file covers transport and live verification;
the shared V6 framework owns article content and readiness.

## Architecture

- The site repo is `Path.home() / "Desktop/Projects/maxpetrusenko.com"`.
- The static mirror is under `nextjs/public/medium/<slug>/index.html`.
- Deployment is manual through the repository's Cloudflare Pages workflow or its
  documented deploy script. A bare push may not rebuild Pages.

## Export

Run the maintained exporter with the exact package and final article file. Keep image
references relative when the exporter must copy local assets. If an old exporter
requires a review-only compatibility flag because the V6 package has no legacy
rating files, use that flag only after V6 formatting proof and semantic review. Do
not invent scores or gate artifacts.

Keep the source Markdown, hosted paste artifact, and public preview as separate
artifacts. Recompute the article hash after every revision and regenerate the preview
from the same final file.

## Isolated delivery

When the target repo has unrelated work, use a detached worktree from the current
`main`, copy only the intended slug directory, inspect the staged diff, and commit
only that scope. Preserve unrelated changes. Push only when public preview deployment
is authorized.

## Trigger and verify

Dispatch the repository's Cloudflare Pages workflow and wait for its completed
result. Confirm the completed run's head SHA contains the intended slug. Follow the
public URL redirect to `index.html`, then verify HTTP 200, the final title, an
article-specific body marker, expected links, and every image. Compare a source hash
or asset hash when available to catch a stale 200 response.

This proves a public review mirror. It does not prove Medium transfer, scheduling,
or publication. Keep those actions behind their own authorization boundary.
