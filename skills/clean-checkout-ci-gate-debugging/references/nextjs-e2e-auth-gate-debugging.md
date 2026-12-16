# Next.js e2e auth-gate debugging (middleware /api/me)

Symptom: an e2e test for an admin/authenticated route times out on `getByRole('main').getByText('Practitioners')` (or similar), and the Playwright error-context snapshot shows the **login gate** (a `main` containing a `button "Sign in with Google"` and a home page like `home-redirect`), not the workspace.

## Why the route shows the login gate

In a Next.js app with `proxy.ts` middleware (a.k.a. `middleware.ts` in older Next), admin paths are intercepted by `isAdminPath(pathname)`. The middleware makes a server-side `fetch(new URL('/api/me', request.url), { headers: { authorization, cookie } })`. If `/api/me` returns non-ok or a role other than the expected one, the middleware `NextResponse.redirect(...)`s to `/` (or the login/home page). So the page component never mounts — the test sees the login gate.

## Why the middleware can't see the credentials

The middleware is a **server-side** process. It forwards the `authorization` header and `cookie` from the **navigation request**. It does NOT read the browser's `localStorage` — so `page.addInitScript` that seeds `localStorage.setItem('tantra-supabase-access-token', 'e2e-admin-token')` is irrelevant to the middleware. `setExtraHTTPHeaders({ authorization: 'Bearer e2e-admin-token' })` DOES reach the middleware (via the request header) and is what the middleware forwards.

## Reproduce in the exact CI state, not your dirty tree

If the test passes locally but fails in CI, the config that CI uses is the **committed** `playwright.config.ts` `webServer.env`, not your local uncommitted edits. Reproduce against origin/main:

```bash
git worktree add /tmp/clean origin/main
cd /tmp/clean
rm -f node_modules .next            # remove any symlink to the dirty tree
cp -R <pathto>/node_modules ./      # copy, don't symlink across refs
pnpm build                          # fresh build (the middleware must be compiled in)
NODE_ENV=production PORT=3311 \
  DATA_FILE=.tmp/playwright-store.json \
  TANTRA_STUDIO_SUPABASE_URL= TANTRA_STUDIO_SUPABASE_ANON_KEY= TANTRA_STUDIO_SUPABASE_SERVICE_ROLE_KEY= \
  TANTRA_STUDIO_ADMIN_TOKEN="e2e-admin-token,browser-admin-token,preview-admin" \
  TANTRA_PREVIEW_SYNTHETIC=1 \
  node tests/e2e/start-server.mjs &
```

Boot with the EXACT `webServer.env` from `playwright.config.ts`. Missing supabase vars are intentional (empty string).

## Instrument the boundary — don't guess

Add `console.error` at the two boundaries and run the spec once. The output tells you which layer fails.

In `proxy.ts`:

```ts
const response = await fetch(new URL('/api/me', request.url), {
  headers: { authorization: request.headers.get('authorization') || '', cookie: request.headers.get('cookie') || '' },
  cache: 'no-store',
});
console.error('[proxy]', pathname, 'authorization=', request.headers.get('authorization') || '(none)', '=> status', response.status);
```

In the `/api/me` server handler (server.js or the route):

```js
console.error('[api/me] token=', JSON.stringify(token),
  'adminApiToken=', JSON.stringify(config.adminApiToken || ''),
  'supabaseUrl=', JSON.stringify(config.supabaseUrl || ''),
  'ENV_ADMIN=', JSON.stringify(process.env.TANTRA_STUDIO_ADMIN_TOKEN || ''));
```

Read it as a chain:
- If `[proxy] authorization= Bearer <tok> => status 401` and `adminApiToken=""` in the server log → the env var isn't reaching the server process (config read it as empty) → **the committed test config is missing `TANTRA_STUDIO_ADMIN_TOKEN`**. This is the classic root cause.
- If `/api/me` returns 401 even though `config.adminApiToken` is populated → the parsed `token` is empty or not in the allowed list → check how the middleware forwards the header.
- If `[proxy]` logs `(none)` for authorization → the browser never sent the header → `setExtraHTTPHeaders` isn't set on the right context.

## The root-cause fix when it's the committed config

`config.adminApiToken = env('ADMIN_TOKEN') || env('TANTRA_ADMIN_TOKEN') || env('ADMIN_API_TOKEN')`, where `env(k) = process.env['TANTRA_STUDIO_'+k] || process.env[k]`. The test seeds the token via the webServer env key `TANTRA_STUDIO_ADMIN_TOKEN`. If `playwright.config.ts` lost that line (e.g. a commit re-wrote the env block), every admin e2e test fails on a clean checkout. Fix = commit `playwright.config.ts` with the line restored; do NOT debug application logic.

## Two adjacent test subtleties

- **`NODE_ENV=production` is required.** Without it, `start-server.mjs` boots Next in dev mode (`_next/webpack-hmr` websocket errors) and auth behavior differs. CI's `webServer.env` sets `NODE_ENV: 'production'` — mirror it.
- **`getByText` vs accessible-name collision.** A `getByRole('button', { name: 'Services' })` call can match a tab AND an onboarding lesson whose accessible name contains "service" (e.g. "02 Practices and services"). Pass `{ exact: true }` to pin the tab.
