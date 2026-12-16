# X status-page inline composer broken state — 2026-05-03

## When this doc applies

When navigating to a status URL (`https://x.com/<handle>/status/<id>`) and the inline reply flow breaks in one of these ways:

- `[data-testid=tweetTextarea_0]` accepts text but the Reply/Submit button stays `[disabled]`
- Typing causes a hard navigation to `https://x.com/compose/post` instead of rendering an inline reply section on the status page
- The Reply button appears enabled but clicking it does not navigate away or clear the draft
- After a submit attempt, the page shows "Save post?" dialog (draft detection) even though you intended to submit
- The `@e33` button count increments (e.g. "0 Replies" → "1 Reply") but bird finds no reply

## Symptoms from the 2026-05-03 run

- Status page: `@e33 [button] "0 Replies. Reply"` — visible
- After clicking the Reply button: `https://x.com/compose/post` — page navigated
- Typed 71 chars, then `$B snapshot -i` showed the Reply button as `[disabled]`
- Clicking `@e20` (Reply) said "Selector matched multiple elements"
- `document.querySelector('[data-testid="tweetButtonInline"]')` returned 1 element, `{disabled: true}`
- `document.querySelector('[data-testid="tweetTextarea_0"]').innerText` showed `@e6` prefixed text (the @ref was embedded in the text content — a tell that the DOM was in a broken state)
- After JS click on the button, still at `https://x.com/compose/post` with draft dialogs accumulating
- `dialog` history showed repeated `beforeunload` dismissals; the final `beforeunload` was `accepted`
- Despite the Reply button visually appearing to submit (reply count incremented), `bird replies <parent>` returned `[]`

## Diagnostic checklist

Run this in the broken state:

```bash
$B js "JSON.stringify({
  url: location.href,
  textarea_count: document.querySelectorAll('[data-testid=\"tweetTextarea_0\"]').length,
  textarea_text: Array.from(document.querySelectorAll('[data-testid=\"tweetTextarea_0\"]')).map(e=>e.innerText),
  reply_btn_disabled: document.querySelector('[data-testid=\"tweetButtonInline\"]')?.disabled,
  reply_btn_count: document.querySelectorAll('[data-testid=\"tweetButtonInline\"]').length,
  dialog_count: document.querySelectorAll('[role=dialog]').length,
  save_prompt: document.body.innerText.includes('Save post')
})"
```

If `textarea_text` contains `@e6` or other DOM ref artifacts, the state is broken.

## Known workaround

Stop attempting the inline status-page composer. Use the `/compose/post` modal path instead:

```bash
# Navigate directly to the modal with reply context
$B goto "https://x.com/compose/post?replyTo=<handle>&target=https://x.com/<handle>/status/<id>"
# OR
$B goto "https://x.com/<handle>/status/<id>"
$B js "document.querySelector('[data-testid=\"tweetTextarea_0\"]').click()"
sleep 0.15
$B type "[data-testid=\"tweetTextarea_0\"]" "Your reply text"
$B click "[data-testid=\"tweetButtonInline\"]"
```

If the broken state persists through the modal path, fall back to the Search/Latest card modal path (match the exact card in the DOM, click its reply icon, type in the modal composer, submit with `button[data-testid="tweetButton"]`).

## What did NOT work

- Clicking `@e33` (Reply) from the status page snapshot → navigated to `/compose/post`
- `$B type @e38 "..."` from the status page → same broken navigation
- `$B js "document.querySelector('[data-testid=\"tweetButtonInline\"]').click()"` → button click fired but reply never appeared in bird
- `$B press Enter` → stayed on `/compose/post`
- Multiple `$B dialog-accept` → accumulated beforeunload dialogs, reply still not sent

## Prevention

If the status page loads but no inline composer appears (no visible Reply textarea), skip directly to the Search/Latest card modal path. Do not refresh-loop the status page waiting for the composer to appear — X often renders the composer only after an explicit reply icon click on the card, and the status page itself may be in a state that prevents proper composer initialization.

## Relationship to other broken-state docs

- `x-gstack-default-auth-probe-20260503.md` covers auth/logout detection (a different broken state)
- This doc covers the inline status-page composer breakage (reply flow broken even with valid auth)
