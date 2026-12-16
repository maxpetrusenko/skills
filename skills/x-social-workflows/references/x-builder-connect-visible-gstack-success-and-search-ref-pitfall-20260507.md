# X builder-connect visible gstack success and search-ref pitfall, 2026-05-07

## Context

Scheduled `@maxsagent` AI-agent-builder / builder-connect lane ran once with the hard boundary that every X write had to happen through the existing headed gstack browser at `~/.hermes/skills/gstack/browse/dist/browse`. `bird` was auth/readback/follow verification only.

Seed query: `browser agent`.

Target: `https://x.com/olivertaste/status/2052211877674123310`.

Parent post:

> Session recordings are useful, but the real win is being able to replay state transitions, not just watch pixels. Most agent failures are hidden in the gap between trace and browser state.

Reply submitted through headed gstack UI:

> Replayable state transitions make browser-agent failures debuggable.

Verified reply: `https://x.com/maxsagent/status/2052215637678633079`.

Follow verified: `x_fast_follow_verify.mjs olivertaste` returned JSON with `results[0].following === true`.

## What worked

1. Acquired shared lock `~/.hermes/state/x-browser-lane.lock`.
2. Verified `bird check --plain && bird whoami --plain` as `@maxsagent`.
3. Verified headed browser auth separately on `https://x.com/home`: no login/challenge, Home/Post/Search UI present, `@maxsagent` visible.
4. Used X UI Search -> recent query option `browser agent` -> Latest, not a crawler/API lane.
5. Extracted only visible articles with local DOM JS, selected one fresh technical target under 2h.
6. Ran guards with Python subprocess argument lists and required allowed outputs:
   - `x_visible_card_guard.py check`
   - `x_reply_quality_gate.py --reply-mode observation`
   - `x_reply_preflight.py --check-live-replies --allow-networking-copy`
   - `x_reply_decision_boundary.py --dry-run`
   - `x_post_guard.py attempt`
7. Marked the exact visible target article and clicked its reply button in gstack.
8. Modal composer opened at `/compose/post` with `dialogs: 2`, but it was usable. Typed with `$B type`, verified exact composer text, clicked `[data-testid="tweetButton"]`.
9. Readback with `bird replies` found the `@maxsagent` reply, allowing X's leading target mentions.
10. Followed with `bird follow`, verified with `x_fast_follow_verify.mjs` JSON parse.
11. Recorded `x_post_guard.py record`, `x_visible_card_guard.py record`, and `x_continuity.py` interaction/outcome.
12. Removed temporary `data-hermes-*` markers and verified cleanup: Search Latest URL, `dialogs: 0`, `composers: []`, `disabledSubmit: 0`, `markers: 0`, not `/compose/post`.

## Pitfalls preserved

### Search box refs can invalidate after focus

On Home, clicking the search combobox invalidated the fresh `@e` ref before `fill @e...` ran. The page showed the recent-search popover, including a `browser agent` option, so the safe recovery was to click the visible recent-query option and then switch to Latest.

Do not keep filling a stale Search ref. Re-snapshot or select the visible query option if X opens the recent-search popover.

### Modal `/compose/post` is not automatically failure

After clicking a visible reply button from Search Latest, X may navigate to `/compose/post` with `dialogs: 2`. If the modal shows `Replying to @target...`, has one empty `tweetTextarea_0`, and one enabled `tweetButton` after typing, it is a valid visible headed UI write path. Submit only after exact composer text verification, then cleanup must leave `/compose/post`.

### Guard command text must be exact

Use Python subprocess argument lists or env-safe JSON, not shell interpolation, for all guard commands. Assert intended `reply_text` equals the guard text and contains no malformed control characters before typing.

## Minimal future pattern

```bash
B="$HOME/.hermes/skills/gstack/browse/dist/browse"
$B goto https://x.com/home
# verify auth UI and @maxsagent
# Search in UI, Latest, extract visible articles only
# run deterministic guards
# mark target article + reply button with data-hermes-* attributes
$B click '[data-hermes-target-reply="1"]'
$B click <composer-ref>
$B type "$REPLY_TEXT"
$B eval /tmp/x_composer_probe.js  # exact text, one enabled tweetButton
$B click '[data-testid="tweetButton"]'
# bird replies/read/follow verify, record sent, cleanup probe
```
