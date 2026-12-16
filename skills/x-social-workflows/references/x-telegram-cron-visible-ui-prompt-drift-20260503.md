# X Telegram cron visible-UI prompt drift, 2026-05-03

## Trigger

A Telegram-delivered cron run for `x-lets-connect-browser-hourly-work-hours` typed/handled browse shorthand despite the Mac mini manual browser lane working. Max corrected the workflow: do not rely on shell aliases or extracted URLs; use visible browse buttons on screen.

## Lesson

Cron/gateway runs use the saved cron prompt plus loaded skills, not the current manual terminal habits. If an X browser lane behaves differently from Telegram than from a manual Mac mini run, inspect and patch both layers:

1. The stored Hermes cron job prompt.
2. The loaded X skill body and references.
3. Any browse/gstack shorthand examples that can be copied into reasoning or, worse, into the X composer.

## Required operating pattern for X reply cron lanes

- Use headed gstack visible UI as the source of truth.
- Navigate by visible buttons/refs: Search, Latest, target card/post, visible Reply button, composer textbox, Reply submit.
- Do not extract a URL merely to navigate to a target. Capture URLs only after/when needed for readback, dedupe, logging, or bird verification.
- Never type shell aliases, command fragments, selectors, refs, target URLs, or diagnostic text into the X composer.
- Before submit, visually inspect the composer and confirm it contains exactly the intended reply body.
- If the cron prompt mentions shorthand aliases or alternative browser tool surfaces, update the cron prompt, not only the skill.

## Debug checklist

1. Search the live cron job config for stale shorthand or old navigation instructions.
2. Search the governing skill and references for the same pattern.
3. Patch the cron prompt to name the literal browse binary path and visible UI sequence.
4. Patch the skill so future cron prompts are generated from safe wording.
5. Verify the stored cron prompt no longer contains the stale tokens.
6. Let the scheduled run prove behavior unless manual execution would perform public posting without approval.
