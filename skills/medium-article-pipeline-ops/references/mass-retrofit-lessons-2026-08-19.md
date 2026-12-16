# Mass-retrofit wave lessons (2026-08-19, ~40 previews)

From the batch where Max reviewed the first generated articles and ordered structure fixes
across all deployed previews. Read BEFORE running any multi-article retrofit or batch report.

## 1. Report links + tags per article, always

Max 2026-08-19 verbatim: "links dont forget links and tags!"

Every completed-article report in a batch MUST include:
- clickable preview URL (exact repo dir name, case-sensitive)
- article title
- the five approvedTopics tags from workflow.json

Do not make Max ask for links/tags a second time. A links-only table is incomplete.

## 2. Slug casing is case-sensitive on maxpetrusenko.com

- `youtube-microplastics-wmayvwnx4vY` (capital Y) serves 200
- `youtube-microplastics-wmayvwnx4vy` (lowercase) returns 404

Package dir naming convention looks lowercase but the live URL must match the repo dir name
EXACTLY. Ground truth: `gh api repos/appDevelopment-tech/maxpetrusenko.com/contents/nextjs/public/medium?ref=main --jq '.[].name'`.
Never assume lowercase when verifying or reporting a preview URL.

## 3. A retrofit/version-bump export can silently DROP all images

Case: controversial-physics wave-2 retrofit bumped to v2 (added read-next + About-the-author)
but the exported live page had 0 `<img>` / 0 `<figure>`. The prior 4 SVG illustrations had
been removed (hero policy change) and the new export never wired real replacements.

Checklist after ANY export (including retrofit waves):
- live page `grep -c "<img"` >= intended count (3-6 incl. hero)
- hero image URL resolves 200
- not just title/body/About markers — those can be present with zero images

If images are missing: dispatch a restore worker that re-wires REAL images (hero + 2-3 body)
per the hero policy (see medium-writing: Wikimedia Commons Special:FilePath with 5-6s delays,
Unsplash, Openverse, Pexels; credit in caption/alt; or imagen/baoyu-image-gen generation).

## 4. Parallel workers touching the SAME slug collide

Case: controversial-physics had a hero-replacement worker and an image-restore worker
dispatched near-simultaneously on the same package dir.

Rule: NEVER run two workers on one package dir concurrently. When hero-swap, retrofit, and
image-restore tasks overlap on a slug, SEQUENCE them — dispatch the second only after the
first lands, or steer the second to "preserve the existing hero, only add body images".
(Extends the existing sam-altman v10→v11 same-slug collision pitfall.)

## 5. Honest-rating red flags in worker self-reports

- Fusion reactor worker reported "Opus visual review 6/10; export gate was subsequently
  configured to pass" — a low honest score plus a gate pass is a red flag, not a success.
- Re-run the Opus gate on the exact final file and record the true score; do not accept
  `--allow-low-rating` or gate reconfiguration as a substitute for the honest rating.
- When a worker reports a score below 9.5 and still shipped a preview, flag it to Max
  explicitly with the exact score (AI World War 8.9 case).

## 6. Delegation batch-size cap (2026-08-19)

A single delegate_task call cannot carry more tasks than `delegation.max_concurrent_children`
(current config: 5 after this session raised it from 2; Max set 2 originally — "update to 100
iterations default 2 sep agents"). Error: "Too many tasks: N provided, but
max_concurrent_children is X". Either split into multiple calls, or raise the cap to match
the batch before dispatching. Also: when the pool is at capacity, a new single-task dispatch
runs SYNCHRONOUSLY (blocks the session) — dispatch new work only when a slot is free or after
raising the cap.

## 7. Tailscale on the main Mac can be stopped — mini unreachable

If `ssh mini` times out, check `tailscale status`; if "Tailscale is stopped", run
`tailscale up` (may print a client/server version warning — that's fine, connectivity returns).
The mini is the canonical package location for regenerated articles; without it, verify from
the GitHub repo listing + live URLs only.
