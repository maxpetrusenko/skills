# Replit/Express app to Contabo/Coolify deploy preflight

Use when taking over a Replit-style Node/Express/Vite app and making it deployable to Contabo/Coolify with push-to-main automation.

## Early access gates

Check these before spending time wiring CI/CD:

```bash
# GitHub permission: WRITE can push code, but usually cannot manage Actions secrets/settings.
gh repo view <owner>/<repo> --json viewerPermission,defaultBranchRef --jq '{permission:.viewerPermission, default:.defaultBranchRef.name}'

gh secret list --repo <owner>/<repo> || true
gh api repos/<owner>/<repo>/actions/permissions || true

# Host access: verify the expected deploy key exists locally and can run a read-only command.
test -f ~/.ssh/contabo_vmi3203669_ed25519 && echo key-present || echo key-missing
ssh -i ~/.ssh/contabo_vmi3203669_ed25519 -o BatchMode=yes -o ConnectTimeout=8 max@173.249.52.27 'hostname; whoami'

# DNS target: hostname should resolve before final verification.
dig +short <subdomain>.maxpetrusenko.com A
curl -k -sS -o /tmp/app-check.html -w 'http=%{http_code} ip=%{remote_ip}\n' https://<subdomain>.maxpetrusenko.com/ || true
```

If any gate is missing, still commit safe app deploy prep, but do not claim the app is hosted. Ask for the exact missing access: host SSH/deploy key, GitHub Admin/Maintain for secrets, and DNS/Cloudflare access.

## App-shape checks

```bash
cat package.json
npm ci
npm run check --if-present
npm run build

grep -R "process\.env\|DATABASE_URL\|PORT" -n server client shared drizzle.config.ts package.json 2>/dev/null | head -120
find . -maxdepth 3 \( -name 'Dockerfile' -o -name 'docker-compose*.yml' -o -path './.github/workflows/*' \) -print
```

For Replit Express/Vite apps, common shape:

- `npm run build` creates `dist/index.js` plus `dist/public`.
- `npm run start` runs `NODE_ENV=production node dist/index.js`.
- Runtime port is usually `PORT`, defaulting to `5000`.
- `DATABASE_URL` may be required at module import time; migrations/schema push must run before app start.
- `.replit` may contain userenv values; do not print or commit secrets from it into deploy docs.

## Minimal production hardening before deploy

1. Add explicit liveness endpoint, before API/static fallback:

```ts
app.get("/healthz", (_req, res) => {
  res.status(200).json({ status: "ok" });
});
```

2. Add Dockerfile and `.dockerignore`.

3. Decide migration strategy:
   - Quick bridge: `DATABASE_URL=<prod> npm run db:push` once before first start.
   - Better: committed Drizzle migrations and a `db:migrate` script.
   - If tables are defined outside the schema file used by `drizzle.config.ts`, move them into schema coverage before relying on `db:push`.

4. For push-to-main deploy, choose one path:
   - Coolify webhook/API secrets in GitHub Actions, if repo admin access exists.
   - SSH deploy using a dedicated deploy key and server-side `.env`, if Coolify API is unavailable.

## Verification proof

Do not hand over the URL until all three layers are verified:

```bash
npm run check --if-present
npm run build
curl -fsS https://<subdomain>.maxpetrusenko.com/healthz
curl -fsS https://<subdomain>.maxpetrusenko.com/ | head
```

Report separately:

- code prep committed/pushed
- host/container deployed
- DNS configured
- CI trigger works on `main`
- live URL returns expected HTTP status
