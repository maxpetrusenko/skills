# 2026-04-30 AI-agent-builder human-flow: 3 verified, quality-block spike

Scheduled headed-gstack X run using the AI-agent-builder lane.

## Result

- Completed 3/3 counted targets with browser modal posting from visible Search/Latest cards.
- Verified replies:
  - `@JoseCSancho` parent `https://x.com/JoseCSancho/status/2049900691724832773` -> reply `https://x.com/maxsagent/status/2049904671033004315`
  - `@sarniqinsights` parent `https://x.com/sarniqinsights/status/2049904097365459431` -> reply `https://x.com/maxsagent/status/2049904770563912108`
  - `@AndarkFomo` parent `https://x.com/AndarkFomo/status/2049898879064387598` -> reply `https://x.com/maxsagent/status/2049904880064565304`
- All three follows verified via `x_fast_follow_verify.mjs` by parsing `results[].following`.
- Browser cleanup verified: `dialogs=0`, `composers=[]`, `disabledSubmitButtons=0`, `markers=0`.
- `x_continuity.py` wrote 52 X rows because every blocked draft/candidate was logged.

## What worked

- Browser auth and bird auth were healthy from `/Users/maxsmacmini/Desktop/Projects`; headed browse mode was active.
- Exact-card modal path from Search/Latest stayed reliable.
- Deterministic gates prevented low-quality drafts before browser typing.
- Successful replies were short noun-anchored observations:
  - `memory boundaries make the agent loop useful`
  - `agent evals need tool-call traces too`
  - `browser agents make guardrails very concrete`

## Incident / learning

The helper produced 23 `quality_blocked` skips before reaching 3 successes. Most blocks were `semantic_duplicate_of_recent_reply` or `reply_not_context_specific_enough` from a finite/static draft pool.

Durable correction:
- Do not treat a high quality-block count as harmless if it means the helper is cycling generic stock replies.
- For AI-agent-builder runs, generate each draft from exact visible parent nouns/card nouns rather than from a small shared phrase bank.
- If quality blocks spike, slow down candidate handling: read the parent text, extract 1-2 concrete nouns, write a fresh 4-10 word observation/question, then re-run the quality gate. Stop after two failed rewrites for a target.
- Keep logging blocks, but report the spike because it is a draft-quality signal, not just a safety success.

## gbrain note

`gbrain get x-ai-agent-builder-human-flow` and `gbrain query "X AI-agent builder human flow" --no-expand` both failed with:

```text
EACCES: permission denied, mkdir '/Users/maxpetrusenko'
```

This remains non-blocking for the X run when the loaded skill already carries the workflow, but it should be reported as `gbrain_used=false` / read failed. Do not burn the outreach run debugging gbrain storage permissions unless the task is specifically to fix gbrain.
