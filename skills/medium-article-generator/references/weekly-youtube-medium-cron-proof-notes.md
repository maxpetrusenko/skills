# Weekly YouTube-to-Medium cron proof notes

Use this when operating the Social Poster weekly YouTube-to-Medium article factory from Hermes cron.

## Preview proof pattern

After exporting a package with `scripts/export-medium-public-preview.mjs` and deploying `maxpetrusenko.com`, prove the external surface before notifying Max:

1. Run the verifier with a short stable source marker.
   - Good marker examples: `not consistently candid`, `WilmerHale`, `OpenAI Group PBC`.
   - Avoid long markers with punctuation, percent signs, or text that may be split by rendered HTML.
2. Use a read-only GStack Browser check against the clean phone URL:
   - `document.title`
   - final title in body text
   - unique source marker in body text
   - `meta[name=robots]` includes `noindex,nofollow`
   - `console --errors` shows no errors
   - `network` shows selected preview images returning `200`
3. Record both proof layers in `workflow.json.publicPreview`.

## Matrix notification fallback

Hermes aliases can drift. If this fails:

```bash
hermes send --to matrix:hermes --file /tmp/medium-review-message.txt --json
```

then run:

```bash
hermes send --list matrix --json
```

Choose the exact Hermes/Max target and send via Python/Node argv, not a shell-expanded string, so the literal `$THREAD_ID` survives:

```python
import subprocess
subprocess.run([
  "hermes", "send",
  "--to", "matrix:!ROOM:matrix.maxpetrusenko.com:$THREAD_ID",
  "--file", "/tmp/medium-review-message.txt",
  "--json",
], check=True)
```

Record in `workflow.json.matrixNotification`:

- initial alias attempted
- fallback target
- returned message id
- note that the exact-target fallback was used

## Medium visible UI blocker discipline

For post-approval Medium draft/update/schedule steps, cron must not use hidden Medium mutation paths. If visible UI control is unavailable, record a blocker instead of using browse/CDP/DOM/API/cookie/AppleScript/accessibility/Playwright/direct HTTP fallback.

Required blocker fields:

- surface: visible GStack/Chrome Medium
- visible state: `not inspected by forbidden tooling in cron` if no permitted visible control exists
- blocked before mutation: `yes`
- needed from Max: open/log into Medium editor/submission UI in the visible GStack/Chrome-for-Testing session, or explicitly approve fallback automation in the same turn
- forbidden paths not used: `yes`
