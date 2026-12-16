# Social Poster Medium Daily Audit

Use this when a scheduled daily digest asks for Social Poster / Medium package state without mutating Medium.

## Read-only scope

- Do not publish, schedule, edit, paste into, or otherwise mutate Medium from the digest.
- Treat Medium-visible UI proof as evidence, not permission to click anything.
- Report exact article slug, Medium URL if known, current title, proposed/approved title, and next action.

## Fast local inspection path

1. Check Social Poster DB queue/schedule tables before claiming scheduled posts exist:
   - `data/social-poster.db`
   - useful tables: `posts`, `post_targets`, `schedules`, `pipeline_runs`, `reply_candidates`, `drip_queue`, `approval_requests`, `blog_automation_posts`, `blog_automation_runs`.
2. Check article workspace state:
   - `data/article-workspace/youtube-medium-playlist-state.json`
   - `data/article-workspace/articles/*/workflow.json`
   - `data/article-workspace/articles/*/article-medium.md`
   - `data/article-workspace/articles/*/evals/title*.json`
3. Compare three title/subtitle surfaces:
   - approved local package metadata in `workflow.json` or title eval artifacts;
   - Medium-visible proof in `workflow.json.mediumDraft.*` or `mediumSchedule.*`;
   - current `article-medium.md` heading/subtitle, which can go stale after review.
4. Flag weak gates:
   - soft metaphor-only or generic poetic titles;
   - translated-original-title policy violations;
   - missing canonical `evals/title-vN.json` for the chosen version;
   - chosen candidate below the configured title/subtitle gate;
   - `consensusStatus` or review status showing Max reopened review;
   - public preview deploy blockers that prevent approval.
5. If the monitored YouTube playlist has only already packaged videos, report the blocked/no-new-source state from the run-level package instead of generating filler work.

## Reporting shape

Use a compact table:

| slug | Medium URL | current title | proposed/approved title | issue | next action |
| --- | --- | --- | --- | --- | --- |

Keep this section factual and operator-useful. If there is no Medium draft URL, say `none valid`; do not infer one.