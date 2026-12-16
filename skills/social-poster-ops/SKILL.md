---
name: social-poster-ops
description: "Use when diagnosing or deploying social-poster SMM Agent."
---

# Social-Poster (SMM Agent) Ops

Project runbook for Max's social automation dashboard + agent. Posting/drafting workflow (Late API, bird, copy review) lives in the `max-social-publisher` skill; THIS skill is about the app's internals and ops: pipeline, feed, DB, deploy.

## Architecture (short)

- Next.js 15 standalone + Drizzle ORM + SQLite. Repo: `~/Desktop/Projects/social-poster`. Domain: smmagent.app (social.maxpetrusenko.com redirects).
- Deploy chain: push to `main` → GitHub Actions "Fast Coolify Deploy" builds `ghcr.io/maxpetrusenko/social-poster:sha-<commit>` (~10 min) → Coolify pulls and swaps the container.
- Data: SQLite `social-poster.db` at `/data` in the container; on the VPS the volume is `/var/lib/docker/volumes/<app>-data/_data` (copy `db` + `db-wal` + `db-shm` together or you read stale data).
- Active schedules live in the `schedules` table: 11am / 1pm / 3pm `image_post` lanes (X + LinkedIn) + Gauntlet referral. `/api/health` shows runtime registration; `drift` must be 0.

## Thesis stage — why drafts read neutral, and the shape that fixes it

- **The writer prompt cannot be fixed into having an opinion.** `buildHumanPostPrompt` binds the model: "If no personal-language evidence is supplied, stay neutral. Do not invent Max's opinion, emotion, thesis, hook, metaphor, or conclusion." Editing that one sentence gives confident summaries, not positions, because nothing read a second source or decided what is true. The fix is a stage BEFORE the writer.
- Files: `src/lib/pipeline/thesis.ts` (Thesis contract, prompt, parser, deterministic validation, `THESIS_WRITING_RULES`, `buildThesisRepairSuffix`), `thesis-generator.ts` (fetch source text → model → validate → post-or-skip, one repair pass), `thesis-confirm.ts` (phase D). Wired as `thesis:decide` / `thesis:confirm` steps in `runners/image-post.ts` and in `POST /api/post-generation/rss`.
- Flag: `THESIS_STAGE=on`, off by default. Add it through the Coolify API rather than the UI — `POST /api/v1/applications/<uuid>/envs` with `{key,value,is_preview:false,is_buildtime:false,is_literal:false,is_multiline:false,is_shown_once:false,is_runtime:true}`; base URL and token live in `~/.config/coolify/config.json` (load it in python, never echo the token).
- **Never drop the slot — repair it.** A story that fails validation goes BACK to the model, not into a skip: the generator loops up to three agent attempts, appending `buildThesisRepairSuffix(problems)` each time; a model answer of `{action:"skip"}` is treated as a repairable failure and re-sent with "a post is required: find the defensible view in the material already provided". After the attempts the best thesis carrying ≥1 evidence item ships with `fitClaim()` shortening the claim to the limit. `{action:"skip"}` survives only for a model that never returns a parseable thesis (network/parse outage) — that is a run FAILURE to fix, never a quiet dropped slot.
- **Fix content quality with a repair loop, not with more enumerated gates.** Max rejects stacked hardcoded checks (verb lists, per-shape regexes) as the answer to a quality problem — they whack one observed instance and blindside the next. Deterministic validation is the last resort for things a model cannot be trusted on (digits, links, placeholders) and the failure must return actionable problems the model can act on in a retry.
- Phase D rule: every numeric token in the finished post must exist in the thesis evidence corpus, no raw links, no "see evidence". Deterministic and cheap; it catches invented figures that a reviewer model waves through.
- **An over-limit draft is not a fallback case.** Models land 20-40% over 275 chars routinely; `tightenDraft` (`human-post-writer.ts`) does one rewrite of the same claim before the deterministic template is used. Without it a good draft is silently replaced by generic fallback text and `source:"llm"` turns into `source:"fallback"` while the run still looks fine.
- Contract table, limits, and the local live-run harness: `references/thesis-stage.md`.

## Diagnosing "wrong content" / missed posts

