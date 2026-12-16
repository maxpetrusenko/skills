# pnpm 11 Docker builds fail with ERR_PNPM_IGNORED_BUILDS

Field-tested 2026-08-06 on TantraStudio (Next.js 16, node:24-alpine, pnpm via
corepack, deployed by Coolify on Contabo). Cost 4 failed deploys to isolate —
capture the full chain so the next agent gets it in one shot.

## Symptom

Coolify (or any Docker) build fails at the `pnpm install --frozen-lockfile`
stage (and sometimes again at `pnpm build`):

```
[ERR_PNPM_IGNORED_BUILDS] Ignored build scripts: esbuild@0.18.20, esbuild@0.25.12, esbuild@0.27.7, sharp@0.34.5, unrs-resolver@1.11.1
Run "pnpm approve-builds" to pick which dependencies should be allowed to run scripts.
ERROR: failed to solve: process "/bin/sh -c pnpm install --frozen-lockfile" did not complete successfully: exit code: 1
```

## Root cause (three layers — all required)

1. **pnpm 11 removed `onlyBuiltDependencies` from package.json.** The `pnpm`
   field in package.json is no longer read (`[WARN] The "pnpm" field in
   package.json is no longer read by pnpm. The following keys were ignored:
   onlyBuiltDependencies`). The correct location is `pnpm-workspace.yaml`.

2. **pnpm 11 renamed the setting to `allowBuilds` (map form).** Not the old
   list form. Correct:

   ```yaml
   # pnpm-workspace.yaml
   allowBuilds:
     "@tailwindcss/oxide": true
     esbuild: true
     sharp: true
     unrs-resolver: true
     unrs-resolver-wasm: true
   ```

3. **The Dockerfile must COPY `pnpm-workspace.yaml` into EVERY stage that
   runs pnpm.** The deps stage AND the build stage (the build stage re-runs a
   dep-status check that hits the same error). Both COPY lines need it:

   ```dockerfile
   COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
   RUN pnpm install --frozen-lockfile
   ...
   COPY --from=deps /app/node_modules ./node_modules
   COPY package.json pnpm-lock.yaml pnpm-workspace.yaml next.config.ts tsconfig.json postcss.config.mjs components.json ./
   RUN pnpm build
   ```

   Fixing only the deps stage gets past install but the build stage fails
   identically — the log line
   `[ERR_PNPM_IGNORED_BUILDS]` appears at `[build N/N] RUN pnpm build`.

## How to read the Coolify deploy log fast

`coolify deploy get <uuid>` prints a giant JSON blob. The `logs` field is a
JSON-string array of {command, output, type}. Extract error lines with:

```bash
coolify deploy get <uuid> --debug 2>&1 > /tmp/deploy.json
python3 - <<'PY'
import json, re
t = open('/tmp/deploy.json').read()
m = re.search(r'Response body: (\{.*)', t, re.S)
lm = re.search(r'"logs":"(\[.*?\])\\?"', m.group(1))
logs = json.loads(lm.group(1))
for e in logs:
    out = e.get('output','')
    if any(k in out for k in ('ERROR','ERR_','failed')):
        print(e.get('type'), out[:300])
PY
```

Watch for the tell: `#11 1.245 ! Corepack is about to download ... pnpm-11.20.0.tgz`
then `[ERR_PNPM_IGNORED_BUILDS]`. The Docker image's corepack resolves a NEWER
pnpm (11.x) than the agent's local pnpm (10.x) — so a local
`pnpm install --frozen-lockfile` that passes does NOT prove the Docker build
passes. Reproduce with the exact container pnpm:

```bash
# force the same version corepack resolves in node:24-alpine
corepack prepare pnpm@11.20.0 --activate   # or run via corepack pnpm@11.20.0
CI=true corepack pnpm@11.20.0 install --frozen-lockfile
```

`CI=true` is required because pnpm 11 wants to purge the node_modules dir on
major version change and refuses without a TTY otherwise
(`ERR_PNPM_ABORTED_REMOVE_MODULES_DIR_NO_TTY`).

## Verification

After the fix: `pnpm install` completes with the postinstall scripts running
(`.../esbuild postinstall$ node install.js ... Done`), deploy status
`finished`, app `running:healthy`, and `curl -I https://<domain>` returns 200.

## Notes

- Dockerfile build context also transfers `.dockerignore` — keep
  pnpm-workspace.yaml out of any ignore patterns.
- If the build later fails elsewhere, the error is usually a DIFFERENT layer
  (e.g. `next build` type errors) — check the tail, not the old error.
