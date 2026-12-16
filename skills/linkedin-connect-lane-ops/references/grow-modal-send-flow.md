# Grow-page modal send flow (2026 DOM)

All work stays on `/mynetwork/grow/` + its one `Show all` modal. No profile visits, no reloads.

## Selectors
- Modal: `dialog[open]` (native `<dialog data-testid="dialog">`). One is open per section; the other two `<dialog>` nodes are inert ad/report popovers.
- Card action button: `button[aria-label="Invite <Name> to connect"]`.
- Sent state: `a[aria-label="Pending, click to withdraw invitation sent to <Name>"]`.
- Card profile link: `a[href*="/in/"]` (read the attribute only, never open it).

## Loop per send
1. STOP files check (`state/linkedin-lane.STOP`, `state/linkedin-connect.STOP`) before every action.
2. `pick` the modal dump -> helper returns eligible cards (keyword headline filter, mutuals first, dedup by href).
3. Scroll inside the modal (`mouse move <modal center>` then `mouse wheel 700`) as part of the pause.
4. `snapshot -i -c -s "dialog[open]"`, match `Invite <Name> to connect`, click that `@ref` (never a stale index).
5. If an add-a-note dialog appears, click "Send without a note" inside `#interop-outlet` shadowRoot (visibility-filter it).
6. Re-dump the modal and `verify --name <Name>`; `pending` == sent. Record `--verified true` only then.
7. One retry on a non-pending result, then record `--verified false` and continue; two hard click failures = blocker + stop.

## Notes
- The grow grid loads a fixed set of cards (12 in the observed run); wheel-scrolling does not add more, so the settle loop stabilises after 2-3 dumps.
- `agent-browser eval` prints strings as JSON, so a raw redirect leaves `\n` escapes in the dump file. Decode with `json.loads` before writing, or the blocker/verify text regexes miss phrases split across newlines; `parse_cards` already json-decodes internally.