1. Health: `curl -sL https://smmagent.app/api/health` (`social.maxpetrusenko.com` 308-redirects here) — schedule registration, `xLikedAutopost.latestRun` (status/error), token refresh summary.
2. Container logs: `docker logs <container> --since 36h 2>&1 | grep -iE 'post|publish|schedul|liked'` — `[image-post] run ... done — 2/2 → post <id>` means both platforms published; autopost `0 posted, 10 skipped` is normal skip behavior. (Note: `Failed to find Server Action "x"` lines are benign stale-client Next.js noise.)
3. Snapshot DB (the volume dir is root-only, so `scp` straight from `/var/lib/docker/volumes/...` fails with Permission denied — stream or copy with sudo over ssh, never `sqlite3` the live file; see read-only stream recipe below).
4. Root-cause classes:
   - **Off-topic daily posts** → feed selection. The pool is tech+AI, not AI-only: HN weight 20 (highest), TechCrunch/Verge 15, Ars/Wired/IEEE 12, plus AI blogs. Score = freshness(≤28) + AI-keyword relevance(≤24, a boost NOT a gate) + source weight + traction×3.5. Selection = first story with an image.
   - **AI-topic gate**: `image_post` lanes pass `aiTopicGate: true` → `src/lib/pipeline/runners/ai-topic-gate.ts` filters to AI-topic stories before image pick; fetched pool 12. Non-AI days SKIP the post (`No stories with image`). Tune the keyword list — do not remove the gate to get volume.
   - **Liked autopost quiet/failing/queuing bad copy** → model routing (`src/lib/writing-model.ts`, DeepSeek first then OpenAI) and `x-liked-autopost-writer.ts` gates:
     - Distinguish failure prefixes: `OpenAI API error: 429` = dead-balance fallback; `writer <gate>` = draft rejected; `All writing models failed: deepseek/... "content":""` = `DEFAULT_MAX_TOKENS = 4000` (`src/lib/chat-completions.ts:5`) exhausted on reasoning before returning content (check `finish_reason === "length"`, raise budget or disable thinking `thinking:{"type":"disabled"}`).
     - Candidate recycling: deterministic rejections that call `releaseDedupKey` (`x-liked-autopost.ts`) release the claim so unpassable candidates re-draft every cycle (`dedup_cache.key` stays empty), while `limit` counts only completed/published inserts. Never judge a lane stall from `latestRun.status` alone — compute a per-hour, per-candidate run histogram and check `posts` publish recency.
     - Verify whether a fix is in flight before recommending one: check deployed container SHA against `origin/main` and run `git log --all --oneline --not main -- <files>` in a `--filter=blob:none --no-checkout` clone (never `git grep` a blobless clone from cron).
     - Inspect queued `posts` (`status='scheduled'`) with `x_post_gate.py check --kind original --phase publish --smm` (since `--phase publish` is needed to exercise `voice_lint`), plus check for refusal sentinels (`SKIP|REVIEW_NEEDED`), first-person voice copying, dead reply CTAs (`externalUrls: []`), and duplicate `scheduled_at` slots (`src/lib/scheduler.ts` module-scoped interval handles vs `RECOVERED_FLAG` on `globalThis`). Full triage queries and historical samples live in `references/monitor-alert-triage.md` and `references/monitor-samples-2026-12.md`.
   - **Lane throughput check**: `SELECT date(CASE WHEN created_at>1000000000000 THEN created_at/1000 ELSE created_at END,'unixepoch') d, status, count(*) FROM posts WHERE dedup_key LIKE 'x-like:%' GROUP BY d,status ORDER BY d DESC;` — a gap in published rows is a real outage regardless of `latestRun`.
   - **Every redeploy restarts the container and fires catch-up runs**: multiple `x-like` runs 3–4s apart on boot are one batch, though recurring paired runs every interval indicate duplicate `scheduler.ts` interval chains.
   - **Keep this runbook below the 100,000-character limit.** Consolidate repeated dated samples into procedural rules or linked `references/` files; never append inline incident diaries here.
   - **Sweep layer is separate**: the app polls `@petrusenko_max` through its own bird config, NOT the mini's `@maxsagent` env.
5. **`daily blog automation failed: TypeError: fetch failed`** (every hour) → `MEDIUM_AUTOMATION_API_URL` points at `http://127.0.0.1:3012` with no sidecar listening (`ECONNREFUSED`). Point it at a live service or set `BLOG_AUTOMATION_DAILY_ENABLED=false`; do not chase API keys.
6. **Monitor-host vs app failures**: `curl` exit `6` (DNS), `28` (timeout), or `35` (TLS handshake) on a single unretried probe often reflects monitor-host egress or laptop sleep rather than an app outage. Verify `docker inspect` (`StartedAt`, `RestartCount`, `Health`) and live `smmagent.app/api/health` before escalating; use `--noproxy '*' --retry 3 --retry-delay 3 --retry-connrefused` against canonical `smmagent.app` and alert only on 2 consecutive failures.
   - Dashboard media uploads >10MB fail `/api/media/upload` with `Request body exceeded 10MB` / `Failed to parse body as FormData`.

