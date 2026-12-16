# X Ops Supervisor readback-mismatch hold — 2026-05-07

## Situation

The quiet X Ops Supervisor inspected the protected `lets-connect` lane:

- job_id: `66246e4c03ad`
- name: `x-lets-connect-browser-one-by-one-gpt55`
- latest output: `~/.hermes/cron/output/66246e4c03ad/2026-05-07_08-27-47.md`

The latest run showed clean browser auth and successful browser submit, but bird readback found doubled/garbled reply text:

```text
n-person AI events cut through the noise. Let's connect.In-person AI events cut through the noise. Let's connect.
```

The lane then deleted the bad reply via browser, verified follow, logged continuity, released the lock, and proved cleanup clean: `dialogs: 0`, `composers: []`, `markers: 0`.

A separate read-only gstack probe showed the shared surface itself was healthy:

- Mode=headed
- URL: `https://x.com/maxsagent/following`
- `@maxsagent` / Max's Agent visible
- login=false
- challenge=false
- dialogs=0
- no visible composers

## Supervisor decision

Pause only the affected `lets-connect` lane when the latest exact-layer proof contains a post-submit readback mismatch / malformed visible reply that required deletion, even if current auth/surface cleanup proof is healthy.

The clean surface proves the browser is safe to leave alone; it does **not** prove the public-write lane is safe to keep scheduled. The unsafe layer is the lane's composer/readback path.

## Action taken

Backed up cron jobs first:

```text
~/.hermes/backups/x-ops-supervisor-20260507-083058/jobs.json.before
```

Patched only the affected job record:

```text
66246e4c03ad x-lets-connect-browser-one-by-one-gpt55
enabled=false
state=paused
paused_reason=x-ops-supervisor: latest lets-connect run had post-submit readback mismatch/doubled reply text and deletion; hold until composer-clear fix is reviewed
```

Other protected active lanes stayed enabled:

- `405b30b5cd35` notifications
- `a8deae17512a` learning followup
- `f315167305f7` builder-connect

Held lanes remained paused.

## Reusable rule

For X Ops Supervisor guard runs, separate these layers:

1. shared gstack surface/auth cleanup
2. lane-specific composer/input path
3. browser submit
4. external readback
5. follow/follow verification
6. cleanup

If readback proves malformed public text after submit and the lane had to delete it, classify the lane as unsafe at `post_submit_readback_mismatch` / `composer_draft_state`, pause only that lane, and report the exact output path. Do not pause every X lane when the shared gstack surface is clean.

## Human review item

Before resuming, the `lets-connect` lane needs a reviewed composer-clear fix: explicitly clear accumulated X draft state (`innerText=''` or equivalent real UI clearing plus verification) before typing/submitting, and prove the next run cannot concatenate prior failed attempts.
