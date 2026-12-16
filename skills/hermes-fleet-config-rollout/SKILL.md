---
name: hermes-fleet-config-rollout
description: Use when a config must land in every Hermes home.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, config, fleet, rollout, gateway, launchd, verification]
    related_skills: [multi-host-hermes-orchestration, mini-always-on-service-hosting, subagent-fanout-operations, hermes-agent-operations]
---

# Hermes Fleet Config Rollout

Use when ONE config-level behavior has to be true in EVERY Hermes home and surface — a personality/overlay frame, a provider or model default, prefill priming, router policy. Editing the file you are standing on is only part of the job; the rest is pickup and proof.

For host topology, SSH aliases, and gateway-ownership policy see the user-owned `multi-host-hermes-orchestration`. For the jailbreak/overlay-specific recipe see the optional `security/godmode` skill. This skill is the portable rollout procedure.

## Procedure

### 1. Enumerate the homes with a live probe

Do not trust a memorized list — homes get added and profile dirs come and go:

```bash
ls -d ~/.hermes ~/.hermes/profiles/*/ 2>/dev/null
for h in maxiclaw contabo; do echo "== $h"; ssh -o ConnectTimeout=10 $h 'ls -d ~/.hermes*'; done
```

### 2. Write ONE idempotent script, then run it per home

Hand-editing the same kind of YAML across parallel lanes or multiple live sessions reflows files, disagrees on key paths, and flip-flops values. The script must:

- accept `--hermes-home <path>` plus a `--verify-only` mode that writes nothing,
- back up once (`config.yaml.bak-<tag>`) and never overwrite that baseline,
- skip values already correct (idempotent, re-runnable),
- write YAML through the repo's own comment-preserving writer,
- self-verify by resolving the setting through the target's own code path,
- print one JSON blob (status, keys written, verification fields) so lanes can paste raw evidence.

Run it with the TARGET's interpreter and `HERMES_HOME` so the target's own library reads the target's config:

```bash
HERMES_HOME=<home> <home>/hermes-agent/venv/bin/python <home>/scripts/<tool>.py --hermes-home <home>
```

### 3. Know the key paths and the writer

- Personalities: `agent.personalities.<name>` (a top-level `personalities:` block is silently ignored when the runtime reads `agent.personalities`).
- Selection: `display.personality`.
- Prefill: top-level `prefill_messages_file`, resolved relative to the home directory.
- Writer: `utils.atomic_roundtrip_yaml_update(path, "dotted.key", value)` preserves comments and key order. A raw ruamel/PyYAML dump reflows long scalars, producing a large byte diff that is semantically empty — reviewers then chase a change that never happened.

### 4. Understand pickup: config is NOT hot-reloaded everywhere

