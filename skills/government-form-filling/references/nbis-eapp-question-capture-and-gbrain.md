# NBIS/eApp question capture and GBrain/source-tracker handoff

Session lesson: when Max says to continue or ask questions and update GBrain, treat unresolved government-form gaps as a structured capture task, not just a chat blocker.

Reusable pattern:

1. Keep working conservatively while the authenticated form is live.
   - Fill only confirmed facts and public-safe organization fields.
   - Use “I don’t know” only when the form explicitly offers it and the source bundle is silent.
   - Save before pausing or asking questions.

2. When missing data blocks progress, ask compact field-grouped questions.
   - Group by form section/entity, e.g. employer, residence, spouse, passport.
   - Ask for exactly the fields needed to unblock validation.
   - Include a conservative-proceed option such as “continue conservative” when safe.
   - Do not echo sensitive values in the prompt unless Max explicitly asks.

3. Update the durable tracker after the question pass.
   - Prefer the task source workbook / source-of-truth Markdown first.
   - If GBrain is the active project memory, update the relevant brain page with unresolved gaps, source status, and last form section touched.
   - Mark which values were filled, which were intentionally left unknown, and which need Max review.

4. If the local approval layer denies a browser-inspection/form-read command, stop instead of rerouting through another command to get the same data.
   - Treat denied inspection as a user/control-plane pause, not a technical failure.
   - Report current page, last save state, and the exact questions needed.

Good final/pause shape:

- Current page/section.
- Last save status.
- What was filled or not touched, privacy-light.
- Compact questions grouped by section.
- Promise no final certification/submission was touched.
