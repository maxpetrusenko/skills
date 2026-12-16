# 2026-04-30 — repeat policy-threshold notification like-state pass

## Context
A scheduled notifications triage pass scanned both All and Mentions in headed gstack browser. The top notification cluster contained multiple follow-ups from @tomtoveyai in the same agent-wallet / policy-layer thread.

Recent continuity already showed:
- an earlier browser reply to `https://x.com/tomtoveyai/status/2049953215764976006` with the policy-tier / ledger pattern
- a newer follow-up `https://x.com/tomtoveyai/status/2049964546563928180` already exact-liked and logged as useful thread / already-engaged

## Decision
No reply was posted. The run exact-liked the older threshold/approval follow-up that was still unliked, and logged the row explicitly as a like-state change on an already-engaged thread.

Processed candidates:
- `@tomtoveyai` newer policy-layer validation: duplicate already liked/logged; no action
- `@tomtoveyai` older threshold/approval follow-up: exact-like only; already had @maxsagent reply
- `@uguraridas` `Fb`: low-signal; skip
- `@HelenMelod9` `Ok done`: low-signal; skip
- `@pinchenchong` agent coworking/cross-checking: duplicate already liked/logged; skip

## Reusable lesson
When a high-signal technical notification is part of an already-engaged thread, do not reinterpret it as a new reply opportunity just because it is still in the feed. If the only changed state is unliked -> liked, log it as `liked=yes`, `already-engaged`, `like-state-change`; another agreement reply would teach the weekly review the wrong lesson.

## Verification/cleanup
- Used exact status URL and article/cell like marker, not broad like selectors.
- Verified marker returned `already-liked` after click.
- Final cleanup: `dialogs:0`, `composeRoute:false`, composer text trimmed empty (`"\n"`), stale markers `0`.
