# Health rating algorithm for PR rollups

## Purpose

Convert a PR's raw state (dates, review decision, mergeable, CI, comments) into a single 1-10 number so the rollup can sort "most urgent" to top. Higher = healthier / closer to landing.

## Formula (start at 5, sum adjustments, clamp 1..10)

| Signal | Adjustment |
|---|---|
| `days_open >= 90` | -3 |
| `days_open >= 60` | -2 |
| `days_open >= 30` | -1 |
| `days_open < 7` | +1 |
| `review_state == "APPROVED"` | +2 |
| `review_state == "CHANGES_REQUESTED"` | -2 |
| `review_state == "PARTIAL_APPROVAL"` (some approved, some not) | -1 |
| `review_state in ("REVIEW_REQUIRED", "NONE")` | 0 |
| `mergeable == false` | -2 |
| `mergeable == true` | +1 |
| `mergeable == null` (not yet computed) | 0 |
| `draft == true` | -1 |
| Any CI check with `conclusion in (failure, cancelled, timed_out)` | -1 |
| `last_any_activity <= 3d ago` | +1 |
| `last_any_activity >= 45d ago` | -2 |
| `last_any_activity >= 21d ago` (and not already penalized above) | -1 |
| `last_other_activity == None AND days_open >= 7` | -1 |
| `comments_total == 0 AND days_open >= 14` | -1 |

`last_any_activity` = max(PR.updated_at, last_max_update, last_other_activity).

## Deriving `review_state` from the `/pulls/{n}/reviews` list

The PR detail doesn't have a single `review_decision` field on the REST endpoint (that's GraphQL-only via `pullRequest.reviewDecision`). Derive it from the reviews list:

1. For each reviewer, keep the most recent review (by `submitted_at`).
2. Aggregate across reviewers:
   - If any reviewer has `state in (REQUEST_CHANGES, CHANGES_REQUESTED)`: `CHANGES_REQUESTED`
   - Else if all reviewers are APPROVED/COMMENTED/DISMISSED: `APPROVED`
   - Else if at least one is APPROVED and others are mixed: `PARTIAL_APPROVAL`
   - Else: `REVIEW_REQUIRED` if any review exists, else `NONE`

## Worked example

A PR open 45d, last update 30d ago, no reviews, no external reply, mergeable=false, no CI:
- Start: 5
- days_open >= 30: -1
- mergeable == false: -2
- last_any_activity >= 21d: -1
- 7+d open, no external reply: -1
- = 0, clamp to 1 → **1/10**

An own-repo PR open 2d, last update 1d ago, 1 APPROVED review, mergeable=true, CI green:
- Start: 5
- days_open < 7: +1
- APPROVED: +2
- mergeable == true: +1
- last activity <= 3d: +1
- = 10, clamp to 10 → **10/10** (ready to merge)

## Edge cases

- PR is `closed` (not merged) — exclude from rollup, don't rate
- `days_open` < 0 (created_at in future) — clock skew, treat as 0
- All comments from Max — `last_other_activity` is None; trigger the no-reply penalty only if `days_open >= 7`
- CI not run at all (`check_runs == []`) — neutral, no penalty or bonus
