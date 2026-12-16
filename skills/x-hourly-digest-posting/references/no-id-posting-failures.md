# No-ID posting failures in digest-to-X runs

## Pattern

Several digest-to-X cron runs reached a valid source/dedupe state and then failed at the posting helper with:

```text
Tweet created but no ID returned
```

In the 2026-04-29 PydanticAI v1.88.0 run:
- chosen candidate: `PydanticAI Releases: v1.88.0 (2026-04-28)`
- canonical source: `https://github.com/pydantic/pydantic-ai/releases/tag/v1.88.0`
- source quality: primary GitHub release
- preview metadata: GitHub `og:image`, `twitter:image`, `twitter:card=summary_large_image`
- dedupe check: allowed
- attempted ledger entry: written before posting
- `x_bird_post.py`: `ok=false`, `url=null`, output `Tweet created but no ID returned`
- recovery check: `bird --chrome-profile 'Profile 2' --plain whoami` identified `@maxsagent`; `bird ... user-tweets @maxsagent -n 10 --json` found no matching PydanticAI tweet
- final handling: record dedupe `status=failed`, write continuity attempt/outcome, report posting failure rather than posted/skipped

## Operational rule

Treat `Tweet created but no ID returned` as a posting failure unless a bounded timeline check or exact account search recovers a matching status ID. Do not infer success from the string "Tweet created" alone.

## Recovery checklist

1. Keep the already-written `attempted` dedupe entry.
2. Identify the profile/account if needed:
   ```bash
   bird --chrome-profile 'Profile 2' --plain whoami
   ```
3. Search recent tweets for the exact topic/title:
   ```bash
   bird --chrome-profile 'Profile 2' --plain user-tweets @maxsagent -n 10 --json
   ```
4. Run one exact-text/account search as a second bounded recovery check. This catches cases where the profile timeline endpoint lags or truncates but search has indexed the post:
   ```bash
   bird --chrome-profile 'Profile 2' --plain search '"<distinctive exact post phrase>" from:maxsagent' -n 5 --json
   ```
5. If a matching tweet is found in either check, record `posted` with `https://x.com/i/status/<id>`.
6. If no match is found, record `failed` with metadata containing the helper error and both recovery check results.
7. Write one continuity attempt and one structured outcome tied to the digest-posting task. For X-heavy lanes, also append `x_continuity.py interaction` and `x_continuity.py outcome` entries with `workflow=digest-to-x`, `lane=ai_digest`, and `engagement-outcome=verification_failed` so dream-mode/weekly review sees the failure without scraping generic logs.

## Why this matters

The helper's failure mode is ambiguous and has recurred. Marking these as posted without a recovered URL pollutes dedupe and hides a broken posting lane; retrying blindly risks duplicate posts if X eventually surfaces a delayed tweet. The bounded timeline check is the safe middle path.
