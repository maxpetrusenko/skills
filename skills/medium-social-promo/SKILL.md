---
name: medium-social-promo
description: "Use when drafting X/LinkedIn posts from Max's Medium feed."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [medium, x, twitter, linkedin, social-media, cron, drafting]
    related_skills: [x-social-workflows, x-social-media-ops]
---

# Medium Social Promo (draft lane)

## Article boundary

This skill drafts social posts from an already published or selected Medium article.
It does not generate, revise, or reformat the article body. If the request includes
article copy, route that work to `medium-article-from-source` and read the shared
framework at `Path.home() / "Desktop/Projects/medium-automation/FRAMEWORK.md"` in
full before writing. The framework owns article research, prose, title/subtitle,
formatting, and semantic review; this skill only turns verified article material
into draft X and LinkedIn copy.

## Overview

Recurring cron class that turns Max's Medium feed (`https://medium.com/feed/@max.petrusenko`) into draft X + LinkedIn posts. Two variants share one state file:

- `medium-new-article-social-draft` — drafts when a new article appears since the last check.
- `medium-older-article-social-draft` — evergreen resurfacing: pick ONE older article not drafted in the last 45 days, favoring durable technical value.

**This lane is draft-only.** Never publish, never call bird tweet, never post to LinkedIn, never mutate social accounts. The deliverable is drafts + a state record, and a report containing title, canonical URL, original publish date, why-now, and both drafts.

## Sibling publish lane (different skill, do not confuse)

The *publishing* counterparts are `medium-new-article-share` and `medium-older-article-share`, driven by `~/.hermes/scripts/medium-share/run.py` — not by this skill. When one of those shows `Script exited with code 1`, do not treat it as a draft-lane fault and do not re-draft. Read the trailing JSON instead: the post usually published (`status: published`, `ok: true`) and the non-zero exit comes from the trailing LinkedIn first-comment step.

- Separate the failure stages: `post_targets.first_comment_error` = `LinkedIn (Personal) API error 403` proves the direct API comment request was denied; `browser fallback: post page did not render enough to confirm ownership (after 3 attempt(s))` proves browser ownership verification failed. Neither establishes the other's cause. A wrong browser identity is a separate guard refusal; restoring it does not prove the API permission is repaired.
- `run.py` returns `1 if bad else 0`, so a `reply_error` alone does NOT set bad; the exit 1 comes from the explicit `--reply-error` recovery path. Check which branch fired before blaming publish.
- `Not enough permissions to access: partnerApiSocialActions.CREATE` is a LinkedIn permission/product mismatch, not a transient fault: the permission string carries the API version (`...CREATE.20260401`), and social-poster sends `LinkedIn-Version: 202604` by default. Diagnose the app's granted products against that pair before assuming the app is broken. Inside a run it is permanent, but `outbox.reply_state` counts attempts (`REPLY_MAX_ATTEMPTS=8`) without checking retryability, so each affected article burns eight comment attempts and keeps the weekly job red. Record one blocker, do not retry the comment, and never re-publish the post to clear it.
- Verify the live post independently, then treat first-comment completion as unverified until an exact author/body/URL readback settles it. `has_first_comment: true`, an empty `reply_id`, or an ownership-verification error alone proves neither presence nor absence. Inspect existing comments before any comment-only repair so a landed-but-unverified comment is not duplicated. Never re-publish to "fix" a comment.
- **The browser fallback can be logged into the WRONG account** (2026-11-23: chrome-work 9334 authenticated as `maxs-agent-695bb1419`, so the public comment rendered as "maxs agent" while `me_link=True` still passed — that check only proves *a* profile link exists, not that it is Max's). `mshare/linkedin_comment.py` now asserts `session_identity()` (poll `/in/me/` until the URL's slug stops being `me`, then require `max-petrusenko-40574b4a`) and refuses with `browser session identity is '<slug>', not 'max-petrusenko-40574b4a' (wrong LinkedIn account); refusing to comment` before navigating to the post. A refusal of that kind is a browser-session problem, NOT a selector/UI problem: re-login the lane browser, never retry-forever. Ownership-verify failures on a comment that *did* land should also prompt an identity check before chasing renders.

## State file

`~/.hermes/state/medium-social-promo/state.json`

Schema has drifted across runs — older runs used `history[]` with `drafted_at` / `last_evergreen_draft` / `last_seen_newest`; current shape uses `records[]` with `draft_timestamp` and `status`. **Append records; never overwrite prior history** — prior drafts are the dedupe ledger and live in both the state file and session history (check `session_search` when the state file looks thin).

Record shape for an evergreen suggestion:

```json
{
  "guid": "https://medium.com/p/<id>",
  "title": "<title>",
  "url": "<canonical url, ?source= stripped>",
  "pubDate": "Wed, 18 Mar 2026 20:04:40 GMT",
  "pubDateIso": "2026-03-18T20:04:40Z",
  "draft_timestamp": "<now ISO>",
  "status": "evergreen_draft_suggested"
}
```

## Workflow

1. Fetch and parse the RSS feed. ~10 items; fields are `title`, `description`, `link`, `guid`, `category[]`, `pubDate`. **The feed has NO `content:encoded`** — `description` is only a one-line summary, so grounding requires fetching the article page itself.
2. Read state.json; compute the 45-day window; exclude GUIDs drafted within it (state records + session history).
3. Select: older pubDate + durable technical value (RAG, AI engineering, security/devops, agent tooling rank above science/human-interest). One article per run.
4. Ground the social draft by fetching the article page — Medium serves a Cloudflare "Attention Required" wall to curl AND headless browser. Use scrapling MCP `stealthy_fetch` with `solve_cloudflare: true`; the member-only preview text (thesis, definitions, examples) can support a fresh social angle, but never treat it as permission to invent or revise article claims. Do not keep retrying curl/browser.
5. Draft X post: short evergreen hook, line-broken sentences, **weighted ≤ 280 chars — URL counts as ~23 chars** (t.co behavior). Verify with `len(text.replace(url, "x"*23))`; a 456-raw-char draft can still be 376 weighted and needs trimming.
6. Draft LinkedIn (~1,000 chars): the lesson that aged well, why it matters now, one concrete takeaway, canonical URL.
7. Write the state record (append), then report: selected title, canonical URL, original pub date, why-now, X draft, LinkedIn draft, state path. If every item was drafted recently, report a clean no-op.

## Pitfalls

- Medium = Cloudflare wall for curl AND headless browser; retrying them wastes time. Go straight to scrapling `stealthy_fetch` + `solve_cloudflare: true`.
- RSS `description` is a one-liner; never draft from the feed alone — fetch the article page for grounding.
- X drafts over 280 **weighted** chars get trimmed; raw length lies. URL ≈ 23 chars.
- State schema drifted across runs; append, don't replace; prior drafts may exist only in session history.
- Draft-only lane: no publish, no bird, no LinkedIn mutation, no account writes, ever.

## References

- `references/medium-share-engine.md` — the medium-share engine (detect, friend link, DeepSeek captions + judge, cards, package, run log). Prefer it over hand-drafting; still draft-only.
- `references/x-medium-evergreen-resurfacing.md` — full recipe for the older-article evergreen run (fetch, dedupe, selection, Cloudflare workaround, char counting, state write).
