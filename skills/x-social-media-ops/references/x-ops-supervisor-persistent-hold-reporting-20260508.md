# X Ops Supervisor persistent-hold reporting — 2026-05-08

## Situation

A scheduled quiet X Ops Supervisor run inspected the protected @maxsagent lanes after earlier guard actions had already paused all four public-write lanes.

Live state at the run:

- `66246e4c03ad` lets-connect: already paused for `post_submit_readback_mismatch` / doubled reply text, deleted.
- `f315167305f7` builder-connect: already paused for `readback_body_mismatch` / malformed duplicate text, deletion verified.
- `405b30b5cd35` notifications: already paused because shared headed gstack proof failed.
- `a8deae17512a` learning followup: already paused because shared headed gstack proof failed.
- Held/noncompliant lanes remained paused.

A read-only gstack probe still showed the shared browser surface was not usable for X writes:

```text
browse status: Mode=launched, URL=about:blank
browse url: about:blank
```

The supervisor did **not** run `browse connect`, reset/reconnect gstack, import cookies, mutate profiles, or perform any public X write.

## Reporting rule

For this guard, "no changes" is not automatically quiet. If the protected lanes are already paused but the blocker is still actionable and no positive headed @maxsagent browser proof exists, produce a compact report naming:

1. `changed: none`
2. `backup: none this run`
3. exact current failing layer (`browser_surface_auth` / `shared_headed_gstack_surface` or lane-specific readback/composer path)
4. current paused reasons and latest output paths for protected lanes
5. the next human review item

Use `[SILENT]`/`NO_REPORT` only when there are no changes **and** no broken/stale/blocked condition worth surfacing. Persistent blocked public-write lanes are report-worthy even when no new mutation was made.

## Human review item shape

The next action should stay narrow and safe:

- Restore/review the existing headed @maxsagent gstack surface outside the supervisor. The supervisor is not allowed to connect/reset/import cookies.
- Review composer-clear/readback fixes before resuming `lets-connect` and `builder-connect`.
- Re-enable only after clean read-only proof: `Mode=headed`, X URL, logged-in @maxsagent UI, login/challenge false, dialogs=0, no non-empty composer.

## Pitfall

Do not treat `last_status=ok` on a paused lane as health. Read `enabled`, `state`, `paused_at`, `paused_reason`, the latest output file, and the current shared browser proof separately.
