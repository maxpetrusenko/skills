# X Ops Supervisor persistent blocked state — 2026-05-20

## Context

A quiet scheduled X Ops Supervisor run inspected @maxsagent protected public-write lanes while all four protected lanes were already paused from earlier safety holds.

Live cron state:

- `66246e4c03ad` / `x-lets-connect-browser-one-by-one-gpt55`: paused for `reply_deleted_post_submit` after doubled reply text; deletion verified; cleanup clean.
- `f315167305f7` / `x-ai-agents-browser-halfhour-batch`: paused for `readback_body_mismatch`; malformed duplicate body; deletion verified; cleanup clean.
- `405b30b5cd35` / `x-notifications-interesting-triage`: paused because shared headed gstack surface proof failed.
- `a8deae17512a` / `x-ai-agent-thread-learning-followup`: paused because shared headed gstack surface proof failed.
- Held lanes `9ca17ff8b6b6`, `7ed268f11cb4`, `f7ad6c153c99`, `361303aba7ee`, `0326097a3cc8`, `31a0eee1d03c`, and `ef05e500285e` remained paused.

Read-only gstack proof:

```text
browse status: Mode=launched, URL=about:blank
browse url: about:blank
browse js simple probe: {"url":"about:blank","title":"","text":"","dialogs":0}
```

The supervisor did not reconnect/reset/import cookies, mutate profiles, run a public X write lane, or use bird/xurl/API for writes.

## Durable rule

If a protected public-write lane is paused because of a safety blocker, do **not** restore `enabled=true` merely because the protected baseline says it should normally be active. Treat the paused reason and latest exact-layer proof as stronger than the desired baseline until a separate human/review lane clears it.

A persistent blocked state can be report-worthy even when no mutation was made. Return a compact report instead of `NO_REPORT` when:

- protected lanes remain paused for unresolved public-write safety blockers;
- the shared headed gstack surface is still not positively authenticated as @maxsagent;
- no clean `Mode=headed` + X URL + @maxsagent UI + `login=false` + `challenge=false` + `dialogs=0` proof exists.

Use `NO_REPORT` only when there are no changes **and** no current broken/stale/blocked condition worth surfacing.

## Probe note

For about:blank or sparse pages, keep the JS proof simple and robust. A one-line probe like this is enough and avoids quote-heavy selector failures:

```bash
B="$HOME/.hermes/skills/gstack/browse/dist/browse"
"$B" status || true
"$B" url || true
"$B" js 'JSON.stringify({url:location.href,title:document.title,text:(document.body.innerText||""),dialogs:document.querySelectorAll("[role=dialog]").length})' || true
```

Do not turn a JS quoting error into an auth verdict; rerun a smaller read-only probe.

## Report shape

```text
changed: none
backup: none this run
proof:
- current read-only gstack surface check: failing layer = shared_headed_gstack_surface / browser_surface_auth
  - browse status: Mode launched, URL about:blank
  - browse url: about:blank
  - JS probe: url/title/text/dialogs only
protected lanes remain paused/held due exact-layer blockers, not restored:
- <job_id>/<name>: latest output path + exact blocker
held lanes:
- all required held lanes remain paused: ...
next human review item:
- restore/review headed @maxsagent gstack surface outside supervisor
- resume only after clean read-only proof
- separately review composer-clear/readback fixes before lets-connect/builder-connect
```
