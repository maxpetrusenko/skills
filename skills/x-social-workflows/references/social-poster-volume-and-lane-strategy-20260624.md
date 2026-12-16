# Social Poster volume + lane strategy (2026-06-24)

Use this reference when Max asks to reduce Social Poster volume, redesign liked-post autoposting, or plan X/LinkedIn cadence changes without breaking the existing flow.

## User preference captured

Max wants Social Poster to preserve the current working flow while reducing noisy automatic news/liked-post volume. Do not pause or rewrite production posting just because the strategy is changing; first create a snapshot/plan and inspect analytics.

Core preference:

- Fewer posts, higher value.
- Completed-work/proof posts outrank news reposts.
- Likes should be treated as candidate signals, not automatic publish obligations.
- LinkedIn especially should avoid hourly feed-like posting.
- X may benefit more from replies/drafts/follow-up than from more posts.
- Manual Hermes/Telegram/Codex commands should exist for `post now`, `schedule later`, `reply?`, `research`, and `archive`.
- Public replies should be approval-first unless Max explicitly enables auto-send.

## Better invariant

Replace:

```text
like_creates_publishing_obligation
```

with:

```text
like_creates_candidate_signal
```

A liked post should be classified, scored, and routed:

- post now
- schedule later
- ask Max
- archive
- convert to reply idea
- convert to research/wiki/skill item

## Recommended lane model

| Lane | Suggested daily budget | Priority | Default action |
|---|---:|---:|---|
| Completed work / proof | 1-2 | 10/10 | draft + approve; can preempt news |
| Time-sensitive news | 0-2 | 8/10 | post now only if high score |
| Evergreen repo/tool discovery | 0-1 | 7/10 | schedule later |
| Liked-news commentary | 0-1 | 4/10 | review queue, not automatic |
| Replies / comments | uncapped drafts, capped sends | 9/10 | approval-first |

Default cap proposal:

```text
LinkedIn: 1 default, 2 hard max per day
X:        2 default, 3 hard max per day
Total:    5 hard max per day
```

Do not treat the cap as a target. A day with one strong proof post is better than five weak filler posts.

## Scoring rubric

Before a candidate enters the publish queue, score it:

| Dimension | Weight |
|---|---:|
| Direct value to audience | 30 |
| Max's lived proof / actual work | 25 |
| Timeliness | 15 |
| Specificity / novelty | 15 |
| Media/proof quality | 10 |
| Brand fit / trust risk | 5 |

Thresholds:

- 85+: post now or top queue
- 70-84: schedule later
- 55-69: draft only / ask Max
- <55: archive or research, no post

## Analytics-before-change rule

Before changing production schedule or pausing jobs, gather read-only analytics where available:

- Social Poster DB/history: schedule IDs, post targets, lane metadata, published URLs.
- LinkedIn native analytics via browser/direct platform when available.
- X analytics via `bird analytics`, Sweetistics if present, or browser analytics.
- Weekly report: top topics, best hooks, best formats, worst lanes, recommended next-week budget.

If analytics tooling is missing or blocked, report the blocker and still give a safe plan. Do not infer that a tool is permanently broken from one setup-state failure.

## Safe rollout phases

1. Snapshot only: document current preferences and inspect current schedules; no production changes.
2. Candidate mode: liked posts become scored candidates instead of publish obligations.
3. Daily budgets: enforce per-lane and per-platform caps with completed-work preemption.
4. Manual commands: `post now`, `schedule later`, `reply?`, `research`, `archive`.
5. Engagement agent: draft fast replies for Max to approve; do not auto-send by default.
6. Analytics loop: daily metrics snapshots and weekly tuning.

## Pitfalls

- Do not pause live jobs as a reflex; Max explicitly values preserving the working flow.
- Do not make LinkedIn an hourly liked-news drip. It should get fewer, stronger posts unless analytics proves otherwise.
- Do not auto-reply publicly just because replies are valuable; draft-first is the safe default.
- Do not call a social strategy change complete without either analytics evidence or a clear note that analytics collection was blocked.
