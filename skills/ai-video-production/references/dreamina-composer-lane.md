# Composer-lane mechanics (Dreamina / Seedance on the web)

Lane-level detail for driving a vendor's OWN web composer over CDP: model capabilities and prices, the
layout that moves under you, and the exact steps to stage a roll for review. Decision layer and the
always-on rules live in `SKILL.md` (rules 17 and 18).

## Model rows carry the capability line

The model dropdown is the authoritative capability statement, and it is per row:

| row | stated capability | price, 5 s / 720P / 9:16 |
|---|---|---|
| Seedance 2.0 Mini | "Real human faces are not supported" | cheapest row |
| Seedance 2.0 Fast | "Real human faces are not supported" | 40 (list 70) |
| Seedance 2.0 | "Most versatile, director-level control. Real human faces are not supported." | 85 |
| Seedance 1.5 Pro | synced natural sound | not read |
| Seedance 1.0 Mini | "Creates multiple scenes with one detailed prompt" | not read |
| Seedance 2.5 | no face restriction | 185 |

Price and duration ceiling belong to the row, not the page: re-read the chip and the duration box after
every switch. The chip renders as a discounted/original pair (`120 210`, `40 70`); the first number is what
is spent. On 2.5 the 5 s costs 480P 85 / 720P 185 / 1080P 455 and scales linearly, while 2.0 Fast caps at
15 s (a typed 20 clamps down, silently).

## Is the spend path open? (check before staging anything)

A free account can carry a visible credit balance and still have no working submit path. The gate shows up
as a *missing request*, not as an error:

1. Stage the prompt and confirm the submit control is lit and top-of-stack.
2. Mirror every request (`cdp.py capture --pattern .`), press submit once, then count calls to the
   generation endpoint.
3. Zero generation POSTs while the client instead re-reads `commerce/v1/benefits/user_credit`,
   `subscription/cc_price_list` and `vip_entrance` is a client-side plan gate. Nothing about the prompt,
   reference, ratio, resolution or duration changes it.

The account fingerprint that makes it look funded: `vip_credit 0`, `purchase_credit 0`, gift credits only
(`gift_credit`), `is_first_subscribe: true`, `flag: false`. Gift credits carry their own expiry stamps
(`expiring_credits`) - read them, because a batch can expire before the next session looks. Read all of this
from the app's own XHR bodies (`capture`), never from the DOM chip; the chip renders as an upgrade
affordance, which is the honest label for it - a counter, not a budget.

## The layout moves

The chip row slides down as the prompt grows - y 345, then 425, then 601 across one sitting with a 2.5 kB
prompt staged. Never reuse remembered coordinates; re-dump the row before each click (x offsets hold, y
does not).

    (() => { const norm=s=>(s||'').replace(/\s+/g,' ').trim();
      const tb=document.querySelector('div[class*=toolbar-GO9Ggz]'); const out=[];
      tb.querySelectorAll('div,span,button').forEach(e=>{const r=e.getBoundingClientRect();
        if(r.width<20||r.height<14) return; const t=norm(e.innerText); if(!t||t.length>20) return;
        out.push([t,[Math.round(r.x),Math.round(r.y)]]);});
      const p=document.querySelector('[class*=actual-credits-]');
      return {bar:norm(tb.innerText), price:p?norm(p.innerText):null, chips:out.slice(0,14)}; })()

Element map: prompt editor `div.tiptap.ProseMirror`; chip row `div[class*=toolbar-GO9Ggz]`; model name in
`div[class*=model-label-]`; reference mode `div[class*=feature-select-]`; aspect+resolution and duration are
two buttons holding text like `9:16 720P` and `5s`; price spans `[class*=actual-credits-]` /
`[class*=original-credits-]`; submit is the 32x32 `lv-btn-primary` immediately right of the price.

Inside the aspect/resolution popover both rows are hidden radio inputs laid over their labels - 21:9, 16:9,
4:3, 1:1, 3:4, 9:16, then 480P / 720P / 1080P, x offsets ~50 px apart. The duration popover may expose a
numeric `input[class*=lv-input]` (click it, `input.select()`, insert the number, press Enter, then read the
value back out of the element - it clamps without complaint) OR a slider only, in which case typing is a
dead end: measure the rail (`[class*=slider-wrap]`, its x and width), read the step labels, and click the
rail at the target x instead of dragging. Derive the pixels-to-seconds mapping from the rail's own bounds
rather than hardcoding coordinates, click the rail once, then read the duration pill back to confirm -
clicking the pill itself only opens and closes the popover.

## Pitfalls

- **An overlay you have not identified looks like a paywall.** An activity/promo banner mounts on its own a
  few seconds after load, full-viewport, and a click aimed at the composer lands on it instead; some of
  those clicks navigate the tab to the activity page, which then reads as "the account is blocked". Read
  the stack at the click point (`elementsFromPoint`, not just `elementFromPoint`) plus the mask's class
  before diagnosing, dismiss it (Escape or its own close control), and re-verify the mask is gone
  immediately before the real press. If you suppress overlays with JS, filter to the promo/hidden masks
  only - hiding every mask also hides the gate evidence you are trying to read.
- **A prompt read-back proves DOM text, not editor state.** Text inserted over CDP can read back correctly
  for a second or two and then revert to the placeholder when the app re-renders. Classify by cause: a wipe
  with no click before it is a re-render artifact; a wipe right after a click, with no job and no charge,
  is a click that consumed nothing (on a gated account, the gate - not a bad selector).

## Staging a roll for review

1. Set model -> reference mode -> ratio/resolution -> duration, re-reading the chip row after each change.
2. Replace the prompt: focus the editor, `execCommand('selectAll')`, `execCommand('delete')`, then insert.
   Typing without clearing APPENDS, and the engine then reads two prompts.
3. Read it back - length, head, and the count of `SHOT \d` headers - never assume the insert landed whole:

       (() => { const el=document.querySelector('div.tiptap.ProseMirror'); const t=(el||{}).innerText||'';
         return {len:t.length, head:t.replace(/\s+/g,' ').slice(0,90), shots:(t.match(/SHOT \d/g)||[]).length}; })()

4. Read the credit chip and the balance, compare against the alternatives, report, and wait. Submit only on
   an explicit go.

Keep the roll's prompt in a file with a header block (model facts, cut table with per-beat credits, the
budget fork) and stage the body from that file, so the review is against a written artifact rather than a
string in a shell buffer.

## Driver

`tools/dreamina/cdp.py` in the youtube-video-pipeline repo: `eval '<js>'`, `click "X Y"`, `text '<prompt>'`,
`key Escape|Enter`, `nav <url>`, `shot <file>`, `capture --pattern <regex>` (reads XHR bodies - the
authoritative view of account/subscription state), `cookies`, `clear-storage`, `--filter <host>` to choose
the tab. `tools/dreamina/price_probe.py` walks the model rows and prints the credit chip per model, which is
how the table above was built; `tools/dreamina/google_login.py --email <gmail>` switches the Google identity
and prints the resulting uid plus credit chip.
