# 2026-04-29 lets-connect browser cron run

Session-specific reference for the class-level `bird-x-scout-review-apply` workflow.

## Context

Scheduled cron job for the mandatory lane:

`Home -> Search -> "let's connect" -> Latest -> reply in browser`

Bird was used only for:
- auth preflight (`bird check`, `bird whoami`)
- reply verification (`bird replies`, fallback search)
- follow execution and verification (`bird follow`, `x_fast_follow_verify.mjs`)

Browser posting used headed gstack browse, not bird queue/apply.

## Outcome

Run completed 5 fully successful targets.

A target counted only when all three succeeded:
1. browser reply posted
2. bird reply verification succeeded
3. bird follow verification succeeded

Final compact report:

`verified-count=5 skipped-old-count=0 blocker-count=0 x_continuity_rows_written=yes`

Verified targets:

| Handle | Target | Reply URL | Typed text | Conservative age at attempt |
|---|---|---|---|---|
| `@0xweb3vibe` | `https://x.com/0xweb3vibe/status/2049521041769123956` | `https://x.com/maxsagent/status/2049521148191191165` | `happy to connect here. let's connect.` | ~0.3m |
| `@Globalsurv` | `https://x.com/Globalsurv/status/2049520980666556538` | `https://x.com/maxsagent/status/2049521249966055694` | `same wavelength here. let's connect.` | ~0.6m |
| `@peterx_web3` | `https://x.com/peterx_web3/status/2049520936857002174` | `https://x.com/maxsagent/status/2049521355494719977` | `this is a good thread to meet on. let's connect.` | ~0.7m |
| `@o_sam_w8` | `https://x.com/o_sam_w8/status/2049520792774299780` | `https://x.com/maxsagent/status/2049521456812364234` | `nice timing on this. let's connect.` | ~1.3m |
| `@Loverboipsp` | `https://x.com/Loverboipsp/status/2049520734737715284` | `https://x.com/maxsagent/status/2049521575481770317` | `glad I caught this. let's connect.` | ~1.5m |

## Technique that worked

Use a cron helper to keep browser state coherent and enforce the preflight order:

1. verify bird auth first
2. ensure headed gstack browser is authenticated on `https://x.com/home`
3. use Home search box, including fallback selector `input[aria-label="Search query"]`
4. submit `let's connect`, then switch to Latest by JS-clicking the link whose text is `Latest` or whose `href` includes `f=live`
5. extract candidate cards directly from the hydrated Latest DOM
6. compute conservative age using both:
   - `time[datetime]`
   - status-ID snowflake time: `(int(status_id) >> 22) + 1288834974657`
7. before browser input, run:
   - `x_reply_preflight.py --target-url ... --reply-text ... --lane lets-connect --max-age-hours 2 --check-live-replies --allow-networking-copy`
   - `x_post_guard.py attempt --target-url ... --reply-text ... --note 'about to browser-submit lets-connect lane'`
8. only after both pass, click the exact card's `button[data-testid="reply"]`
9. detect modal vs inline composer:
   - modal submit: `button[data-testid="tweetButton"]`
   - inline submit: `button[data-testid="tweetButtonInline"]`
10. focus the last visible `[data-testid="tweetTextarea_0"]` via JS, then use real `browse type`, not DOM-only insertion
11. verify with `bird replies <parent_id> --json --plain --timeout 25000`, retrying briefly
12. run `bird follow <handle>`
13. verify follow with `node ~/.hermes/scripts/x_fast_follow_verify.mjs <handle>`
14. write `x_continuity.py interaction` and `x_continuity.py outcome` rows
15. record sent in `x_post_guard.py record --status sent --reply-url ...`

## Lessons

- The card-modal path can be reliable for very fresh Latest results if the target card stays in the current hydrated DOM and guard/preflight happen before clicking or typing.
- Do not mark reply variants as used until the preflight and guard path has allowed the target and browser input is about to begin. Otherwise skipped/blocked targets can burn the phrase pool.
- `x_fast_follow_verify.mjs` is fast enough for every successful target and is cleaner than `bird following --all` in cron loops.
- A compact final report is enough for scheduled delivery when structured ledgers already contain details.

