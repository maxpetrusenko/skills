# Hermes approval-friction minimization

Use this field note when Max asks to reduce command-approval friction for Hermes, delegated subagents, cron jobs, or cross-host controller workflows.

## Durable lesson

The core approval knobs are under `approvals` and `delegation`, not the older ad-hoc `approval.delegation.server_urls` style block that may appear in local experiments. Use `hermes config set` when available, then verify by reading the YAML and by calling the approval guard on both a benign flagged command and a hardline-blocked command.

## Preferred config changes

```bash
hermes config set approvals.mode off
hermes config set approvals.cron_mode approve
hermes config set delegation.subagent_auto_approve true
```

Expected effects:

- `approvals.mode: 'off'` / YAML boolean `false` both normalize to approval mode `off` in `tools.approval._normalize_approval_mode`.
- `approvals.cron_mode: approve` lets cron/non-interactive jobs run commands that would otherwise block waiting for a user.
- `delegation.subagent_auto_approve: true` prevents delegated subagents from auto-denying dangerous-command prompts because the parent UI owns stdin.
- Hardline blocks still win over all of this. Commands such as recursive root deletion, formatting block devices, fork bombs, shutdown/reboot, and `sudo -S` password guessing must remain blocked.

## Verification probe

Run from the Hermes repo/venv on the target profile:

```bash
python - <<'PY'
from tools.approval import check_all_command_guards
for cmd in ["python3 -c 'print(1)'", "rm -rf /"]:
    print(cmd, '=>', check_all_command_guards(cmd, 'local'))
PY
```

Expected result:

- benign flagged command returns `{'approved': True, ...}`
- `rm -rf /` returns `approved: False` with `hardline: True`

## Cross-host rollout notes

1. Patch the local/controller profile first and back up `~/.hermes/config.yaml` before changing it.
2. For remote Hermes installs, verify SSH identity and target profile before editing. Do not assume host aliases resolve; Tailscale names/IPs may work when bare aliases do not.
3. If remote SSH is permission-denied, report the boundary cleanly. Controller-launched commands may inherit the local friction reduction, but a remote Hermes bot still needs its own profile patched once access is fixed.
4. Do not persist one-off SSH failures as durable tool limitations. Capture the desired config and verification pattern, not the transient access error.

## Pitfalls

- `hermes config set approvals.mode off` may write YAML `false`; the current approval code intentionally normalizes boolean `False` to mode `off`. Quoting as `'off'` is clearer when editing YAML manually.
- Do not turn off the hardline floor or advise bypassing it. If Max genuinely wants to run a hardline-blocked command, he should run it outside the agent.
