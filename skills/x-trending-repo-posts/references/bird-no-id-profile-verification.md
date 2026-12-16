# bird no-ID profile verification

Session: 2026-04-30 repo-posting cron

## Trigger

`bird --chrome-profile "Profile 2" --plain tweet "$POST_TEXT"` exited non-zero with:

```text
[err] Failed to post tweet: Tweet created but no ID returned
```

This is ambiguous: X may have accepted the tweet server-side while `bird` failed to return the status ID.

## Safe handling

1. Do **not** retry blindly. A retry can double-post if the first request succeeded.
2. Check the profile timeline with the same Chrome profile:
   ```bash
   bird --chrome-profile "Profile 2" --plain user-tweets maxsagent
   ```
3. Search for an exact distinctive phrase from the attempted post:
   ```bash
   bird --chrome-profile "Profile 2" --plain search '"Deterministic orchestrator for coding agents"'
   ```
4. If neither command yields the post and a status URL, record `status=failed` in `~/.hermes/state/continuity/x_post_dedupe.jsonl` with the bird error and verification metadata.
5. Mention in continuity that an `attempted` row plus `failed` row may block the repo in future dedupe windows.

## Example outcome

For `sipyourdrink-ltd/bernstein`, profile timeline did not show the attempted post and exact search returned `No tweets found.` The run recorded a failed entry instead of retrying or claiming success.
