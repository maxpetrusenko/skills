# X lets-connect fast runner notes

Session learning: manual headed-browser loops are too slow when every target is driven through chat/tool turns. For this lane, keep the public write path headed gstack/browser, but make the per-target mechanics deterministic and compact.

## Required copy shape

For @maxsagent lets-connect outreach, replies should be useful/contextual first and explicitly end with:

`Let's connect.`

Do not bury the phrase mid-reply or rely on variants like `curious what you're building` without the literal ending.

Good shapes:

- `Shipping daily is the useful filter — it separates builders from people just collecting tools. SaaS + dev workflows are my lane. Let's connect.`
- `AI/LLMs plus computer vision is a strong builder lane, especially when it ties back to real-world safety instead of demos only. Let's connect.`

## Fast execution pattern

1. Refresh/verify auth once at the start:
   - `~/.hermes/scripts/gstack_refresh_maxs_agent_auth.sh`
   - `bird --chrome-profile 'Profile 3' --cookie-source chrome --plain whoami`
2. Search once in headed gstack Search -> Latest for a scoped query such as `let's connect (devs OR builders OR AI OR SaaS OR tech)`.
3. Extract candidate articles in one browser JS call instead of repeated snapshots:
   - handle
   - status URL
   - visible text
   - age text
4. Select/skip candidates in memory with the decision boundary: under 2h, relevant to builders/AI/SaaS/dev workflows, not already handled, not a reply-only low-context item unless obviously useful.
5. For each selected target, use one deterministic function:
   - `goto <status-url>`
   - wait best-effort; networkidle timeout is common on X and not necessarily failure
   - snapshot only to locate the `Post text` textbox
   - fill reply
   - run `x_reply_decision_boundary.py`, `x_visible_card_guard.py attempt`, and `x_post_guard.py attempt`
   - submit with DOM selector `document.querySelector('[data-testid=tweetButtonInline]').click()`; ARIA refs named `Reply` are often ambiguous
   - follow with bird
6. Verify in batch after posting:
   - `bird replies <target-url> --json` and match `author.username == maxsagent` plus reply prefix
   - record `sent` with exact `https://x.com/maxsagent/status/<id>` in both post guard and visible-card guard ledgers
   - verify follows via `bird following --user 2047489181425844224 --count 100 --json`

## Speed pitfall

Do not manually inspect/search/navigate/reply one chat turn at a time unless debugging. A good implementation should amortize auth/search/extraction and batch verification. The LLM should draft/select compactly; gstack/bird/guards should run script-side.

## Future automation boundary

If Max asks to speed this up, first make a local deterministic runner/skill/script. Do not jump to n8n until he explicitly says the lane quality is good enough and asks for deployment/automation. n8n is a later scheduling/orchestration wrapper, not the first fix for slow execution.