# Coolify Hosted Decommission + Reversible Restore

Use when the user asks to take a hosted public app offline but keep the ability
to bring it back ("take it down, keep the secrets for later").

## Governing rules

- **STOP the apps; do NOT delete them.** `app stop` halts the container (site
  503s) but keeps the Coolify resource, UUIDs, and config. `app delete` destroys
the resource and its config — the wrong move when a restore is possible.
- **Capture secrets BEFORE stopping.** The app env is the source of truth and is
  lost if you delete the resource. Dump real (not masked) values to a private,
  gitignored, mode-0600 location under the home dir — never into a committed
  docs file.
- **A `main` push is a production write even when the app is stopped.** Check the
deploy workflow trigger before touching the repo: a `push: branches: [main]`
workflow redeploys (and RESTARTS) the app you just stopped. Push the
decommission note to a feature branch (or archive), leave `main` untouched.

## Procedure

### 1. Map the app surface (read-only)

```bash
coolify app list | grep -iE '<app>|web-image|session-image|avatar'
coolify app get <uuid> --format json | python3 -c "import sys,json;d=json.load(sys.stdin);print(d.get('status'), d.get('name'))"
curl -s -o /dev/null -w '%{http_code}\n' -m 20 https://<public-domain>
```

Identify RUNNING apps (those serving the public domains) vs the
`exited:unhealthy` legacy variants. Only the running ones need stopping.

### 2. Preserve secrets to a private restore location

`--show-sensitive --format json` returns REAL values; the default table masks
them as `********`.

```bash
mkdir -p ~/.agent-fleet/<app>/ && chmod 700 ~/.agent-fleet/<app>/
for app in <uuid> <uuid> <uuid>; do
  coolify app env list "$app" --show-sensitive --format json > ~/.agent-fleet/<app>/env-$app.json
done
cp .env.local ~/.agent-fleet/<app>/repo-env-local.env
chmod 600 ~/.agent-fleet/<app>/env-*.json ~/.agent-fleet/<app>/repo-env-local.env
```

Verify the dump captured real values (not still-masked):

```python
import json, glob
for f in sorted(glob.glob('$HOME/.agent-fleet/<app>/env-*.json')):
    d = json.load(open(f))
    masked = sum(1 for v in (d if isinstance(d, list) else [d]) if '****' in str(v))
    print(f, 'records:', len(d), 'masked:', masked)   # masked must be 0
```

Write a restore recipe recording WHERE the secrets/source live (paths, key
names, GHCR image names, deploy workflow) — never the values.

### 3. Stop the running apps

```bash
coolify app stop <uuid>   # queued per app
```

### 4. Verify stopped — use LOGS, not list/get

`coolify app list` and `app get` keep returning stale `running:healthy`
metadata even after a stop; the health status field does not flush promptly.
The authoritative stopped signal is logs:

```bash
coolify app logs <uuid>   # 'Application is not running' => confirmed stopped
curl -s -o /dev/null -w '%{http_code}\n' -m 20 https://<public-domain>  # 503/502 = down
```

Do not trust list/get `status` to prove a stop.

### 5. Record state in catalog + brain

Mark each deployment entry `status: decommissioned <date>` and add a restore
pointer to the project brain page + private restore doc. Keep the target
resolvable (e.g. `--target <id>` still works) but EXCLUDED from the default
rotation, with a fail-fast guard so a stray dispatch cannot half-publish to a
dead site. Removal from a publish matrix is a code change — make it explicit
and regression-test it (a weekday-rotation test will assert the removed day).
