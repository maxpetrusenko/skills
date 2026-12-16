# Bookmark experiment installer idempotency

Field-tested during the 2026-05-26 OpenClaw-style self-heal sweep on Max's macOS Hermes host.

## Scope

Use this when maintaining the approved bookmark-experiment installer scripts under `~/.hermes/scripts/` that clone/build allowlisted Hermes ecosystem experiments into `~/Desktop/Projects/hermes-experiments`.

These are isolated experiment sandboxes, not live Hermes installs. The installer must never symlink over live `hermes`, start public services, or mutate production gateway config.

## Failure pattern

The watchdog can report failures even when the top-level script exits 0. Inspect the parsed report failures, not just process return code.

Observed blockers:

1. `hermes-control-interface` pull failed because tracked build output (`dist/index.html`) had local changes and `git pull --ff-only` refused to overwrite it.
2. `hermes-agent-camel` isolated install failed because `.venv` already existed and `uv venv .venv --python 3.11` refused to reuse it.
3. A naive `git pull --autostash` can succeed at the pull but leave conflicts and an `autostash` if generated build artifacts changed upstream and locally. Treat that as not idempotent enough for unattended cron.
4. `npm install` may leave `package-lock.json` dirty in an experiment checkout. Prefer lockfile-respecting installs when a lockfile exists.

## Bounded repair pattern

Patch the installer, not cron registration:

```python
# For isolated hermes-control-interface only:
run(["git", "-C", str(dest), "reset", "--hard", "HEAD"], apply=apply, timeout=60)
run(["git", "-C", str(dest), "pull", "--ff-only"], apply=apply, timeout=180)

# For npm builds:
install_cmd = ["npm", "ci", "--no-audit", "--no-fund"] if (hci / "package-lock.json").exists() else ["npm", "install", "--no-audit", "--no-fund"]
run(install_cmd, cwd=hci, apply=apply, timeout=300)

# For isolated uv venvs:
run(["uv", "venv", ".venv", "--python", "3.11", "--allow-existing"], cwd=camel, apply=apply, timeout=180)
```

Why this is safe here: the repo is an explicit experiment sandbox and the script already owns generated build artifacts. Do **not** generalize `git reset --hard` to user projects or live Hermes checkouts.

## Verification

Run the cron wrapper once and parse the report:

```bash
python3 ~/.hermes/scripts/hermes_bookmark_experiment_installer_cron.py
python3 - <<'PY'
import json, pathlib
reports=sorted((pathlib.Path.home()/'.hermes/reports/hermes-experiments').glob('bookmark-experiment-installer-*.json'), key=lambda p:p.stat().st_mtime, reverse=True)
report=json.loads(reports[0].read_text())
fail=[]
for step in report.get('steps', []):
    for res in step.get('results', []):
        if isinstance(res, dict) and res.get('returncode') not in (None, 0):
            fail.append((step.get('name'), res.get('returncode'), res.get('cmd')))
print(reports[0])
print('failures', fail)
PY
```

Also check the experiment checkout is clean after the final run:

```bash
git -C ~/Desktop/Projects/hermes-experiments/hermes-control-interface status --short
```

Expected proof from the field-tested repair:

- wrapper returned `ok: true`
- latest report had `failures 0 []`
- `hermes-control-interface` status was empty after switching to `npm ci`

## Reporting rule

If a quiet self-heal job makes this repair, report it as a meaningful repair: issue, exact script changed, verification report path, and remaining unrelated blockers. Do not send routine success once the weekly installer is healthy again.
