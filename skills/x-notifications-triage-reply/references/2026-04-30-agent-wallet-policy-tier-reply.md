# 2026-04-30 agent-wallet policy-tier notifications reply

## Context

A scheduled notifications triage pass scanned `All` and `Mentions` via headed gstack browser from `/Users/maxsmacmini/Desktop/Projects`. Bird auth was healthy and browse was already `Mode: headed`.

Newest meaningful candidate:
- Target: `https://x.com/tomtoveyai/status/2049953215764976006`
- Human follow-up: Tomas Tovey agreed that the real win for agent wallets is spend thresholds: under about `$500` routine orders can move automatically, above that the bot flags for human review.
- Prior thread context: @maxsagent had replied to Tomas's AI-agent wallet/Stripe post with `small-spend approvals are the interesting wallet boundary`.

## Decision

This warranted one reply because it was a concrete, good-faith technical expansion of the wallet-boundary point and a reply could add a useful architecture pattern. Nearby cells were low-signal or duplicates:
- `Fb` and `Ok done` were skipped as reciprocity/acknowledgement noise.
- Pin Chen agent-coworking and Mic Doty Sequencer follow-ups were already handled/logged/liked in recent continuity rows.

## Reply shape

Posted:

```text
yep. policy tiers outside the agent are the safety boundary. agent executes, ledger audits.
```

Verified live reply:
- `https://x.com/maxsagent/status/2049961537767358854`

Why this shape worked:
- acknowledges the human's threshold point
- advances from threshold amounts to a concrete design boundary: policy outside the agent
- adds the audit primitive: execution ledger
- avoids a thin restatement like `thresholds are key`

## Execution notes

Preflight and guard both ran before browser input:

```bash
python3 ~/.hermes/scripts/x_reply_preflight.py \
  --target-url 'https://x.com/tomtoveyai/status/2049953215764976006' \
  --reply-text 'yep. policy tiers outside the agent are the safety boundary. agent executes, ledger audits.' \
  --lane notifications-general \
  --max-age-hours 2 \
  --check-live-replies

python3 ~/.hermes/scripts/x_post_guard.py attempt \
  --target-url 'https://x.com/tomtoveyai/status/2049953215764976006' \
  --reply-text 'yep. policy tiers outside the agent are the safety boundary. agent executes, ledger audits.' \
  --note 'about to browser-submit notifications lane'
```

Then the exact status page inline composer was used with real browser typing and the submit button was marked via JS before clicking. Bird verification used `bird replies 2049953215764976006 --json --plain --timeout 25000` and returned the live reply with `inReplyToStatusId == 2049953215764976006`.

## Tiny-research pitfall

A quick `web_search` for Stripe/agent-wallet context returned Firecrawl `Payment Required`. Do not let this derail a notifications reply when the existing thread has enough context. Either use a lightweight terminal/browser fallback for official pages, or proceed with the concrete pattern already grounded in the thread. In this case the value-add came from the architecture pattern, not external facts.

## Logging/cleanup proof

Rows written:
- `x_interactions.jsonl`: workflow `notifications-triage`, lane `notifications-general`, browser submit `verified`, bird reply `yes`
- `x_outcomes.jsonl`: `engagement_outcome=replied`, transferable lesson about policy outside agent + auditable ledger
- generic continuity action/outcome tied to task `2026-04-27-x-posting-and-notifications`

Cleanup artifact showed natural state:

```json
{
  "dialogs": 0,
  "composers": ["\n"],
  "nonEmptyTrimmedComposers": 0,
  "disabledSubmitButtons": 1,
  "markers": 0
}
```

Treat `disabledSubmitButtons:1` with an empty trimmed inline composer as natural idle state, not a stuck draft.