### Read-only monitor investigations after moving hosts

- Attribute `curl 28` only to the captured timeout until current-host evidence identifies its phase. Check `~/.hermes/logs/tantra-stack-health.log` (or another concurrent host check) for the same minute to distinguish mini egress failure from prod outage.
- Resolve the Notion project as `ClawPoster | SMM Agent` for `notion-publish history|log` (not `social-poster`); read history before logging and verify read-back afterward.
- Distinguish `social-poster-monitor.sh` health verdicts from `cron/monitor.py` byte-change wakes (`queue_total_count` increments on normal queue inserts; `post_detail` is a hardcoded stub).
- On the mini, `max-vps` may not exist and `max-vps-tailnet` is restricted; run prod SSH via `ssh -o BatchMode=yes localhost` with `-o IdentitiesOnly=yes -i ~/.ssh/contabo_vmi3203669_ed25519 max@173.249.52.27`.
- If formatted `docker ps` fails on an unrelated container's overlayfs/snapshotter error, enumerate `docker container ls --quiet` and inspect `.Config.Image` for `ghcr.io/maxpetrusenko/social-poster`.
- For strict no-prod-mutation snapshots, stream `sudo -n sh -c 'cd /var/lib/docker/volumes/<volume>/_data && tar -cf - social-poster.db*'` into the explicit runtime `TMPDIR` scratch dir, extract only `db`/`db-wal`/`db-shm`, verify `PRAGMA quick_check` + count match with `/api/health`, and delete the raw local snapshot after extracting sanitized evidence.

7. **Monitor blind spots**:
   - `xLikedAutopost.latestRun` is the newest run mentioning `x-like:` regardless of status, masking batch successes/partial failures and freezing when `0 posted, N skipped` skips `pipeline_runs` insertion (`scheduler.ts`). Alert on `now - latestRun.startedAt > 2×intervalMinutes`, failed `post_targets`, duplicate `scheduled_at`, `scheduledCount` growth, and publish recency.
   - `queue.totalCount` is lifetime `x-like:%` rows, not backlog (`~90%+` already `published`).
   - A `published_at` earlier than `scheduled_at` with `trigger='api'` (`publish:twitter`/`publish:linkedin_personal`) is an early manual/API publish, not a scheduler clock bug.
   - See `references/monitor-alert-triage.md` for SQLite mixed-unit timestamp rules (`started_at`, `created_at`, `published_at`), `dedup_cache.key` vs `posts.dedup_key`, syndication `note_tweet`/`quoted_tweet`, and `difflib(..., autojunk=False)` checks.

## Deploying a fix

1. Local build requires **node 22** (repo `.nvmrc`, Dockerfile, engines `>=22 <26`). On node 26, `better-sqlite3` native build fails (`NODE_MODULE_VERSION`). Fix:
   `export NVM_DIR="$HOME/.nvm"; . "$NVM_DIR/nvm.sh"; nvm use 22; npm rebuild better-sqlite3`
2. Verify before push: `npx vitest run <touched tests>`; `npm run typecheck`; `npm run build:docker`. CI also runs Local Gates on push.
3. Commit + push to main (or open a PR — `pr-gate.yml` runs unit + deploy-workflow regression + typecheck + lint).
4. The deploy canary (`Public Production Canary` in `fast-coolify-deploy.yml`) crawls EVERY brand this deployment serves (clawposter.app, smmagent.app, smmclaw.app) with `.github/scripts/web-seo-check.py` and reverts on ERROR.
5. Verify live: `coolify --context contabo-coolify deploy get <deployment-uuid>` → finished, then `docker ps` image tag matches `sha-<commit>`, `/api/health` returns `ok` with `drift 0`, and `docker inspect` confirms expected runtime env flags.
6. If the image build fails inside `next/font/google` (`TypeError: Cannot read properties of null`), that is a transient upstream font fetch: `gh run rerun <run-id> --failed`.
7. If `gh` on this Mac is unauthenticated, borrow the mini's session: `export GH_TOKEN=$(ssh <mini> 'gh auth token') && gh auth setup-git`.
8. **Publish a review post from production, and verify externally**: `docker cp card.png <c>:/tmp/card.png`, tweet via `docker exec` with container creds, and verify via `cdn.syndication.twimg.com/tweet-result?id=<id>&token=a` (`note_tweet` for long-form, `mediaDetails`/`photos`).
9. **Query prod SQLite inside the container when sqlite3 is awkward**: copy a small `.mjs` script to `/app/`, run `docker exec <c> node /app/q.mjs`, then delete from both places.

