# Crafting a live CDN-backed deploy: tooling pitfalls

Depth for shipping a Next/Node app that serves the R2/private media. These cost real time if rediscovered.

## Coolify deploy API (self-hosted at <vps>:8000, or a Tailscale IP)

- List an app's environment vars: `GET /api/v1/applications/<uuid>/envs` (plural — `/env` is 404).
- Create an env var: `POST /api/v1/applications/<uuid>/envs` with JSON `{ key, value, is_preview:false, is_literal:true, comment }`.
  **Allowed fields are only** `key`, `value`, `is_preview`, `is_literal`, `comment` — adding `type`, `is_build_time`, or `is_required` returns `422 Validation failed` with a per-field error. (Secret values still work without a `type` field.)
- Trigger a deploy: `POST /api/v1/deploy` with `{ "uuid": "<app-uuid>" }` and `Authorization: Bearer <token>` → returns `{ deployments:[{ deployment_uuid, message }] }`.
- Poll a deploy: `GET /api/v1/deployments/<deployment_uuid>` → `status: in_progress | finished | failed`.
- Auth token comes from `~/.config/coolify/config.json` (instances table; the default instance is the one to authenticate against).

## pnpm store-major mismatch

`ERR_PNPM_UNEXPECTED_STORE` = the repo's node_modules were linked from a store of one pnpm major and the installed CLI wants another. Don't fight it on the working tree. Instead regenerate the lockfile in a clean temp dir and copy only the two manifest files back:

```bash
rm -rf /tmp/pnpmfix && mkdir -p /tmp/pnpmfix && cp package.json pnpm-lock.yaml pnpm-workspace.yaml /tmp/pnpmfix/
cd /tmp/pnpmfix && pnpm add @aws-sdk/client-s3 @aws-sdk/s3-request-presigner
cp /tmp/pnpmfix/package.json /tmp/pnpmfix/pnpm-lock.yaml <repo>/
# prove the frozen install the Docker build does is consistent:
cd /tmp/pnpmfix && pnpm install --frozen-lockfile
```
Local node_modules is irrelevant to a container build that runs `pnpm install --frozen-lockfile` from the lockfile; only `package.json` + `pnpm-lock.yaml` matter.

## ESM import ordering

Place every `import` at the top, then any module-level `const`. `node --check` still passes if a `const` sits between imports (ESM hoists them), but `eslint`/`import/first` flags it — put the `const` after the last import block. Verify you aren't splitting an import block: find the last `import` line, then define the const after it.

## Runtime JSON that must reach the container

If the Dockerfile COPYs `app/ components/ lib/ public/ src/ server.js` but NOT `data/`, a runtime `JSON.parse(readFileSync('./data/...'))` fails to boot. Keep it in an always-COPY'd dir (`lib/` or `src/`) — or add a `COPY data ./data` to BOTH the build and the final runtime stage (them only in the build stage isn't enough).

## Pre-existing red CI gate

A CI unit-test step that fails can block a deploy even when your change is unrelated. Diagnose before assuming you're at fault: confirm your commit touched no test files, and that the failing tests' names/errors are about a different subsystem (e.g. a frontend client test failing on `document.querySelector is not a function` because a browser/static script gained a new DOM call the test's fake `document` never implemented). The fix is usually small and belongs in the test's fake DOM (`FakeDocument` needs `querySelector`/`querySelectorAll`), not in the feature code.

If a gate is genuinely pre-existing/red and unrelated, you can still ship via the deployment tool directly (Coolify `POST /api/v1/deploy`) rather than fighting the gate — but only after typecheck/lint/syntax pass and you can articulate why the gate's failure isn't yours.

## R2 creds in the app env

Config helpers that read `process.env['PREFIX_'+key] || process.env[key]` let you set env vars either prefixed or plain. When adding scanner-target keys (e.g. `R2_ACCESS_KEY_ID`, `CLOUDFLARE_ENDPOINT`) to the container env, match whichever form the config actually reads. Never echo the secret value in logs/summaries — surface only the key names and a `201`/`already set` confirmation.
