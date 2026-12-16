# 2026-05-03 lets-connect batch/versioning note

## What changed

Max explicitly asked to preserve the current working lets-connect workflow before continuing. Future changes to this lane should snapshot the working script/auth/guard state first, not just patch in place.

Snapshot shape used successfully:

- directory: `~/.hermes/state/x-lets-connect-versions/<timestamp>/`
- copy in:
  - `~/.hermes/scripts/x_gstack_lane_controller_20260502.py`
  - `~/.hermes/scripts/gstack_refresh_maxs_agent_auth.sh`
  - `~/.hermes/scripts/x_visible_card_guard.py`
  - `~/.hermes/scripts/x_post_guard.py`
- include a manifest/checksum note when time allows

## Candidate selection clarification

For Search -> Latest on `lets connect`:

- Prefer AI/agents/builders/dev/SaaS contexts.
- Root posts: target mid-sized threads, roughly 3-100 replies.
- Replies: choose only very recent replies; the reply itself can have low reply count if it is contextual and clean.
- If the topical set is thin, ordinary recent `lets connect` posts are acceptable, but skip spam/giveaway/engagement-bait when obvious.

## Verification details that mattered

- `bird replies` does not accept `-n`; use `bird replies <url> --json` and filter locally.
- Verify each reply by reading the reply URL and checking:
  - `author.username == maxsagent`
  - final text ends with exactly `Let's connect.`
- Verify follows with:
  - `bird --chrome-profile 'Profile 3' --cookie-source chrome --plain following --user 2047489181425844224 --count 200 --json`

## Recovery pitfall

A deterministic Python runner crashed once after a successful browser post because its JSON result contained a non-serializable command object. Do not assume the post failed. First verify with `bird replies <target-url> --json`; if the reply exists, record both ledgers as sent and continue the batch with remaining targets.