## Pitfalls

- **One instruction block, one owner.** Inline prompt rules in a worker override an imported shared skill module (`src/lib/x-posting-skill.ts`). Grep the worker for conflicting keywords and remove duplicates before editing the shared file.
- **Don't build the module before editing the sentence.** First lever for voice/neutrality issues is the prompt and repair suffix; add modules only when live runs prove the prompt cannot carry the invariant.
- **State hard limits inside the prompt that must respect them** (e.g., `40-240 characters, one sentence`).
- **Attribution ownership belongs in metadata, not the body** (`{primary, originator, all, roles}`).
- **Narration guards beat prompt wishes** — reject `@handle says|notes|explains` and bare-handle openers deterministically.
- **This repo serves THREE brands; every crawler-facing route must resolve the request host** (`clawposter.app`, `smmagent.app`, `smmclaw.app`). `robots.txt` must advertise the requesting host's sitemap, and `sitemap.ts` must emit only URLs whose host matches the requesting canonical host and post audience.
- **Canary job has NO checkout by default** — add `uses: actions/checkout@v4` and `timeout-minutes: 15` before calling repo scripts like `.github/scripts/web-seo-check.py`.
- Container name changes every redeploy (`ch6cjsgcqn6afd5052etgvwn-<random>`); filter by image, never hardcode container IDs.
- GH Actions build takes ~10 min; docs-only commits still trigger a full build + deploy.
- Fixed/agent-persona content paths bypass the feed and gates entirely.

## References

- `references/monitor-alert-triage.md` — wrapper wake vs fault rules, duplicate scheduler worker diagnosis, syndication/DB query traps.
- `references/monitor-samples-2026-12.md` — Dec 2026 live samples and queue/gate findings.
- `references/monitor-samples-2026-11.md` — Nov 2026 live samples.
- `references/post-visuals-motion-card.md` — motion-card renderer and frame-level vision QA.
- `references/social-poster-content-drift-20260817.md` — Aug 2026 off-topic-posting diagnosis and scoring math.
- `references/thesis-stage.md` — thesis contract table, limits, and local live-run harness.
- `scripts/query-recent-posts.sh` — legacy DB snapshot helper (uses direct scp; prefer ssh tar stream from mini cron).

## X publishing core (2026-12-07)

Every X send for @petrusenko_max goes through one module on the Mac mini, `~/.hermes/scripts/x_publish_core.py`. The SMM Agent owns it. If you publish, reply or quote on X, call it. Do not call `bird tweet`, a `tweet_long` action or `poster.publish` yourself.

- Entry point: `publish(kind, text, evidence=None, source_post=None, dry_run=False, lane="")`. It runs gate, self-heal, an optional safety judge, the post, a read back and one log row, with one send attempt and no retry. `preflight(...)` is the same gate and heal without the send, for a sender that keeps its own transport.
- Rules: `~/.hermes/config/x-post-rules.json`, mirrored from `social-poster/config/x-post-rules.json` by `scripts/sync-x-post-rules.sh`. The TS engine (`src/lib/x-post-gate`) and the Python twin (`x_post_gate.py`) read the same file and the same vectors (`x-post-gate-vectors.json`, `x-post-lint-vectors.json`). Rules that only the Python side runs carry `"runtimes": ["py"]`. The gate defaults to enforce.
- Style (originals and quotes): lowercase slack style, no negations, no dashes, colons, parentheses, hashtags or emoji, no question ending, no headline prefix, no bare sentence plus link. Confidential terms are blocked everywhere (Project Dawn becomes "our recorder", Tantra becomes "Wellness", host names become "my server"). Replies stay under 280 characters. Originals and quotes may be long (`bird tweet --long`).
- Self-heal: a block is repaired in place. Deterministic fixes first, then up to three model rewrites (Claude subscription CLI, then Codex OAuth, no API key). Every number in a rewrite must appear in the evidence you pass. A slot failure (quiet hours, daily cap) is dropped, not reworded. A drop writes reasons, never the text, to `state/x_routines/hotquote/drops.jsonl`.
- Quotes: pass `source_post={"id", "author"}`. The quoted status URL becomes the last line. A launch or product is quoted and commented on from what we ran; an idea may become our own original in our own words.
- Content sources feed the core. The hot-post finder (`x-routines/xr_hotquote.py`, Hermes cron job `smm-agent-x-hotquote-source`) finds niche posts 3 to 12 hours old, matches them to first-hand evidence (`xr_evidence.py`), drafts, and calls `publish`. No evidence, no post.
- Guard: `x-routines/test_xr_no_direct_send.py` fails when a file sends to X without the core.
