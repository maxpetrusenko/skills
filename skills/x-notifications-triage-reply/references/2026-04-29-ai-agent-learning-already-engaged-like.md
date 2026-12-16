# 2026-04-29 AI-agent learning pass: already-engaged useful answer + exact like

Context: scheduled `x-ai-agent-thread-learning-followup` pass after the AI-agent reply lane. Headed gstack browser and X auth were healthy. Notifications/Mentions showed several recent replies.

Useful signals found:
- @DevanshuXi answered an earlier question about where agents struggle: messy problems, incomplete context, and non-obvious tradeoffs. This had already been liked/logged in a prior notifications pass, so it was skipped as duplicate signal.
- @kevinlu310 answered an orchestration question: their built-in orchestration engine decides ownership based on each agent's capabilities.

Important detail:
- Opening Kevin's exact status showed a newer @maxsagent follow-up already attached: asking whether capabilities are declared up front or learned from past runs.
- Therefore the correct action was no additional reply. Treat as already engaged, extract the lesson, and optionally like the human answer.

Like implementation:
- Broad `button[data-testid="like"]` was avoided on the status page.
- A temporary marker script scanned `article,[data-testid="cellInnerDiv"]` for links exactly matching `https://x.com/kevinlu310/status/2049529581774979083`, set `data-hermes-like="1"` on that scope's like button, clicked it, then re-ran the marker and required `already-liked`.

Logging nuance:
- There was already a recent `x_outcomes.jsonl` row for the same Kevin status with `engagement_outcome: replied` from the previous follow-up question.
- Future runs should avoid noisy per-status duplicates when nothing changed. If the only new action is a like on a previously logged/replied useful thread, either log a compact pass-summary row or include clear metadata/wording that the new row is a state-change (`liked=yes`) rather than a second engagement/reply opportunity.

Transferable rule:
- In post-reply learning notifications, a useful human answer plus an existing @maxsagent follow-up is already engaged. Do not stack replies. Extract the implementation lesson, optionally exact-like the answer, and watch for the human's next new follow-up status.
