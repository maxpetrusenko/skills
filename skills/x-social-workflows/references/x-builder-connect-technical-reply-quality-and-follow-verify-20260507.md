# X builder-connect technical reply quality and follow verification, 2026-05-07

## Context

Scheduled `@maxsagent` AI-agent-builder / builder-connect lane ran against Search → Latest query `browser agent`.

Target: `https://x.com/unchained_sky/status/2052181648318300199`.

Parent post was a technical reply about browser-agent reliability:

> been building browser agents for a while. the 'automate anything' promise usually breaks when the agent can't see what's actually on the page. what's your approach to keeping it reliable?

## What happened

The first draft was:

> Page-state grounding beats planned DOM paths. Let's connect.

`x_reply_quality_gate.py` blocked it:

- `generic_or_recently_overused_phrase:let's connect`
- `reply_not_context_specific_enough`

The successful rewrite was:

> Browser-agent reliability starts with what it can actually see.

That passed visible-card guard, quality gate, preflight, decision boundary, and `x_post_guard.py attempt`, then was typed and submitted through headed gstack UI.

Verified reply: `https://x.com/maxsagent/status/2052200522006880648`.

## Durable lesson

For technical AI-agent-builder threads, do not force the builder-connect CTA. If the parent is asking or arguing about reliability, evals, grounding, browser state, memory, orchestration, or tool use, prefer one concrete observation using terms from the post. Save `Let's connect.` for simple builder/founder connection cards, not technical threads.

Good technical reply shape:

- 4-14 words.
- One concrete noun/constraint from the parent post.
- No generic praise.
- No forced CTA.
- Observation beats polished question unless the thread clearly asks for a question.

## Follow verification pitfall

`x_fast_follow_verify.mjs <handle>` returns JSON. Parse `results[0].following === true`; do not use naive string checks like `"false" not in stdout`, because the JSON can contain `"followed_by": false` while follow verification still succeeded.

Known-good verification shape:

```python
import json, subprocess
out = subprocess.check_output([
    "node", "~/.hermes/scripts/x_fast_follow_verify.mjs", "unchained_sky"
], text=True)
data = json.loads(out)
assert data["ok"] is True
assert data["results"][0]["following"] is True
```

## Browser cleanup evidence to preserve

After submit, final cleanup probe should still remove temporary `data-hermes-*` markers and verify:

- search/latest URL, not `/compose/post`
- `dialogs: 0`
- `composers: []`
- `disabledSubmit: 0`
- `markers: 0`
