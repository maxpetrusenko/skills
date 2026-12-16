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
- If the pre-run/selector says there are no fresh digest-derived candidates after dedupe, stop immediately: do not inspect sources, draft copy, run `x_post_dedupe.py check`, or call the post helper. There is no remaining candidate/dedupe key to check. Record the skip in the continuity layer if configured, then report the no-fresh result plainly.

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

## Verification

A run counts as successful when all of these are true:
1. the candidate source has a canonical/primary URL and preview-friendly metadata (`og:image` or `twitter:image`); browser console metadata inspection is a fast way to verify this when the page loads cleanly
2. one post appears on X
3. the post contains the source URL
4. the returned X status URL opens and shows the intended text plus a source preview/card. For successful posts, do this browser check when feasible; do not rely only on `x_bird_post.py` JSON if a live-page verification is cheap. If the first X navigation shows only the unauthenticated login/sign-up shell or a loading conversation, take a second/full snapshot before calling verification failed; public status pages can hydrate the post and card after the initial shell.
5. the dedupe ledger records the item as posted
6. a second invocation skips that same item. `x_post_dedupe.py check` may exit nonzero (observed exit code 2) when it correctly blocks a duplicate, so treat the JSON `allowed: false` / `reason: dedupe_key_seen_recently` as the verification signal rather than letting `set -e` misclassify it as a failed run.

For cron runs, do not rely on ambient `HERMES_SESSION_ID` in helper metadata; it may point at another scheduled job. Use explicit `--task-id`/`--run-id` in the dedupe ledger and explicit `--session-id` for continuity commands so the audit trail stays tied to the actual digest-posting run. Note that `x_post_dedupe.py record` currently has no `--session-id` flag, so its `session_id` field may still inherit unrelated cron context; treat `run_id` + `task_id` as the authoritative linkage for digest-posting records unless the helper is extended.

Avoid calling `continuity_log.py status` during an otherwise normal posting run just to feel verified. On this machine it can infer/report a fresh `current_session` pointer after you already closed the explicit session, which adds noise to continuity review. If you need verification, read the explicit session/task files you just wrote and verify the dedupe ledger/post URL instead.

## Error handling

If `x_bird_post.py` returns JSON with `ok=false`, do not infer a post URL and do not mark the item as posted. Record a `failed` dedupe entry with the error text, add continuity attempt/outcome entries, and report the failure plainly. Known transient/platform failures include X automation/spam check `226`, X daily Tweet/message limit `344`, fallback HTTP `503 Over capacity`, and `Tweet created but no ID returned`; these are posting failures, not weak-source failures or successful duplicate skips. Current helper behavior observed 2026-04-30: because the required pre-post `status=attempted` record is itself considered by `x_post_dedupe.py check`, a later `status=failed` record does **not** make the item retryable; a re-check can return `allowed:false` / `dedupe_key_seen_recently` matching the attempted record. Do not write task notes claiming automatic retryability unless you have re-checked the helper behavior or changed the helper to ignore superseded attempted records. For the no-ID case, first identify the posting account with `bird --chrome-profile 'Profile 2' --plain whoami` if it is not already known, then run a bounded `bird --chrome-profile 'Profile 2' --plain user-tweets @<account> -n 10 --json` retry plus an exact search such as `bird --chrome-profile 'Profile 2' --plain search '"<distinctive phrase>" from:<account-without-at>' --json` to check whether the tweet actually appeared. Run this recovery before writing the final continuity attempt/outcome when possible, so the first task log entry says whether a matching tweet/status URL was recovered. If no matching tweet/status URL is recovered, keep the dedupe result failed, record the profile/search result in metadata/continuity, and do not claim a posted URL. If recovery is done after an initial failure log, patch the task/session notes before closing so future readers do not have to reconstruct the result from `/tmp` artifacts. See `references/no-id-posting-failures.md` for a concrete failure transcript and recovery checklist. See `references/openai-goblins-no-id-failure.md` for a later digest run where an official OpenAI source was preview-verified despite browser Cloudflare via terminal HTML metadata fetch, but posting still failed with `Tweet created but no ID returned` and the latest-tweets recovery check found no matching post. See `references/mozilla-prompt-api-no-id-failure.md` for the updated no-ID recovery pattern that adds an exact `bird search '"<phrase>" from:maxsagent'` check and X continuity ledgers before recording a retryable failed state. See `references/llama-cpp-no-id-recovery-2026-04-30.md` for the llama.cpp b8981 run where GitHub release preview metadata was valid, posting returned no ID, and both @maxsagent recent tweets plus exact search found no match.

