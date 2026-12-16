# X browser UI-first reply lane correction

Session signal: Max corrected the X `lets-connect` browser cron after it failed with auth/browser-submit confusion. The key correction was workflow taste, not just a bug: when a headed browser is available and the target tweet/reply composer is visible, do not over-engineer by extracting URLs, shell variables, or hidden metadata before replying.

## Rule

For headed browser X reply workflows, default to direct visible UI operations:

1. Use browser controls/buttons on screen to navigate.
2. Click the visible Reply button.
3. Type the approved text into the composer.
4. Review the visible composer state.
5. Click Reply.
6. Verify with `bird`/browser readback afterward.

Only extract the URL/status id when it materially prevents wrong-target automation in a batch, is needed for dedupe/readback, or the visible UI is ambiguous.

## Pitfall

A brittle variable/URL extraction path can make the lane fail before the simple browser action even happens. If logs show placeholder variables like `$b`, URL parsing, or extraction before the reply button is clicked, simplify the lane first. The browser is already the ground truth for this class of task.

## Verification

Verification still matters after posting: use `bird`, browser readback, or continuity logs to confirm the reply target and text. UI-first does not mean no logging; it means do not block the write path on unnecessary extraction.