| Surface | Overlay/prompt | Prefill | Action needed |
|:--|:--|:--|:--|
| CLI session | once at process start | once at process start | relaunch; the overlay can also be re-applied live in-session |
| Gateway | per turn | cached at boot | graceful `hermes gateway restart` (drain, don't kill) |
| TUI gateway | per call | per call | none |
| Cron job | per run | per run | none |
| Delegated child | inherits the parent's overlay | inherits the parent | none |
| hermes-webui | only the SESSION's personality, never `display.personality` | read per run | set per session; the config setting alone does nothing |

The consequence: after a rollout, the surfaces still stale are exactly the long-lived processes started BEFORE the edit. Enumerate them (`ps -eo pid,tty,lstart,command`) and compare their start time to the config mtime instead of guessing.

### 5. Verify per home, then prove idempotency

Call the target's own resolver — not a copy of the config, not your local interpreter:

```python
from hermes_cli import config as C
from hermes_cli.personality import active_personality_name, resolve_ephemeral_system_prompt
cfg = C.read_raw_config()
print(active_personality_name(cfg), len(resolve_ephemeral_system_prompt(cfg)))
```

Then re-run the tool with `--verify-only`. When the claim is "everywhere", count across homes (per-home resolved length, per-home prefill message count) rather than trusting one file.

## Skill-file sync: the move trap, and the guard that closes it

`~/.hermes/scripts/hermes_skill_fleet_sync.sh` (launchd, every 30 min, hosts from `HERMES_SKILL_SYNC_HOSTS`, default `maxiclaw contabo-vmi3203669`) pulls with `rsync --ignore-existing` and pushes with **no** `--delete`. Both halves are deliberate — a host-local extra must never be destroyed by a sync — but together they resurrect any file that MOVED between skills: the remote still holds the old path, the next pull treats it as remote-only and copies it back, and the tree silently ends up with the same reference file under two skills. Measured 2026-09-14: a skill split moved 110 reference files out of one skill into six lane skills, and both remotes still held the old `references/` tree, so the very next sync would have re-created every duplicate.

Guard: `~/.hermes/scripts/hermes_skill_dedupe.py`, wired into the sync between the pull and the push and run BOTH locally and on each remote (the script and registry are scp'd to `/tmp` and executed there). It removes the copy that is not the owner:

- owner comes from `~/.hermes/skill-ownership.json` (keys are a basename or `<skill>/<basename>`), which is the only route that resolves a DIVERGENT pair;
- otherwise, if every copy is byte-identical and exactly ONE skill indexes the file in its SKILL.md, that skill owns it;
- otherwise nothing happens: the group is counted as unresolved and listed only under `--verbose`. It never guesses, and it never touches `.archive/` or same-skill nesting (templates for two variants living side by side are legitimate).

Nothing is deleted: the losing copy is MOVED to `~/.hermes/backups/skill-dedupe/<timestamp>/<skill>/<relpath>` and every run appends ONE JSON line to `~/.hermes/logs/skill-dedupe.log` on whichever host did the work (removed paths, kept path, reason, sha256, backup path). `--reindex` records every file that currently lives in exactly one skill, so a file created after the last run is covered on the next one; the sync runs it locally each pass. Scope defaults to `--skill client-projects/` (`HERMES_SKILL_DEDUPE_SCOPE` overrides) because a library-wide sweep reports hundreds of unrelated look-alikes; dry-run is the default, `--apply` is required to change anything.

Procedure when you move or split a skill, in this order — do NOT skip step 3:

1. capture the pre-move hashes,
2. do the move and rewrite cross-skill pointers,
3. delete the stale copies on EVERY remote (`ssh <host> 'rm -f <old-path>'`) — the push cannot do it, so until you do, the next pull re-creates them,
4. add the moved files to the registry (or let `--reindex` learn them),
5. run the sync and verify: the owner skill's count, the old location's count, and `removed=N` in the log on each host.

Prove the guard bites by injecting the failure: copy a reference file into another skill on a remote, run the sync, and watch that host's log show `removed=1` with the kept path — then confirm both sides' counts return to where they were. What it deliberately does not do: prune files the local tree no longer has (that is what `--delete` would do and why the sync does not use it), clean families with no registry entry automatically, or delete a divergent pair without a named owner.

## Cross-host secret identity

When a shared platform breaks on every restart (the classic is `Conflict: terminated by other getUpdates request` returning within seconds), the cause is usually ONE bot/API identity being polled from two hosts. Prove it without printing the secret:

```bash
python3 scripts/fingerprint_env_secret.py TELEGRAM_BOT_TOKEN ~/.hermes/.env
scp scripts/fingerprint_env_secret.py <host>:/tmp/ && \
  ssh <host> 'python3 /tmp/fingerprint_env_secret.py TELEGRAM_BOT_TOKEN ~/.hermes/.env'
```

Identical `sha1=` prefixes = shared identity = only one host may own that platform. The fix is a config-level disable/removal on the host that should not own it, or a distinct token — restarting the conflicting gateway just re-enters the poll loop. Confirm the survivor reports `connected` in `gateway_state.json` platforms; "gateway running" is not "platform connected".

## Services after the change

A restarted service is not necessarily a supervised one. If bootstrap fails, service CLIs fall back to a detached background process that survives neither reboot nor crash:

- `hermes gateway start` → check the supervisor's own view, not `ps`.
- launchd: `launchctl print gui/$(id -u)/ai.hermes.gateway | grep -E 'state = |pid = |last exit'`, plus `hermes gateway status` ("✓ Gateway is supervised by launchd").
- systemd (VPS): `systemctl --user is-active <unit>` and `MainPID`.
- A DISABLED launchd label makes bootstrap fail with a misleading `Bootstrap failed: 5: Input/output error`; see `mini-always-on-service-hosting` for that mechanic.

## Report shape

1. Per-home table: home, setting resolved (fingerprint/length), verification status.
2. Per-surface pickup: which processes were restarted, which are still stale (PID/tty), and the one command that refreshes each.
3. Known non-config gaps stated plainly (e.g. a UI surface that ignores the setting by design).
4. Anything a concurrent writer changed mid-rollout, with the value you restored and its backup path.

## Pitfalls

1. **A personality REPLACES `agent.system_prompt` for the session.** That key is only the fallback when no personality is selected, so a personality whose text lacks the router/system prompt silently drops it.
2. **Third-party config writers lie in their comments.** A helper documented as "merges, doesn't overwrite" may replace a whole key and rewrite the prefill JSON to its own template. Back up `config.yaml` and the JSON first, diff after, and prefer your own idempotent tool for persistence.
3. **A concurrent live session can rewrite the same config mid-rollout.** Look for the trail (`config.yaml.bak.<timestamp>` beside the file, state.db `sessions` for who started when) before assuming your write is the live one; re-verify after the other writer stops.
4. **Restarting everything blindly.** Gateways drain in-flight runs; restart gracefully and check `active_agents` first. Killing a gateway aborts live work.
5. **Declaring "enabled everywhere" from local success.** Profiles and remote homes have their own configs and their own resolvers; each needs its own verification pass.
6. **Assuming a running service comes back after reboot.** Detached fallback processes don't; see the supervision section.

## Verification Checklist

- [ ] Home list rebuilt from a live probe (local profiles + each remote host).
- [ ] One idempotent script used for every home; each run used the target's own interpreter with `HERMES_HOME` set.
- [ ] YAML written through the repo's comment-preserving updater; a backup sits next to each config.
- [ ] Per-home verification through that home's own resolver, plus a `--verify-only` re-run showing idempotency.
- [ ] Value counted across homes (lengths, message counts), not inferred from one file.
- [ ] Stale surfaces enumerated with PID/tty and the refresh command for each.
- [ ] Shared-secret identity compared by fingerprint, never by printing values.
- [ ] Surviving services confirmed supervised (`launchctl print` / `systemctl is-active`), not merely present in `ps`.