See `references/no-fresh-after-dedupe-skip.md` for the correct no-op cron path when the pre-run selector reports no fresh digest-derived candidates after dedupe: no source inspection, no post-dedupe check, no post helper call, but explicit continuity/X skip logging if requested.

When capturing `x_bird_post.py` output with `| tee`, use `set -o pipefail` or ignore the shell pipeline status and parse the saved JSON. Without `pipefail`, `tee` can make the command exit `0` even when the helper reports `ok=false` / `exit_code=1`. The authoritative success condition is still JSON `ok=true` plus a non-null `url`. See `references/huggingface-eval-post-226-tee-pipefall.md` for the transcript that exposed this pitfall.

See `references/successful-cloudflare-preview-verification.md` for a concrete successful run transcript: official source metadata check, attempted/posted dedupe records, returned X status URL, browser verification of the live preview card, and the expected post-recording dedupe re-check (`allowed=false`, exit code 2).

See `references/successful-mistral-medium-preview-verification.md` for a clean official-source run where the first candidate was already primary, exposed both `og:image` and `twitter:image`, posted successfully, and the public X status page snapshot confirmed the link card even without relying on a fully authenticated browser view.

See `references/successful-together-deepseek-preview-verification.md` for a successful Together AI run: official source metadata check with `og:image`, compact 264-character copy, attempted/posted dedupe records, public X preview-card verification, and continuity cleanup for placeholder session sections plus stale recurring task status.

See `references/github-repo-preview-x-226-failure.md` for a GitHub repo source that was primary and preview-friendly via `opengraph.githubassets.com` `og:image`/`twitter:image`, but posting failed with X 226 + fallback 503. Treat this as a posting-lane failure: record attempted + failed, do not infer a post URL, and re-check helper behavior before claiming retryability because attempted records may now duplicate-block the item.

See `references/huggingface-eval-post-226-tee-pipefall.md` for an official Hugging Face source that verified cleanly but failed at posting with X 226 + fallback 503, plus the shell-pipeline pitfall where `| tee` masked the helper's nonzero internal result unless JSON was parsed.

See `references/granite41-daily-limit-344.md` for a preview-friendly Hugging Face/IBM Granite source where dedupe allowed the post but X returned daily Tweet/message limit `344`. Correct handling: record attempted + failed, do not invent a URL, and check whether the attempted record now blocks future retries before saying the item will retry after the limit resets.

If a candidate is skipped as a weak source (for example, no `og:image`/`twitter:image` and no better primary source can be verified), do not leave only a `failed` dedupe record: `x_post_dedupe.py check` ignores `failed`, so the same weak item can be requeued every hour. Also write a companion `duplicate_blocked` record with `meta.reason=skipped_weak_source_block_future_repeats`, then re-run `x_post_dedupe.py check` once to verify it now returns `allowed: false` / `dedupe_key_seen_recently`. Mention this companion record in the task attempt notes so future readers do not mistake it for a successful duplicate post.

If the chosen source page is official but lacks OG/twitter image metadata, look for an equally primary preview-friendly source for the same item before skipping. For model releases, the Hugging Face model page often has `twitter:image`/`og:image` even when a project announcement page is text-only. For GitHub repo releases, inspect the page metadata before assuming the release page is too text-only: GitHub release pages commonly expose `twitter:card=summary_large_image` plus `twitter:image`/`og:image` from `opengraph.githubassets.com`, which is preview-friendly enough when the release itself is the primary source. For Simon Willison `llm` release notes specifically, the digest/blog URL may lack preview image metadata but link directly to the exact GitHub release; inspect and prefer that GitHub release before classifying the item as weak-source. See `references/simon-llm-github-release-source-swap-2026-04-30.md`.

## Pitfalls

- Posting without the URL can lose the X preview card.
- Running multiple overlapping cron jobs can double-post or create confusing race conditions.
- Recording dedupe after posting is necessary, but verify the recorder cannot silently fail.
- Do not mark `attempted` as success; only `ok=true` from the post helper plus a returned post URL should become `posted`.
- Do not post more than one digest item per run unless the user explicitly wants a burstier lane.
