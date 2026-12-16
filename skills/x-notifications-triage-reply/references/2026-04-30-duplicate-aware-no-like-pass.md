# 2026-04-30 duplicate-aware no-like notifications pass

Context: scheduled X notifications triage via headed gstack browser, with `bird` auth healthy and browser authenticated as `@maxsagent`.

What happened:
- `All` and `Mentions` both hydrated; `browse wait '[data-testid="cellInnerDiv"]'` returned the known multiple-selector warning, but JS extraction showed real cells.
- Newest `All` items were mostly follow/like notifications without status URLs and loop-lane acknowledgements.
- The first status-bearing candidates were low-signal short replies (`Asante Kaka`, `Done`) or duplicate/already-handled items.
- `SamuelOnya53813` followback complaint had already been opened/logged for human review in a prior pass; no state changed, so this pass did not create another per-status human-review row.
- `clarityx` high-signal browser-agent follow-up was already replied to and liked; no new prompt, so no additional reply or like.
- `FortuneDataGuy` short acknowledgement was already liked/logged; no duplicate like/log row.

Reusable pattern:
1. Scan All + Mentions and cap processed candidates at 5, but count only meaningful status-bearing or decision-worthy cells; pure likes/follows can be summarized unless they introduce new relationship signal.
2. Before logging any per-status outcome, grep recent `x_outcomes.jsonl` for the exact target URL/status ID.
3. If every candidate is either low-signal or already logged/engaged and no like-state changes, write one compact pass-summary outcome (`engagement-outcome no_response`, `liked no`) with `processed_candidates` metadata instead of per-status rows.
4. Do not force a like just because the run is otherwise quiet. If likely-human acknowledgements are loop-style, already liked, or not status-resolvable, no-like is better than noisy state churn.
5. Always run cleanup and include the cleanup object in the summary row. Verified clean state in this run: `dialogs:0`, `composers:[]`, `markers:0`.

Why it matters:
- Repeated notification cron passes can keep seeing the same high-signal statuses near the top. Duplicate per-status rows make weekly review infer fresh decisions that did not actually happen.
- A compact no-action pass-summary preserves accountability without creating engagement noise.
