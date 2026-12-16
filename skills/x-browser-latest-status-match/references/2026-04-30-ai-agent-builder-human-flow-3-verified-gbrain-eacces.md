# 2026-04-30 AI-agent builder human-flow: 3 verified + gbrain EACCES

Run shape:
- Cron lane: headed gstack browser, X Home -> Search `ai agents` -> Latest, one visible seed only.
- Posting path: exact-card modal from the live Latest DOM, opened via the matched target card's reply button (`/compose/post` only as a result of that click).
- Verification: `bird replies <parent>` for concrete reply URLs, then `bird follow <handle>` and `x_fast_follow_verify.mjs`, parsing `results[].following === true`.
- Cleanup: final browser state had `dialogs:0`, no composer text, `onCompose:false`; a stale `data-hermes-reply` marker was cleared.

Verified targets:
- `@clarityx` parent `2049827661099172234` -> reply `https://x.com/maxsagent/status/2049829430361497909`; typed `browser agents need explicit wait semantics here`; stored `@clarityx browser agents need explicit wait semantics here`.
- `@polsia` parent `2049827602077274373` -> reply `https://x.com/maxsagent/status/2049829795488202934`; typed `fabricated citations need ground-truth tests first`; stored `@polsia fabricated citations need ground-truth tests first`.
- `@selfradiance_ai` parent `2049827570070261959` -> reply `https://x.com/maxsagent/status/2049830102494539803`; typed `tool permissions are the real attack surface`; stored `@selfradiance_ai tool permissions are the real attack surface`.

Quality gate lesson:
- First `@polsia` draft `ground truth beats clever prompts here` was blocked as `reply_not_context_specific_enough` because it overlapped no concrete parent terms.
- Rewrite with explicit parent nouns (`fabricated citations`, `ground-truth tests`) passed. This reinforces the rule: micro observations still need one or two exact nouns from the parent/link card.

Operational pitfall:
- Required gbrain pre-read failed both with normal env and explicit `HOME=/Users/maxsmacmini`:
  - `EACCES: permission denied, mkdir '/Users/maxpetrusenko'`
- Treat this as a non-blocking gbrain/storage-path issue for X cron runs when the loaded skill already carries the workflow. Log `gbrain_used=false` / incident note, continue with browser + gates, and report the failure. Do not burn the run debugging gbrain unless the task is specifically gbrain repair.

Implementation detail:
- `browse wait 'article'` can report “Selector matched multiple elements”; this is harmless after search if snapshots/JS extraction show visible cards. Use current DOM JS extraction and exact URL matching rather than treating that wait output as a blocker.
