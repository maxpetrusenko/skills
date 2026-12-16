# X lets-connect one-target gpt-5.5 run notes (2026-05-07)

## Context

Scheduled `@maxsagent` lets-connect lane, pinned to `openai-codex/gpt-5.5`, ran with strict safety boundaries:

- No cookie import, auth refresh, browser reconnect/reset, Browserbase, or profile mutation.
- Public write only through existing headed gstack browser at `/Users/maxsmacmini/.hermes/skills/gstack/browse/dist/browse`.
- `bird` only for auth readback, reply verification, follow, and follow verification.
- Shared lock: `~/.hermes/state/x-browser-lane.lock`.

## Successful shape

1. Acquire lock with `mkdir ~/.hermes/state/x-browser-lane.lock`.
2. Probe current headed browser only:
   - `$B status`
   - `$B tabs`
   - `$B goto https://x.com/home`
   - `$B wait --networkidle || true`
   - `$B js ...` auth JSON requiring home/search/post UI, no login/challenge, and `@maxsagent` text.
3. Probe bird separately:
   - `bird --chrome-profile 'Profile 3' --cookie-source chrome --plain whoami`
   - Require `@maxsagent`.
4. Navigate Home → Search → `let's connect` → Latest.
5. Extract visible `article` cards with DOM JS. Prefer fresh targets under 90m. For the successful run, target was visible age `5m`, snowflake age ~5.8m.
6. Draft a contextual reply ending exactly `Let's connect.`.
7. Run guards with Python `subprocess` argument lists, not shell quoting:
   - `x_visible_card_guard.py check ...`
   - `x_reply_quality_gate.py ... --reply-mode observation ...`
   - `x_reply_preflight.py ... --check-live-replies --allow-networking-copy`
   - `x_reply_decision_boundary.py ... --dry-run`
   - `x_post_guard.py attempt ...`
8. Mark the exact `article` containing the target status URL and its reply button with temporary `data-hermes-*` attributes.
9. Click the exact reply button. In this run, gstack moved to `https://x.com/compose/post` with `dialogs: 2`, but the modal composer was usable.
10. Focus the last visible `[data-testid="tweetTextarea_0"]`, type using `$B type`, verify visible composer text exactly, then submit the last enabled modal `button[data-testid="tweetButton"]`.
11. Verify reply with `bird replies <target-url> --json --all --max-pages 2`, allowing the leading target mention prefix in the returned reply text.
12. Follow target using `bird follow <handle>`, then verify via `bird following --count 50 --json`.
13. Only after reply verification, record sent with `x_post_guard.py record`.
14. Log `x_continuity.py interaction` and `x_continuity.py outcome`.
15. Cleanup: remove `data-hermes-*` markers, verify `dialogs: 0`, no composers, no `/compose/post`, no disabled submit residue, then remove lock.

## Reply quality gate pitfall

`x_reply_quality_gate.py --reply-mode` only accepts:

- `question`
- `technical-question`
- `observation`
- `validation`
- `helpful-answer`
- `explain`
- `like-only`

For simple lets-connect card replies, use `--reply-mode observation`. Do not invent values like `short-contextual`; that blocks before posting.

## Cleanup pitfall

After modal submit, temporary `data-hermes-*` markers can remain on the underlying search results even when `dialogs: 0` and composers are empty. Remove them explicitly before final cleanup verification.

## Verification evidence from the run

- Reply verified by bird: `https://x.com/maxsagent/status/2052192949392326895`.
- Follow verified by `bird following --count 50 --json`, target `@CryptoxxxCoffee` present.
- Cleanup final probe: search URL, `dialogs: 0`, `composers: []`, `disabledSubmit: 0`, `markers: 0`.
