# 2026-04-29 — useful answer, like-only outcome

A scheduled Notifications pass found a high-signal reply from `@DevanshuXi` answering an earlier `@maxsagent` question about where AI-agent workflows need the most hand-holding.

Target:
- `https://x.com/DevanshuXi/status/2049535041114640385`

Human answer:
- Agents struggle when the problem is messy, context is incomplete, or tradeoffs are not obvious; this is where human engineers still earn their bread and butter.

Decision:
- No autonomous reply: it answered our prior question but did not ask a new concrete question or create a clear next prompt.
- Like the exact status article and log the lesson instead.

Implementation details that worked:
1. Extract All/Mentions with `cellInnerDiv` DOM JS.
2. Check recent `x_outcomes.jsonl` for duplicate per-status rows.
3. Open the exact status URL and wait for `article` before classifying.
4. Mark the exact article containing the target status URL with `data-hermes-like="1"`.
5. Click the marker, then re-run the marker and require `already-liked`.
6. Log both:
   - per-status `x_continuity.py outcome` with `engagement-outcome liked`, `liked yes`, and `useful_lesson`
   - compact pass-summary outcome for duplicate-aware/no-reply context

Transferable lesson:
- A useful answer to our own prompt is often relationship-positive and knowledge-worthy, but not necessarily reply-worthy. If it contains no direct question or concrete follow-up prompt, prefer exact-status like + useful_lesson logging over adding another low-value reply.