# Writing brain pages from article pipeline packages

Task shape: "write gbrain brain pages for the medium pipeline runs" → one page per real package at `manager/brain/max-private/media/<slug>.md`. Frontmatter: `type: project-memory`, `project: medium-articles`, `status`, `created`, `updated`, `summary`, `read_when`. Model pages on the existing `hermes-analyst-article-2026-08.md` (Article / Status / Key facts sections). Full brain-page conventions live in `gbrain:gbrain-write-ops` — incl. the YAML quoting pitfall and batch validation step.

## Which dirs qualify

Real pipeline package = has `overview.md` OR `state.json` OR `version.json` AND an article file (`article*.md`). Skip: `test-*` and `clawdbot-<long-digits>` test IDs, image-only dirs (e.g. `1280x720img`), stray files (`COMPARISON-*.md`), empty dirs (`user-request-*`), and article+images-only dirs with no overview/state/version (e.g. "Automate entire life claude code glm", "Ripple Plus..."). Never skip a dir just because a brain page might exist — check `manager/brain/max-private/media/` for the target slug first (leave pre-existing pages untouched).

## Status derivation map (read these artifacts, in priority order)

- **published** → `state.json` `state: published_verified` AND/OR `publish-proof.json` (`final_url`, `published_at`, `platform_id`, `tags_verified`, `member_only`, headings verified). Example: youtube-want-management-modern-life-iyuw2gmnvi (7c745f2188d8, 2026-08-14).
- **scheduled** → `version.json` `schedule{slot, mediumStoryId, editorUrl, tags, canonical}` + `approvals/*-approve-schedule.json` (decision: approved_for_schedule), or `schedule-proof.json` (`scheduled_date/time`, `schedule_proof`, `tags_verified`). Examples: youtube-google-interface-reality (slot 2026-08-17T11:00-04:00, story f862caa01415); youtube-ai-agent-loops — package holds ONLY `schedule-proof.json` (no article file): write the page from schedule-proof and mark final draft `not recorded`.
- **in_review** → overview `status:` like `v13_agent_workflow_review_ready_mini_claude_auth_blocked`, `evals/` present, no publish proof. Example: hermes-agent-control-room (also: external rating blocked by mini claude 401 auth — record the blocker, don't fake the rating).
- **drafted** → `overview.md` `published: false`, or no state at all (e.g. medicine-is-learning-to-listen: article-v1..v3 + sources only). 16 of 21 pages in the 2026-08-16 batch were drafted.
- **created date**: `overview.md` `created:` field if present; else earliest artifact timestamp (`version.json updatedAt`, `hosted-preview-manifest.json generatedAt`, `evidence.json verifiedAt`); else `not recorded` in frontmatter.
- Tags: scheduled/published runs carry verified tags in `version.json schedule.tags` / `schedule-proof.json tags_verified`; read_next + canonical links live there too.

## Pitfalls (all hit in the 2026-08-16 batch)

- **`overview.md published: true` WITHOUT publish-proof.json is a claim, not proof.** The Subscription Illusion: page status published but flagged "unverified, no publish-proof artifact". Same for a dir name suffixed "Posted" while overview says published: false (i-jailbroke...).
- **Overview tags are template-mislabeled on older server-pipeline runs.** there-financial-secrets and schreibe carried AI/ML/Productivity tags copied from another run's template. Don't trust tags from pre-2026 pipeline overviews; verify against content or mark unreliable.
- **Dir name ≠ content.** the-productivity-lie-why-your-to-do-list-is-making contained only the Mount Kailash article (misplaced copy). Grep the final draft's H1 before trusting the dir slug's topic.
- **Final draft = highest `article-vN.md`** (article-medium.md is the Medium-formatted twin). Compute word count from the file (`len(text.split())`), not overview.md word_count (stale or pre-refinement).
- **No-article scheduled packages exist** (ai-agent-loops): don't refuse to write; use schedule-proof.json and mark missing fields `not recorded`.
- Some dirs have spaces/hash prefixes ("# I Jailbroke...", "The Subscription Illusion") — kebab-case the dir name for the page filename so lookup is 1:1 by directory.

## Batch + verify pattern (the way it ran)

1. One execute_code pass: per-dir file listing → targeted reads of `overview.md`, `version.json`, `state.json`, `*-proof.json`, `approvals/*.json`, `workflow.json` (truncate each read ~2.5KB to bound context).
2. Compose ALL pages in one script; write each via `write_file`.
3. Validate every `*.md` in the target dir: regex `^---\n(.*?)\n---` + `yaml.safe_load`, require keys type/project/status/created/updated/summary/read_when. Two pages failed on unquoted `: ` in summary — quote and re-validate to 100%.
