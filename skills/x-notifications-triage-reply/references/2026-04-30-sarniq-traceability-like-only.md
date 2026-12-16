# 2026-04-30 Sarniq traceability like-only pass

## Context

Scheduled notifications triage scanned both `All` and `Mentions` in headed gstack browser. Browser auth was healthy (`@maxsagent` visible) and DOM extraction found hydrated notification cells.

Notable candidates:
- `@drealmarvellous`: “Sure thing man. Followed you back” — likely-human social acknowledgement, no concrete prompt.
- `@lojisoft`: “absolutely!” — short acknowledgement, no prompt.
- `@dizpers`: MCP/shared-access memory thread — already replied/liked/logged in recent continuity rows; skip duplicate action.
- `@OCTAMEM`: shared memory thread — already liked/logged; skip duplicate action.
- `@sarniqinsights`: thoughtful answer to our earlier “agent evals need tool-call traces too”: “Speed matters. But trust needs traceability. Structured intelligence gets stronger when you can inspect how conclusions are built.”

## Decision

Opened the exact Sarniq status before acting. The full thread showed:
- original Sarniq post about four AI agents for geopolitical context, narrative analysis, risk evaluation, and synthesis
- `@maxsagent` reply: `agent evals need tool-call traces too`
- Sarniq response agreeing and adding traceability/inspectability

No fresh concrete question or prompt was present. Posting another reply would have been a thin restatement. Correct action: exact-like the Sarniq status, log `useful_thread`, and stop.

## Commands/patterns that mattered

Exact-like marker searched both `article` and `[data-testid="cellInnerDiv"]` containers, then clicked only if result was `marked` and verified by re-running until `already-liked`:

```bash
TARGET='https://x.com/sarniqinsights/status/2049912356075950182'
# write /private/tmp/xnotif_mark_like.js with article + cellInnerDiv container search
MARK=$("$B" eval /private/tmp/xnotif_mark_like.js)
python3 -c 'import json,sys; data=json.loads(sys.stdin.read()); sys.exit(0 if data.get("result")=="marked" else 10)' <<<"$MARK" || exit 0
"$B" click '[data-hermes-like="1"]'
sleep 1
"$B" eval /private/tmp/xnotif_mark_like.js  # require already-liked
```

Cleanup proof:

```json
{
  "url": "https://x.com/sarniqinsights/status/2049912356075950182",
  "composeRoute": false,
  "dialogs": 0,
  "composers": ["\n"],
  "nonEmptyTrimmedComposers": 0,
  "disabledSubmitButtons": 1,
  "markers": 0
}
```

The disabled inline Reply button was natural because the composer trimmed to empty.

## Transferable lesson

A thoughtful technical agreement can be high-signal but still not reply-worthy. If it validates or extends our previous point without asking anything, like/log it unless we can add a genuinely new concrete pattern. For traceability/evals threads, do not post another generic “traceability matters” reply; wait for implementation detail or a direct question.
