# X gstack inline reply submit and readback quirks, 2026-05-07

Context: @maxsagent AI-agent-builder / builder-connect lane, seed `browser agent`, target `https://x.com/JC_builds/status/2052182069443494172`.

## What worked

- Headed gstack browser was already authenticated and `bird whoami --plain` verified @maxsagent separately.
- Search UI flow worked: Home search box → typed `browser agent` → Latest tab → exact status opened from visible timestamp/link.
- Inline composer on the exact status page worked after clicking the visible `Post text` textbox.
- Draft was verified before submit with DOM inspection:
  ```js
  [...document.querySelectorAll('[data-testid="tweetTextarea_0"], [role="textbox"]')]
    .map((el,i)=>({i,label:el.getAttribute('aria-label'),text:el.innerText,focused:document.activeElement===el||el.contains(document.activeElement)}))
  ```
- The deterministic gate, preflight, and local attempt ledger all passed before typing/submitting.

## Quirks to preserve

1. `gstack click @e48` failed even after a fresh snapshot with:
   `Selector matched multiple elements. Be more specific or use @refs from 'snapshot'.`
   The visible button ref was correct, but gstack's ref resolution/selector mapping was ambiguous. Submitting with the unique DOM selector worked:
   ```bash
   $B click '[data-testid="tweetButtonInline"]'
   ```
   Use this only after verifying there is exactly one enabled inline tweet button and the composer text exactly matches the intended reply.

2. `bird replies` readback includes the target mention prefix in reply text, e.g. `@JC_builds Local-only iPhone agent...`. Exact equality against the drafted body will falsely fail. Verify by author `maxsagent`, `inReplyToStatusId`, and drafted body contained after stripping or allowing the leading mention.

3. Post-submit cleanup proof should include all of:
   - `dialogs: 0`
   - not on `/compose/post`
   - no non-empty `[data-testid=tweetTextarea_0]` or `[role=textbox]`
   - back/close returns to Search Latest or the source page cleanly.

## Minimal safe submit pattern

```bash
# after quality gate + preflight + x_post_guard attempt passed
$B click <reply textbox ref>
$B type "$REPLY_TEXT"
$B js '(() => JSON.stringify({boxes:[...document.querySelectorAll("[data-testid=tweetTextarea_0], [role=textbox]")].map((el,i)=>({i,label:el.getAttribute("aria-label"),text:el.innerText,focused:document.activeElement===el||el.contains(document.activeElement)})),buttons:[...document.querySelectorAll("[data-testid=tweetButtonInline], [data-testid=tweetButton]")].map((b,i)=>({i,text:b.innerText,disabled:b.getAttribute("aria-disabled")||b.disabled,testid:b.getAttribute("data-testid")}))}, null, 2))()'
# assert exactly one composer contains REPLY_TEXT exactly, exactly one enabled inline Reply button
$B click '[data-testid="tweetButtonInline"]'
```

## Readback pattern

```python
own = [r for r in replies
       if (r.get('author') or {}).get('username','').lower() == 'maxsagent'
       and r.get('inReplyToStatusId') == TARGET_ID
       and DRAFT.lower() in (r.get('text') or '').lower()]
```

Then `bird read <reply_url> --json --plain` verifies the final status URL.
