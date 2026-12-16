---
name: x-hourly-digest-posting
description: Post one item per run from a latest Telegram/AI digest to X on an hourly cadence, with dedupe and preview-friendly source URLs.
version: 1.0.0
author: Hermes Agent
license: MIT
---

# X hourly digest posting

Use this when:
- a Telegram or markdown digest already exists
- you want to drip selected links onto X instead of bulk-posting
- you need reliable dedupe across runs
- you want link previews/unfurls on X

## What this workflow solved

A live 2026-04-28 run established a workable pattern for turning the latest Telegram AI digest into an hourly X posting lane:
1. read the latest digest file
2. select at most 1 postable item per run
3. include the canonical/source URL directly in the tweet text so X can unfurl the preview image/card
4. record the post in a local dedupe ledger so the same digest item is not reposted
5. stagger the cron minute away from other active automation jobs

## Recommended cadence

Prefer `55 * * * *` for the X posting job when other automations already run near `:00`, `:15`, or `:45`.

Why:
- avoids top-of-hour collisions
- leaves room for digest generation upstream
- keeps the posting lane away from notification triage jobs

## Core pattern

1. Upstream digest generator writes a stable digest artifact.
2. Posting script reads the latest digest and resolves the matched source item.
3. Compose a short X post with the source URL included.
4. Post at most one item per invocation.
5. Record success in a dedupe ledger.
6. Skip already-posted items on future runs.
7. If the pre-run/selector says there are no fresh digest-derived candidates after dedupe, stop immediately: do not inspect sources, draft copy, or call the post helper. Record the skip in the dedupe/continuity layer if configured, then report the no-fresh result plainly.

## Dedupe pattern

Use a stable dedupe key built from:
- digest timestamp or file id
- source/feed name
- normalized item title

Example shape:
```text
aidigest:2026-04-28_08-02-16:hacker news:who owns the code claude code wrote
```

Record enough metadata to audit later:
- canonical URL
- title
- posted text
- post URL
- task/job id
- digest filename
- source/feed name

## Posting rules that mattered

Include the source URL in the final X post text. Do not rely on a hidden metadata field or internal reference if you want X preview cards to appear.

Prefer a direct official or primary source over commentary/aggregation links when possible. If the digest item points to a blog, Substack, or recap, do a quick source check first using gstack/browser-style research by default, and swap to the upstream source when it better represents the news and still preserves a preview card. web_search is allowed as a fallback tool when browser-first lookup is blocked or inefficient; it should not be the first move when better contextual browser options exist.

For formatting, keep the commentary text compact and put the full URL on its own final line so the post breathes and the link is easy to scan.

If you cannot find a solid source with a real preview/OG image, skip the item instead of posting a weak link.

## Scheduler hygiene

If replacing an older posting lane:
- create the new hourly job first
- verify one real post succeeds
- then pause the older overlapping job so both do not compete

## Example local components from the working run

The live setup used these local helpers:
- `~/.hermes/scripts/x_digest_from_latest_telegram_digest.py`
- `~/.hermes/scripts/x_bird_post.py`
- `~/.hermes/scripts/x_post_dedupe.py`

The exact script names are local details; the reusable part is the split:
- digest reader/selector
- X post helper
- dedupe recorder

## Operational notes

- Keep API credentials parked separately from the posting logic. Storing creds in Doppler is fine; do not switch production posting over to new creds until explicitly intended.
- Expect occasional stray test posts during hardening. Clean them up after verification.
- If the browser lane is flaky for cleanup/deletion, do not confuse that with the posting lane being broken.
- If web_extract/web_search are unavailable, use terminal-based HTML inspection/search as a fallback before giving up: fetch the candidate with Python urllib to inspect title/OG tags, then query DuckDuckGo HTML (`https://duckduckgo.com/html/?q=...`) for official sources. If a major official source blocks both browser and urllib (e.g. Cloudflare/403 on OpenAI pages), check any official RSS/feed endpoint if known (for OpenAI, `https://openai.com/news/rss.xml` is accessible and confirms titles/descriptions/dates/source URLs), then try the Jina reader form `https://r.jina.ai/http://https://<url>` to verify title/body from the official URL before deciding. Still skip if no primary source with credible preview metadata is found; feeds/Jina verify source/content, not necessarily OG image metadata.
- OpenAI pages can show a Cloudflare challenge in browser/gstack while still returning full HTML with `og:image`/`twitter:image` to a simple `urllib.request` fetch using a normal User-Agent. Treat the browser challenge as a retrieval-path failure, not a source-quality failure; rotate to direct HTML/RSS/Jina checks before skipping.

## Verification

A run counts as successful when all of these are true:
1. the candidate source has a canonical/primary URL and preview-friendly metadata (`og:image` or `twitter:image`); browser console metadata inspection is a fast way to verify this when the page loads cleanly
2. one post appears on X
3. the post contains the source URL
4. the returned X status URL opens and shows the intended text plus a source preview/card
5. the dedupe ledger records the item as posted
6. a second invocation skips that same item

For cron runs, do not rely on ambient `HERMES_SESSION_ID` in helper metadata; it may point at another scheduled job. Use explicit `--task-id`/`--run-id` in the dedupe ledger and explicit `--session-id` for continuity commands so the audit trail stays tied to the actual digest-posting run. Note that `x_post_dedupe.py record` currently has no `--session-id` flag, so its `session_id` field may still inherit unrelated cron context; treat `run_id` + `task_id` as the authoritative linkage for digest-posting records unless the helper is extended.

## Error handling

If `x_bird_post.py` returns JSON with `ok=false`, do not infer a post URL and do not mark the item as posted. Record a `failed` dedupe entry with the error text, add continuity attempt/outcome entries, and report the failure plainly. Known transient/platform failures include X automation/spam check `226`, X daily Tweet/message limit `344`, fallback HTTP `503 Over capacity`, and `Tweet created but no ID returned`; these are posting failures, not weak-source failures or successful duplicate skips. For the no-ID case, first identify the posting account with `bird --chrome-profile 'Profile 2' --plain whoami` if it is not already known, then run a bounded `bird --chrome-profile 'Profile 2' --plain user-tweets @<account> -n 10 --json` retry to check whether the tweet actually appeared. If no matching tweet/status URL is recovered, keep the dedupe result failed, record the profile-check result in metadata/continuity, and do not claim a posted URL. See `references/no-id-posting-failures.md` for a concrete failure transcript and recovery checklist.

If the chosen source page is official but lacks OG/twitter image metadata, look for an equally primary preview-friendly source for the same item before skipping. For model releases, the Hugging Face model page often has `twitter:image`/`og:image` even when a project announcement page is text-only. For GitHub repo releases, inspect the page metadata before assuming the release page is too text-only: GitHub release pages commonly expose `twitter:card=summary_large_image` plus `twitter:image`/`og:image` from `opengraph.githubassets.com`, which is preview-friendly enough when the release itself is the primary source.

## Pitfalls

- Posting without the URL can lose the X preview card.
- Running multiple overlapping cron jobs can double-post or create confusing race conditions.
- Recording dedupe after posting is necessary, but verify the recorder cannot silently fail.
- Do not mark `attempted` as success; only `ok=true` from the post helper plus a returned post URL should become `posted`.
- Do not post more than one digest item per run unless the user explicitly wants a burstier lane.
