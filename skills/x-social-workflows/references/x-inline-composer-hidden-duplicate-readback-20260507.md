# X inline composer hidden duplicate readback pitfall (2026-05-07)

## Context

Scheduled `@maxsagent` AI-agent-builder / builder-connect lane ran against Search → Latest query `browser agent`.

Target: `https://x.com/MoltenRockAI/status/2052358290835730541`.

Draft:

> Localhost agents need capability boundaries before autonomy.

The visible status-page inline composer was cleared, clicked, typed via gstack, and probed as exactly the intended text with `tweetButtonInline` enabled.

After submit, `bird replies` readback returned a malformed duplicate body:

> @MoltenRockAI Localhost agents need capability boundaries before autonomy.Localhost agents need capability boundaries before autonomy.

The bad reply URL was `https://x.com/maxsagent/status/2052367545580040468`. It was deleted through the headed gstack UI and absence was verified with `bird replies`.

## Durable lesson

Exact visible composer text is not sufficient proof that X will submit the exact body. X can retain hidden draft state and duplicate the body at submit time.

Before counting a run as success:

1. Require `bird replies` readback to match the intended body after allowing X's leading target mention prefix.
2. If the body is duplicated, truncated, or otherwise malformed, delete the reply through the visible headed UI immediately.
3. Verify deletion with `bird replies`.
4. Record the attempt as `failed`, skip follow, and stop. Do not mechanically retry in the same run unless a new explicit mitigation has been added and verified.

## Cleanup pattern used

- Navigate to the malformed reply URL.
- Mark the `More` button inside the `@maxsagent` article containing the malformed body with a temporary `data-hermes-reply-more="1"` attribute.
- `$B click '[data-hermes-reply-more="1"]'`.
- Click `Delete`, then confirm `Delete`.
- Verify `bird replies <parent_url> --json --all --max-pages 2` no longer contains `@maxsagent` or the reply body.
- Final browser cleanup: `dialogs: 0`, no `/compose/post`, no non-empty composers, no `data-hermes-*` markers.