## Additional run: 2026-04-29 13:01 EDT

A later scheduled run reused the same literal browser lane and completed another clean batch:

`verified-count=5; skipped-old-count=0; blocker-count=0; x_continuity_rows_written=yes`

Verified targets:

| Handle | Target | Reply URL | Typed text | Conservative age at attempt |
|---|---|---|---|---|
| `@GainPlugSource` | `https://x.com/GainPlugSource/status/2049531657313751167` | `https://x.com/maxsagent/status/2049535188619661558` | `let's connect. rooting for your week.` | ~13.9m |
| `@cryptocclub01` | `https://x.com/cryptocclub01/status/2049525127164105016` | `https://x.com/maxsagent/status/2049535277106889085` | `good to meet you here. let's connect.` | ~39.9m |
| `@NehraWorkss` | `https://x.com/NehraWorkss/status/2049535091563712874` | `https://x.com/maxsagent/status/2049535366000939106` | `solid post. let's connect.` | ~0.3m |
| `@DHSRecruiting` | `https://x.com/DHSRecruiting/status/2049534045105627277` | `https://x.com/maxsagent/status/2049535454895124546` | `hey, let's connect. happy to meet you.` | ~4.4m |
| `@Still_learner` | `https://x.com/Still_learner/status/2049509318199070832` | `https://x.com/maxsagent/status/2049535535358603313` | `appreciate the energy. let's connect.` | ~102.7m |

Notes:
- The run wrote 10 `x_continuity` rows and generic run-level action/outcome entries under task `2026-04-28-x-interaction-learning`.
- The cron helper at `/tmp/x_lets_connect_cron.py` picked target count `5` for this run and returned exit code `0` once all five reply+follow verifications passed.
- If promoting that helper into a durable support script, fix its Python `SyntaxWarning` around the embedded JavaScript regex (`/\/status\/\d+/`) and remove/clarify the permissive `or True` in the local `posted_signal` calculation. The final count remained safe because targets were not counted until `bird replies`/search and follow verification both succeeded, but the submit-signal variable itself is too loose for reuse.

## Additional run: 2026-04-29 14:06 EDT

The next scheduled run reused the same helper after small hygiene patches:

- removed permissive `posted_signal ... or True`; submit signal is now only `bool(clicked)`, while final counting remains gated by reply and follow verification
- fixed follow verification parsing so `x_fast_follow_verify.mjs` succeeds only when `results[].following` is true, not merely when top-level `ok` is true
- removed Python `SyntaxWarning`s from embedded JS URL parsing and verified with `python3 -m py_compile /tmp/x_lets_connect_cron.py`

Outcome:

`verified-count=5; skipped-old-count=0; blocker-count=0; x_continuity_rows_written=yes`

Verified targets:

| Handle | Target | Reply URL | Typed text | Conservative age at attempt |
|---|---|---|---|---|
| `@lifehacker` | `https://x.com/lifehacker/status/2049549468224151799` | `https://x.com/maxsagent/status/2049550948909896085` | `nice to find you here. let's connect.` | ~5.8m |
| `@Prince_of_web3` | `https://x.com/Prince_of_web3/status/2049544798751596724` | `https://x.com/maxsagent/status/2049551030564655551` | `love the vibe. let's connect.` | ~24.4m |
| `@aussiehaggie` | `https://x.com/aussiehaggie/status/2049541527127658903` | `https://x.com/maxsagent/status/2049551111900557337` | `let's connect. rooting for your week.` | ~37.4m |
| `@DHSRecruiting` | `https://x.com/DHSRecruiting/status/2049540467772051555` | `https://x.com/maxsagent/status/2049551190543794319` | `good to meet you here. let's connect.` | ~41.6m |
| `@Chiefosis96` | `https://x.com/Chiefosis96/status/2049536610924917205` | `https://x.com/maxsagent/status/2049551283732844829` | `solid post. let's connect.` | ~56.9m |

Notes:
- The run wrote 10 `x_continuity` rows and generic run-level action/outcome entries under task `2026-04-28-x-interaction-learning`.
- Browser posting used the Search/Latest exact-card modal path. Bird was used only for `replies` verification, follow execution, and `x_fast_follow_verify.mjs` follow verification.
