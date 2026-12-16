# SoundVista SOW / pilot vs milestone negotiation notes — 2026-05-05

Use when Max asks how to respond to Adrian about Milestone 1, pilot/monthly structure, UI fidelity, QA notes, rate, or whether to continue implementation.

## Grounded document facts checked

Local docs inspected:

- `/Users/maxpetrusenko/Desktop/Projects/SoundVista/Adrian/docs-sows/SOW_v4_scope_freeze.md`
- `/Users/maxpetrusenko/Desktop/Projects/SoundVista/Adrian/docs-sows/SOW.md`
- `/Users/maxpetrusenko/Desktop/Projects/SoundVista/Adrian/docs-sows/SOW-OPTIONS.md`
- `/Users/maxpetrusenko/Desktop/Projects/SoundVista/Adrian/docs-sows/CLIENT-PROGRESS-TRACKER.md`
- `/Users/maxpetrusenko/Desktop/Projects/SoundVista/desings/MONTH1_FRONTEND_PARITY_HANDOFF.md`
- PDFs via `pdftotext`: `SoundVistaSOPv2.pdf`, `SoundVista_MVP_Questions.pdf`

Useful facts:

- SOW v4 payment terms: `$12,000`, `$2,000/month for 6 months`, payments due at the start of each month.
- SOW v4 explicitly says new features/scope changes require written change order.
- SOW v4 says part-time engagement; timeline depends on scope freeze, design readiness, and client feedback cycles.
- SOW v4 Month 1 is `Core Platform (40 hrs)`.
- SOW v4 Month 1 acceptance proof: staging URL, 3D lobby/navigation between 3+ routes/rooms, mock-data content cards, reliable player, desktop/tablet/mobile screenshots, short walkthrough demo.
- SOW v4 baseline roadmap says monthly scope is locked at the start of each month and may shift with feedback or approved change orders.
- Original SOW pricing summary says rate was `$100/hour with 30% discount = $70/hour`; so `$70/hr` is not an invented new number.
- Older client question asked if `$7,000 total` could be split into three monthly payments of `$2,333`; later scope documents expanded/reframed pricing, then SOW v4 moved to `$2k/month`.
- Client progress tracker records scope expansion tension: the client wanted lower price by removing marketplace, but Q&A cycles added substantial scope.
- The frontend parity handoff supports that fidelity matters (`roughly 90% parity`, visual hierarchy, spacing/radius/typography, route coherence), but it is still a bounded Month 1 frontend pass, not unlimited unpaid iteration.

Google Workspace note:

- During this session, `gws`/Google Workspace was not authenticated: `NOT_AUTHENTICATED: No token at /Users/maxpetrusenko/.hermes/google_token.json`. Local docs were usable without Gmail.

## Messaging strategy learned

When Adrian frames the issue as “Milestone 1 fidelity is not complete,” do not deny fidelity matters. Acknowledge it, then separate completion from payment/capacity:

- “I agree fidelity matters.”
- “The initial 40-hour/monthly block has been used.”
- “I’m not refusing to close Milestone 1; I’m saying the remaining UI/QA fidelity implementation needs the next approved paid block.”

Avoid overusing “open-ended” if Max says the scope increase was agreed/known. Max’s point is not only ambiguity; it is that the included time is spent and scope expanded several times.

Do not keep repeating the same long argument after Adrian concedes the rate. If Adrian says he does not mind paying `$70` for UI/QA fidelity implementation, lock the structure immediately:

```text
Thanks — that works for me.

Just to keep the structure clean: my understanding from the current SOW is that the $2k/month structure was a bounded part-time monthly structure, with Month 1 defined around a 40-hour core platform pass. That block has now been used.

I agree that UI fidelity matters and I’m not trying to avoid that work. I just want to separate the already-used Month 1/core platform block from the next QA/UI fidelity implementation pass.

So from the QA notes you’re sending now onward, let’s treat the UI/QA fidelity implementation as hourly at $70/hr.

I’ll review the notes, separate what’s already covered vs what still needs implementation, and track the work clearly by screen/component, QA item, time spent, and status. If you want budget control, we can set a weekly cap or approve a fixed block before I start.

That way we can lock the Milestone 1 visuals properly without continuing to blur it into the already-used monthly block.
```

## Pitfalls

- Do not let “lock Milestone 1 properly” become “continue implementation for free until subjective satisfaction.”
- Do not argue that UI fidelity was irrelevant. It was relevant; the boundary is hours/payment, not quality.
- Do not say `$70/hr` is a brand-new ask if local original SOW already shows `$70/hr` discounted rate.
- Do not send WhatsApp messages; draft only unless Max separately approves an exact send workflow.
- Preserve WhatsApp paragraph breaks. Max repeatedly caught that wall-of-text drafts without line breaks are worse for WhatsApp.
