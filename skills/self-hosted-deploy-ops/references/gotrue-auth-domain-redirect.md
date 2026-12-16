# GoTrue Auth Domain Redirect Fix (self-hosted Supabase)

## When to Use

Use this when a self-hosted Supabase Auth (GoTrue) login/magic-link/OTP bounces the browser to a domain
the app no longer uses — the app code and served HTML are clean of the old host, but auth still lands
there. Covers the `/opt/supabase/.env` → compose mapping and the recreate-not-restart gotcha.

Self-hosted Supabase Auth (GoTrue) bounces logins/magic-links to a domain that the app or HTML no
longer uses, even when the app passes a correct `redirect_to`. Read the redirect target from the live
container, edit the right file, and recreate (not restart) the auth service.

## The mechanism

The app sends `redirect_to=<newhost>/auth/callback`, but GoTrue only redirects to hosts present in its
**`SITE_URL`** / **`GOTRUE_URI_ALLOW_LIST`** (aka `ADDITIONAL_REDIRECT_URLS`). If the new host is absent,
GoTrue silently falls back to `SITE_URL` = the old domain and the browser lands there. Same for
magic-link / OTP emails.

Diagnostic signature: app code uses `window.location.origin` + `/auth/callback`; served HTML has zero
references to the old domain; but the user's browser ends up on the old host anyway.

## Where the config actually lives

`docker-compose.yml` maps bare names onto GoTrue-prefixed env:

```
GOTRUE_SITE_URL: ${SITE_URL}
GOTRUE_URI_ALLOW_LIST: ${ADDITIONAL_REDIRECT_URLS}
```

So you edit `/opt/supabase/.env` (`SITE_URL`, `ADDITIONAL_REDIRECT_URLS`), but the running container
reads the **interpolated** `GOTRUE_*` value. Always verify against the container, not the file.

## Steps

1. Back up: `cp /opt/supabase/.env /opt/supabase/.env.bak-$(date +%Y%m%d-%H%M%S)`
2. Find the auth compose service key (it is NOT always the container name):

   ```
   # container name for the auth service:
   grep -nE 'container_name:.*(auth|gotrue)' /opt/supabase/docker-compose.yml
   # the compose service key is the heading ABOVE that container_name block:
   awk '/container_name: supabase-auth/{print prev} {prev=$0}' /opt/supabase/docker-compose.yml
   ```
3. Edit `/opt/supabase/.env`. Replace ONLY the old-domain-for-this-app entries. **Do not touch other
   hosts** in the shared `ADDITIONAL_REDIRECT_URLS` list — they serve other projects.
   ```
   SITE_URL=https://app.newname.app
   ADDITIONAL_REDIRECT_URLS=https://app.newname.app,https://app.newname.app/**,...
   ```
   Use python for precision (string `.replace` of the exact old entries), not sed on a comma list:
   ```
   sudo python3 -c "
   p='/opt/supabase/.env'; s=open(p).read(); n=s.replace('https://studio.old.app','https://app.newname.app'); open(p,'w').write(n) if n!=s else None"
   ```
4. **Recreate, not restart.** `docker restart` does NOT re-interpolate `.env`; env is resolved on
   `up`/recreate:
   ```
   cd /opt/supabase && docker compose -f docker-compose.yml up -d --force-recreate --no-deps <auth-service>
   ```
5. Wait for healthy, then verify the LIVE container env:
   ```
   docker inspect <auth-container> --format '{{range .Config.Env}}{{println .}}{{end}}' | grep -iE '^GOTRUE_SITE_URL|^GOTRUE_URI_ALLOW_LIST'
   # confirm old domain count is 0 in the allow list:
   docker inspect <auth> --format '{{range .Config.Env}}{{println .}}{{end}}' | grep -i '^GOTRUE_URI_ALLOW_LIST' | grep -c 'studio.old.app'
   ```

## End-to-end proof: the magic-link email's redirect_to is ground truth
The most authoritative confirmation that GoTrue is fixed is the actual login email. The magic-link/OTP
email's `redirect_to=` query param is whatever GoTrue's current config dictated at send time — so it
bounces to the OLD domain if the fix hasn't taken. Read it to prove the fix, no browser sign-in needed:

1. Trigger a real login (POST the app's magic-link endpoint with an enrolled account email):
   `POST /api/public/course/start` (or whatever route the members/login form POSTs; find it in the
   client component's `fetch(...)`).
2. Pull the email from Gmail (`gws gmail users messages get --params '{"userId":"me","id":"<id>","format":"full"}'`),
   search `newer_than:1h`, pick the "Your Magic Link" one, base64url-decode the body, and grep for
   `auth/v1/verify?...&redirect_to=`.
3. The `redirect_to=` value IS the answer: it should be the NEW host. A `studio.old.app` there means the
   `.env` edit didn't reach the running GoTrue (you restarted instead of recreated, or edited the wrong
   file).
4. Then click the verify link in a real browser and confirm the browser's final `location.href` is the
   new host (e.g. `app.new.app/dashboard`), not a `studio.old.app` bounce.

## Duplicated webhook/endpoint gotcha
When adding a new integration, LIST what already exists before creating another. A checkout/login flow
often already has webhook endpoints (e.g. two `we_...`s both pointing at the same app URL, both enabled
for the same event). Do not add a third — that double-fires the handler. Reuse the existing endpoint; the
signing secret is what you wire into the app env (it is not retrievable later via the API, so keep the
one you have or create a fresh endpoint to obtain a new `whsec_`).

## Gotchas
- `GOTRUE_SITE_URL`/`API_EXTERNAL_URL` appear right after, and `API_EXTERNAL_URL` is the Supabase API
  host (e.g. `supabase.maxpetrusenko.com`) — that one is expected and NOT the leak; it is the auth API
  endpoint, not the app domain. Don't touch it.
- The GoTrue `/auth/v1/settings` public endpoint does not reliably expose `site_url`; trust the
  container env + a real browser sign-in to confirm.
- Edge redirect (Coolify/Traefik/Caddy) is the LAST place to check if the browser still ends up on the
  old host after the GoTrue fix — but rule it out only after confirming the container env.
