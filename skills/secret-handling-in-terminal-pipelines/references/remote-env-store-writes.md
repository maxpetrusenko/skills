# Writing a generated secret into a remote env store

Detail layer for `secret-handling-in-terminal-pipelines`. Use when a NEW secret (signing key, webhook
token, API credential) must be provisioned into a service that runs your code, and the value must never
reach the transcript, a process listing, or shell history.

The shape that works for every store: **one script does generate -> write -> read back -> hash-compare for
all stores**, prints only `matches: True/False`, and deletes its temp files.

```python
key = secrets.token_hex(32)                 # 64 hex chars; also fine for HMAC keys
ok = lambda s: s and hashlib.sha256(s.encode()).hexdigest()[:12]
print("generated:", ok(key))
# ... write to vendor env, Doppler, local .env, each followed by a read-back + ok(stored) == ok(key)
```

## Netlify (site env vars)

- Auth: the CLI's token at `~/Library/Preferences/netlify/config.json` -> `users.<user-id>.auth.token`
  (macOS; `~/.config/netlify/` on Linux). Send it as `Authorization: Bearer <token>`.
- Ids: site id from the repo's `.netlify/state.json` (`{"siteId":"..."}`); the owning account id from
  `GET https://api.netlify.com/api/v1/accounts` or the site object's `account_id`. A site under a team
  account is still writable by a token whose user is on that team — check the SITE's account, not yours.
- Read: `GET /api/v1/accounts/{account_id}/env?site_id={site_id}` -> array of
  `{key, scopes, values: [{id, value, context}]}`. This is the store of record.
- **Create**: `POST /api/v1/accounts/{account_id}/env?site_id={site_id}` with a JSON **ARRAY** body:
  `[{"key": NAME, "scopes": ["builds","functions","runtime"], "values": [{"value": KEY, "context": "all"}]}]`
  -> `201`.
- **Update**: `PUT /api/v1/accounts/{account_id}/env/{key}?site_id={site_id}` — this route answers `404`
  when the key does not exist yet, so a first-time write must use POST.
- Body-shape traps: a bare object body returns `400 {"error":"param is missing or the value is empty:
  _json"}`; wrapping the object under `_json` returns `500 undefined method 'map'`. The controller wants the
  array.
- Scopes to set for a value used by serverless functions and builds: `builds`, `functions`, `runtime`
  (add `post_processing` only if a plugin needs it). `context: "all"` covers dev/branch/production; a
  production-only value is invisible to `netlify env:list`, which lists just the current context — that
  CLI reading a 17-name store while the API returns 19 is the expected shape, not a missing variable.

## Doppler

- `doppler secrets upload <file>` from a `chmod 600` temp file, then `rm` it — never `doppler secrets set
  NAME=<value>` (argv) or `doppler secrets download` (whole-project dump).
- Read a single name back only to compare hashes: `doppler secrets get NAME --plain --project <p> --config
  <c>` consumed by the script, never printed.
- Naming: a multi-project store uses `<PROJECT_PREFIX>_<NAME>` (e.g. `MASS_UNFOLLOW_EXTENSION_UNSUBSCRIBE_SIGNING_KEY`)
  while the application reads the bare name from its own runtime env; write BOTH so the store stays
  browsable and the code stays provider-agnostic.

## Local `.env` files

- The repo's gitignored `.env` is how local runs and worktrees see the same value; append the line, set
  mode `600`, and confirm the line by hash — never by `cat`.
- Worktrees often SYMLINK `node_modules` and `.env` back to the main checkout, so one write covers every
  worktree; verify that with `ls -la` before assuming you must write per worktree.

## Reporting

Report per store: `netlify: created, matches: True (scopes builds/functions/runtime, context all)`,
`doppler: matches: True`, `.env: matches: True`. Never the value, and never a partial success described as
complete — a store left unwritten silently falls back to another secret, which changes behaviour only after
things have been shipped.
