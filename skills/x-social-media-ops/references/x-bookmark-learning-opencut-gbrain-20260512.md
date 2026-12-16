# X bookmark learning: OpenCut + GBrain source-first pass — 2026-05-12

Context: overnight X bookmark cron received scanner JSON with 50 fetched, 3 included/new, 2 actionable items. It used the pre-run scanner output as source of truth and wrote a per-run report plus JSONL ledger.

## Useful pattern

When scanner output has both `included` and `actionable`, report/reason primarily from `actionable` for work completed, but preserve `included` in the markdown report so the morning summary can explain why some new items were not processed.

For research-heavy bookmarks, count source documents/endpoints explicitly. This makes the one-line cron response (`LEARNED: n reviewed; n sources; n trials; report=...`) auditable instead of vibes.

## OpenCut bookmark findings

Source: `https://x.com/sukh_saroy/status/2053748222724915234`

Primary sources checked:
- GitHub search API for `OpenCut CapCut`
- `https://github.com/OpenCut-app/OpenCut`
- repo files: `README.md`, `package.json`, `apps/web/package.json`, `apps/web/.env.example`, `docker-compose.yml`, `rust/README.md`, `apps/desktop/README.md`, `docs/effects-renderer.md`
- `https://opencut.app/`
- resolved sponsor URL `https://fal.ai/`

Operational judgment:
- OpenCut is real, MIT, high-star, and plausibly useful.
- It is not a tiny CLI/tool: Bun workspace, Next/React, auth/db/Redis pieces, optional Docker, Rust/WASM, desktop/native setup.
- The tweet's "videos never leave your device" claim should be treated as a product/architecture claim, not an audited privacy guarantee, because the web app contains auth/server/db/integration surfaces.
- Do not unattended-install from bookmark cron. If useful, make a separate sandbox audit/trial focused on upload paths, telemetry, auth/database surfaces, and local media processing.

## GBrain bookmark findings

Source: `https://x.com/garrytan/status/2054055071017538028`

Primary sources checked:
- `https://github.com/garrytan/gbrain`
- PR API for #885, #795, #796, #859, #810, #801, #816, #808, #844, #804; plus #872 and #880 seen after the tweet
- repo files: `package.json`, `CHANGELOG.md`, `README.md`, `docs/GBRAIN_VERIFY.md`, `docs/ENGINES.md`

Operational judgment:
- The tweet's highlighted PRs were real and merged.
- The repo had already advanced from the tweet's `v0.32.4` to `0.32.5`; `0.32.5` adds `gbrain-context`, an OpenClaw context engine that deterministically injects time/place/task context.
- The ten highlighted PRs summed to +26,564 / -1,037 from GitHub API; including #872 and #880 yielded +29,101 / -1,051. Treat social line-count totals as snapshot-dependent and verify via PR API before repeating exact numbers.
- If a local checkout exists and is dirty, do not fetch/update/install from an unattended bookmark cron. Record the upstream signal and recommend a deliberate upgrade/audit.

## Commands/shape worth reusing

Use GitHub API/raw files before any install:

```bash
python3 - <<'PY'
import json, urllib.request, urllib.parse
q='OpenCut CapCut'
url='https://api.github.com/search/repositories?q='+urllib.parse.quote(q)+'&per_page=5'
req=urllib.request.Request(url, headers={'Accept':'application/vnd.github+json','User-Agent':'Hermes-XBookmarkLearning'})
print(json.load(urllib.request.urlopen(req, timeout=20))['items'][0]['html_url'])
PY
```

Check a candidate repo's local dirty state before updating it:

```bash
git -C /path/to/repo remote -v
git -C /path/to/repo status --short
```

If dirty, report and skip the update in cron.
