# Env hygiene when bringing a branch's app up locally

Reviewing a branch means running the branch's app. That app reads a real env file, and on a machine hosting
several projects that file is a shared mega-file where a generic name belongs to a different project.
Passing it wholesale is how a review instance reaches production state or somebody else's storage bucket.

## The rule

Build the review env explicitly: **extract only the variables the code path needs, override the ambiguous
names, blank the remote-state and database variables, point local storage at a scratch path, and `chmod
600` the result.** Never `--env-file` the repo's own file as-is.

```python
# print NAMES only — never values
src = open('<repo>/.env.local').read().split('\n')
keep  = [l for l in src if l.startswith(('R2_', 'CLOUDFLARE_R2_', 'CLOUDFLARE_ENDPOINT'))]
keep  = [l for l in keep if not l.startswith('R2_BUCKET=')]      # this name belongs to another project
keep += ['R2_BUCKET=<canonical bucket for THIS feature>',
         'PORT=3311', 'DATA_FILE=/tmp/review-store/<store>.json',
         'NODE_ENV=production', 'WHATSAPP_SEND_MODE=dry-run',
         'DATABASE_URL=', 'POSTGRES_URL=', 'SUPABASE_DB_URL=', 'WHATSAPP_ACCESS_TOKEN=']
open('/tmp/review.env', 'w').write('\n'.join(keep) + '\n')
```

```bash
node --env-file=/tmp/review.env server.js &     # background job, then curl it
chmod 600 /tmp/review.env                       # it holds real credentials
```

## Why each half matters

- **Wrong bucket, wrong store.** The mint succeeds and returns a URL for an object that does not exist,
  the fetch 404s, and it reads as a defect in the branch. Find the canonical name in the component's own
  registry (a `bucketEnv` field, a course/service registry, a config module) instead of guessing from the
  machine's env.
- **Production mode for the code path, not for the data.** Signing and auth paths often behave differently
  in dev mode, so run `NODE_ENV=production`; but blanking `DATABASE_URL`/`SUPABASE_DB_URL` keeps the
  instance off production state, and a scratch `DATA_FILE` keeps its writes local. A store that refuses to
  boot when a configured remote is unreachable is behaving correctly (it will not overwrite it with empty
  state) — leaving the remote unconfigured is what falls back to the local file.
- **Outbound sends off by default.** Most of these apps gate sending behind a mode flag that already
  defaults to a dry run. Set it explicitly rather than trusting the default, and never point a review
  instance at a live messaging credential.
- **Read the boot log before pointing a browser at it.** The first lines name the listening port and every
  subsystem that armed itself: sending mode, schedulers, auto-reply. That is where you catch a review
  instance that is quietly live.

## Verification set to run before handing over the URL

```bash
curl -s -o /dev/null -w 'page %{http_code}\n'                  http://127.0.0.1:8080/<route>
curl -s -o /dev/null -w 'asset %{http_code} %{content_type}\n' http://127.0.0.1:8080/<asset>
curl -s -X POST http://127.0.0.1:8080/api/<mint> -H 'Content-Type: application/json' \
     -d '{"id":"..."}' -D - | head -5
curl -s -o /tmp/part.bin -w 'range %{http_code} %{content_type} %{size_download}\n' \
     -r 0-1048575 '<minted-url>'
file /tmp/part.bin      # ISO Media / PNG / whatever the payload really is
```

Plus the negative case: the not-entitled caller must still get its 401 and must not touch the backing store,
and a forged entitlement flag in the request body must be inert. Quote both numbers in the hand-off.
