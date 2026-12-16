# Bird/X posting failures during repo-post cron runs

## Observed case: 2026-04-30 repo-post run

Candidate: `obra/superpowers` (`agenttool:obra/superpowers`)

Verified successfully before posting:
- GitHub API facts: MIT license, fresh GitHub-trending candidate, high stars/forks, recent updates.
- Raw README facts: agentic skills framework, workflow includes brainstorm → plan → TDD → subagent execution → code review.
- GitHub OG preview: `og:image` and `twitter:image` were present.
- Bounded hands-on check: cloned read-only into `/tmp/hermes-x-repo-eval-superpowers` and inspected repo layout/README/package; no global installs or daemon starts.

Post text was 269 chars and dedupe check allowed it. The run recorded `status=attempted` before calling `bird`.

`bird --chrome-profile "Profile 2" --plain tweet "$POST_TEXT"` failed with:

```text
[err] Failed to post tweet: Authorization: This request looks like it might be automated. To protect our users from spam and other malicious activity, we can't complete this action right now. Please try again later. (226) (226) | fallback: HTTP 503: {"errors":[{"message":"Over capacity","code":130}]}
```

Correct handling:
1. Do not claim the post was published.
2. Record `status=failed` in `~/.hermes/state/continuity/x_post_dedupe.jsonl` with bird status/output metadata.
3. Write continuity action/outcome entries as `failed` tied to the recurring X posting task.
4. Final user-facing line should say the post failed and include the actionable reason, not just a generic skip.
5. Do not immediately retry the same tweet blindly; X automation/rate/auth failures can worsen if hammered. Let the next run or a manual auth check decide.

## Why this matters

The repo-post workflow has two successful phases before publication: candidate verification and dedupe. A failure after `status=attempted` is still not a posted X item. Treat the posted status URL as the source of truth. If no usable status URL is parsed from bird output, record `failed` and report failure plainly.
