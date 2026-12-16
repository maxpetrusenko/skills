# Mozilla Prompt API no-ID failure (2026-04-30)

## Context

Hourly digest-to-X run selected the first fresh candidate from `/Users/maxsmacmini/.hermes/cron/output/3946ba7da037/2026-04-30_08-01-19.md`:

- title: `Mozilla's Opposition to Chrome's Prompt API`
- dedupe key: `aidigest:2026-04-30_08-01-19:hacker news:mozilla s opposition to chrome s prompt api`
- canonical source: `https://github.com/mozilla/standards-positions/issues/1213`

## What worked

Browser inspection confirmed the GitHub issue was primary/official enough for the news item and preview-friendly:

- `canonical`: `https://github.com/mozilla/standards-positions/issues/1213`
- `og:image`: GitHub opengraph image present
- `twitter:image`: GitHub opengraph image present
- `twitter:card`: `summary_large_image`

Grounding snippets on the issue included Mozilla marking the Prompt API `position: negative` and Jake Archibald's objection that it could calcify the web around one model's quirks, creating interoperability/updatability/neutrality risk.

Draft used exactly one URL on its own final line and was 209 chars:

```text
Mozilla marked Chrome's Prompt API as negative, arguing it could calcify the web around one model's quirks instead of interoperable browser behavior.

https://github.com/mozilla/standards-positions/issues/1213
```

Dedupe check allowed the post, and an `attempted` record was written before posting.

## Failure

`x_bird_post.py` returned:

```json
{
  "ok": false,
  "exit_code": 1,
  "url": null,
  "output": "source: Chrome profile \"Profile 2\"\n[err] Failed to post tweet: Tweet created but no ID returned"
}
```

Recovery checks:

```bash
bird --chrome-profile 'Profile 2' --plain whoami
# @maxsagent

bird --chrome-profile 'Profile 2' --plain user-tweets @maxsagent -n 10 --json
# no matching Mozilla/Prompt API tweet

bird --chrome-profile 'Profile 2' --plain search '"Mozilla marked Chrome'"'"'s Prompt API as negative" from:maxsagent' -n 5 --json
# []
```

Final handling: recorded dedupe `status=failed`, generic continuity attempt/outcome, and X continuity interaction/outcome with `engagement_outcome=verification_failed`. No posted URL was claimed.

## Reusable lesson

For no-ID posting failures, latest-timeline recovery alone is not quite enough. Run one exact account search too, then record the failed dedupe state as retryable if neither check recovers a status URL.
