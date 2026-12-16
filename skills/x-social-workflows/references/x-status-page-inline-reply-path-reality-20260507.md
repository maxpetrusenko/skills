# X status-page inline vs modal reply path — which actually works (2026-05-07)

## TL;DR

The **status-page inline composer** (`https://x.com/<handle>/status/<id>`) is the working path.
The **`/compose/post` modal** is broken — text set via JS lands in the textarea but the
`tweetButtonInline` stays permanently `[disabled]`, and even clicking it times out.

This contradicts the earlier `x-status-page-inline-composer-broken-20260503.md` doc,
which was written when the status-page inline path was failing. That failure mode
(clicking Reply → navigating to `/compose/post`, buttons staying disabled) was real —
but the root cause was X's draft accumulation, not an inherent modal vs inline split.

## What this session proved

### Status-page inline path — WORKS

From `https://x.com/johnbiggs/status/2052357972731232449`:

1. Navigate to the exact status URL.
2. Take a fresh snapshot — get `@e` refs for the reply textbox and Reply button.
   On this page shape: `@e60` = `[textbox "Post text"]`, `@e76` = `[button "Reply"]`.
3. **Clear any prior text first** — prior failed attempts leave accumulated drafts in X's
   state. Without clearing, `$B type` appends (or drops characters). Clear with:
   ```js
   const editor = textareas[textareas.length - 1].querySelector('[contenteditable="true"]') || textareas[textareas.length - 1];
   editor.innerText = '';
   editor.dispatchEvent(new InputEvent('input', {bubbles: true, cancelable: true}));
   ```
4. Click the textbox `@e` ref to focus it.
5. `$B type "your reply text"` — 57 chars typed, landed correctly.
6. `tweetButtonInline` becomes `[disabled: false]` — verified via DOM probe.
7. Click the Reply button `@e` ref — composer cleared (`dialogs: 0`, `composers: []`), reply sent.
8. Bird readback confirmed the reply appeared.

### `/compose/post` modal path — FAILS (buttons stay disabled)

After clicking a visible reply button from Search Latest, X navigated to `/compose/post`
with `dialogs: 2`. JS-set text (`innerText`) landed in the **second** textarea but
both `tweetButtonInline` and `tweetButton` stayed `[disabled: true]`. Clicking
`button[data-testid="tweetButton"]` timed out. Clicking `button[data-testid="tweetButtonInline"]`
had no effect (or was blocked by React state).

This matches the "broken" pattern described in the old doc — but the fix is NOT to
switch to modal; it is to **stay on the status page and use the inline form**.

## The clearing lesson

X accumulates draft text across attempts. If you previously typed in a composer and
did not successfully submit, that text persists in X's draft state. `$B type`
then **appends** to the existing draft (resulting in doubled text), or drops characters
if the accumulated draft reaches some internal limit.

**Always clear first:**
```js
const editor = textareas[textareas.length - 1].querySelector('[contenteditable="true"]') || textareas[textareas.length - 1];
editor.innerText = '';
editor.dispatchEvent(new InputEvent('input', {bubbles: true, cancelable: true}));
```
Wait 0.3s before typing.

## Finding the right @e refs

On the status page, after clearing, take a fresh snapshot. The reply form elements
are **not** persistent across navigations — always re-snapshot after `goto`.

The textbox has `role="textbox"` and `data-testid="tweetTextarea_0"`.
The Reply button has `data-testid="tweetButtonInline"` (visible, becomes enabled
after text is typed via `$B type`).

## Deleting a bad reply

If a reply was sent with wrong content, find its delete button:
1. Navigate to `https://x.com/maxsagent/status/<reply_id>`.
2. In the reply article, click the **More/Caret** button:
   - JS path: `article.querySelector('[aria-label="More"]').click()`
   - Snapshot path: find `@e` ref with `[button "More"]` inside the reply article.
3. Wait for menu — `@e3` or `@c5` = "Delete" (multiple matching refs; either works).
4. Click Delete → confirmation appears (`@e3` = Delete, `@e4` = Cancel).
5. Click Delete again to confirm.
6. Verify via `bird replies <parent_url>` — bad reply disappears.

## Relationship to other docs

- `x-status-page-inline-composer-broken-20260503.md` — superseded; its recommendations
  (use modal) were based on incomplete diagnosis.
- `x-gstack-inline-reply-submit-and-readback-20260507.md` — still valid but add
  the clearing step.
- `x-builder-connect-visible-gstack-success-and-search-ref-pitfall-20260507.md` —
  still valid for Search → Latest navigation patterns.
