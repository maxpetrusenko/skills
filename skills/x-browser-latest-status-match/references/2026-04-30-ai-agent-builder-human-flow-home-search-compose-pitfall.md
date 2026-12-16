# 2026-04-30 AI-agent-builder human-flow: Home search missing -> compose pitfall

Scheduled run outcome: 3/3 verified AI-agent-builder replies via headed gstack browser, exact-card modal posting, `bird replies` verification, and `x_fast_follow_verify.mjs` follow verification.

Verified replies:
- `https://x.com/maxsagent/status/2049844975316210078` to `@corp_reserve` — typed `permissions plus context is the wedge here`
- `https://x.com/maxsagent/status/2049845326668877898` to `@kamengekoo` — typed `self-review is where compliance gets measurable`
- `https://x.com/maxsagent/status/2049845800792903951` to `@maksym_andr` — typed `where do agents break first in post-training loops?`

## New pitfall / correction

Starting from `https://x.com/home`, the authenticated UI hydrated correctly but did **not** expose a searchable input selector at that moment. A blind continuation after `no-search` caused the typed seed `ai agents` to land in the generic compose modal (`https://x.com/compose/post`) rather than Search.

Recovery worked:
1. Detect the accidental generic compose state (`/compose/post`, dialogs > 0, composer present).
2. Clear composer text with `Meta+A` / `Backspace`, press `Escape`, and verify `dialogs:0`, `composers:[]`.
3. Navigate to `https://x.com/explore`, where `[data-testid="SearchBox_Search_Input"]` existed.
4. Click the real search input, type the single seed `ai agents`, press Enter, then switch to Latest.
5. Continue human-flow from the visible Latest page.

## Durable rule

If Home does not expose a marked search selector, do **not** type the seed anyway. First navigate/click to Explore/Search and verify the real search input exists. Only type after the input is marked and clicked. If the browser lands on `/compose/post` during search setup, treat it as an unapproved generic compose accident: clear, close, and re-enter Explore/Search before any target work.

## Other notes

- `gbrain get x-ai-agent-builder-human-flow` and `gbrain query "X AI-agent builder human flow" --no-expand` failed with `EACCES: permission denied, mkdir '/Users/maxpetrusenko'`; continued with loaded skill context and recorded `gbrain_used=false`.
- Exact-card modal posting from the current Search/Latest DOM remained reliable.
- End cleanup verified `dialogs:0`, `composers:[]`, and removed one stale `data-hermes-*` marker.
