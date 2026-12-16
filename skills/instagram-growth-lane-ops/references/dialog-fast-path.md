# Dialog fast path — row-click unfollow

Why: the profile path costs one full page load per candidate (~48 s). The Following dialog
already lists every row with its own control, so the whole sweep can happen in one page.
Target ~7 s/action, dominated by the deliberate 1–2 s pause.

## Shape

1. `pg.open_list_js("following")` — navigate to `/ME/` once, then click the header link with
   JS (`[...document.querySelectorAll('header a')].find(a => / following$/.test(a.innerText))`)
   and poll for `div[role=dialog]`.
2. Loop: `pg._dialog_rows()` → `[{username, button}]` for rows currently mounted.
3. For each username still in the local `nonfb` set and whose button starts with
   `Following|Remove`: `pg.click_row_unfollow(u)`.
4. When a pass adds nothing, `pg.scroll_list_dialog()` (random 700–1300 px over the dialog
   scroller) and repeat; break after ~8 idle passes.
5. Remove each success from `lists.json["following"]` and append a row to the action log so a
   killed run still leaves correct state.

Everything goes through `ig_safety.action_gate("unfollow")` / `action_done("unfollow")` so the
hourly/daily cap and gap still apply. `seeds.json` protection is applied before the loop — the
dialog path never sees a protected account.

## Selectors that matter

- Rows: `div[role=dialog] a[href]` where href matches `/^\/[A-Za-z0-9._]+\/$/`.
  Normalise with `.replace(/\//g,'')` before comparing to a username.
- Row control: walk up to **8** ancestors from the anchor and take the first `<button>` whose
  `innerText` matches `^(Following|Remove)`.
- Confirm modal: it is a *second* `div[role=dialog]` / `[role=alertdialog]` containing buttons
  `Unfollow` and `Cancel`. Scan all dialogs for the button whose text is exactly `Unfollow`.
- Verify: re-read the row's button text. `Follow` or the row disappearing = success; anything
  still starting with `Following` after ~4 retries = failure, and the action is NOT logged.

## Three failure modes that look like "it ran but did nothing"

1. **Requiring exactly one button per row.** `btns.length === 1` matches almost nothing; the row
   renders extra hidden buttons. Use `btns.length` truthy plus a text match — otherwise every
   row reports `row click failed` and the run ends `done 0/x skipped N`.
2. **Pointer clicks on the header link.** `b.click()` resolves an element box first and can
   block when the link has no stable box; a JS `.click()` fires the same React handler without
   the box lookup. This is the difference between "open_list never returns" and a dialog in 3 s.
3. **Burst pacing not active yet.** `verify_me()` runs before the lane body, so `IG_BURST` set
   inside `lane_unfollow` arrives too late — the startup navigation takes the long human break
   and the process looks hung. Export `IG_BURST=1` for the whole process.

## Diagnosing a silent run

Stdout is buffered by the gate, so a 0-byte log proves nothing. Attach a stack dump instead:

```python
import faulthandler, sys
faulthandler.dump_traceback_later(40, repeat=True)
sys.path.insert(0, "/Users/<user>/.hermes/scripts/ig")
import ig_engage
ig_engage.main(["unfollow", "--dry-run", "--limit", "3"])
```

Read the dump bottom-up: `page_load` → `idle` is pacing, not a dead browser; a stack parked in
`_acquire` is lock queueing from another lane.

## Testing order before a live sweep

1. `--dry-run --limit 3` — proves matching, prints `would unfollow @…`, clicks nothing.
2. Live `--limit 10` under `date +%s` timing — expect ~7 s/action including startup.
3. Only then raise the limit; confirm the tail of the action log, not just the summary line.
