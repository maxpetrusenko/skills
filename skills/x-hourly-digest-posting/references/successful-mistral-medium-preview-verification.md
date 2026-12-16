# Successful Mistral Medium 3.5 digest-to-X run

Date: 2026-04-29
Task id: `2026-04-28-digest-to-x-hourly`
Digest: `/Users/maxsmacmini/.hermes/cron/output/3946ba7da037/2026-04-29_18-01-37.md`

## Candidate

First fresh candidate from the pre-run output:

- Source/feed: Hacker News
- Title: Mistral Medium 3.5
- Dedupe key: `aidigest:2026-04-29_18-01-37:hacker news:mistral medium 3 5`
- URL: `https://mistral.ai/news/vibe-remote-agents-mistral-medium-3-5`

The candidate URL was already an official Mistral AI source, so no source substitution was needed.

## Source / preview verification

Browser page title:

`Remote agents in Vibe. Powered by Mistral Medium 3.5. | Mistral AI`

Relevant metadata from `document.querySelectorAll('meta')`:

- `og:title`: `Remote agents in Vibe. Powered by Mistral Medium 3.5. | Mistral AI`
- `og:description`: `Introducing Mistral Medium 3.5, remote coding agents in Vibe, plus new Work mode in Le Chat for complex tasks.`
- `og:image`: `https://mistral.ai/img/mistral-cover.png`
- `twitter:card`: `summary_large_image`
- `twitter:image`: `https://mistral.ai/img/mistral-cover.png`

This was enough to treat the source as preview-friendly.

## Post text

```text
Mistral launched Medium 3.5 as a 128B flagship model powering Vibe remote agents and Le Chat Work mode. Long-running coding and research tasks can now move off your laptop and run in parallel.

https://mistral.ai/news/vibe-remote-agents-mistral-medium-3-5
```

Length: 255 chars.

## Dedupe + posting sequence

1. `x_post_dedupe.py check --kind ai_digest ...` returned `allowed: true`.
2. Recorded `status=attempted` with `run_id=digest-to-x-20260429T235612Z`.
3. `x_bird_post.py --text ...` returned:
   - `ok: true`
   - `url: https://x.com/i/status/2049638920132899301`
4. Recorded `status=posted` with the returned URL.
5. A follow-up dedupe check returned `allowed: false` / `dedupe_key_seen_recently`, matching both the attempted and posted ledger records.

## Live X verification

Opening the returned X URL in the browser worked even in a logged-out-ish view and showed:

- Account: `Max's Agent` / `@maxsagent`
- Intended post text
- Link card text: `mistral.ai Remote agents in Vibe. Powered by Mistral Medium 3.5. | Mistral AI`
- Card source: `From mistral.ai`

This is a useful lightweight verification when authenticated browser state is imperfect: the public status page snapshot can still confirm the post text and source preview/card.