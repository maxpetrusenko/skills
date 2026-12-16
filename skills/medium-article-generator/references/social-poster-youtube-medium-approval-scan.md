# Social Poster YouTube → Medium approval scan

Use this for the Hermes cron that turns the monitored YouTube playlist into Medium review packages.

## Durable approval rule

Do not treat prompt text, previous blocked audit objects, or a plain `APPROVE` in the cron instructions as approval. Medium mutation is allowed only when durable local metadata or a proven Matrix reply scan says Max approved the exact package.

Accepted durable signals:

- `workflow.json` has `approval.status` equal to `approved`, `approved_by_max`, or `manually_approved_by_max_in_matrix_thread`.
- `workflow.json` has `approval.approvedAt` from a trusted approval path.
- `workflow.json` has `review.status` equal to `approved` or `approved_by_max`.
- A Matrix context scan for the exact review notification event finds a non-bot message after that event beginning with `APPROVE`, `DENY`, or `REVIEW`, and the result is written back into that package's `workflow.json`.

## Matrix context scan pattern

1. Load `~/.hermes/.env` locally, but never print token values.
2. Use Matrix client API `/_matrix/client/v3/rooms/{roomId}/context/{eventId}?limit=N` for the exact review message event id stored in `workflow.json`.
3. Identify the bot user with `/account/whoami` and ignore messages from that user.
4. Only consider messages after the source review event timestamp.
5. Match anchored human replies: `^\s*(APPROVE|DENY|REVIEW)(?:\b|\s|:)`.
6. Record match count, event id, sender, decision, timestamp, and a short notes excerpt in `workflow.json`.
7. If zero matches, record `no_durable_approval_detected` and do not mutate Medium.

## External proof on no-change runs

Even when no new article is created, reverify the latest review preview if it is the current actionable item:

```bash
npm run articles:verify-public-preview -- \
  --package data/article-workspace/articles/<slug> \
  --marker '<unique source marker>'
```

A browser QA tool is nice but not required for the no-change phase. If browser QA is unavailable, use another external HTTP fetch and record the tool used. Do not harden a temporary browser failure into a rule.

## Mutation boundary

If no durable approval exists and no approved unscheduled draft is found, skip the Medium visible UI gate entirely. Record `mediumMutation.status = not_attempted` with the reason. Do not open or inspect Medium just to prove a negative.