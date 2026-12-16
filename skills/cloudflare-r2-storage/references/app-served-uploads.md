# App-served uploads — private bucket, the app streams the bytes

Use this instead of presigning when the object belongs to the app's own data model (a profile
photo, a per-item image), the file is small, and you want no credential on the client and no URL
that outlives the row. The client gets a stable URL served by the app; the bucket stays private.

## Shape

- **Storage module of pure functions taking `cfg` explicitly** —
  `upload(cfg, ownerId, {bytes, mimeType})`, `remove(cfg, url)`, `read(cfg, id, file)`,
  `keyFromPath(id, file)`, `url(cfg, id, file)`. Explicit `cfg` (not a module-level import) is what
  makes them unit-testable, and what lets a route mapper turn a thrown `storage_not_configured` into
  a 503.
- **Two routes, both delegating from wherever the app dispatches:** an authenticated write route
  (multipart POST + DELETE) under the authed prefix, and a public read route that streams the object
  with a SHORT cache — `public, max-age=300, must-revalidate`, never `immutable` and never a year,
  because the object is user-deletable (see the caching rule in SKILL.md). The write route enforces
  the app's same-origin write guard and a mime allowlist + size cap before touching storage.
- **Delete is owner-scoped.** Removing a photo takes a URL from the client, so re-derive the key and
  compare the key's owner segment with the authenticated owner; anything else is a 404, not a delete.
  "Delete whatever URL you were handed" is an arbitrary-object-delete primitive.
- **Unconfigured storage answers 503 on write and 404 on read** — never 500, and never a fake
  success. The UI shows the honest line ("Upload is not set up yet.") instead of pretending.

## Key validation is an allowlist, not sanitisation

Rebuild the key from parsed parts (`<prefix>/<id>/<uuid>.<ext>`) and return `null` → 404 for
anything that does not match exactly. Reject a segment containing `/`, `..`, a leading or trailing
dot, an encoded separator, a filename that is not a uuid, an extension outside the allowlist, and
another feature's prefix. A character-class pattern like `[A-Za-z0-9._~-]+` still admits `..` —
anchor the id pattern so a dot cannot start or end it.

## The config field that does not exist (the expensive one)

Symptom: the write path answers "storage not configured" in **every** environment, production
included, while every env var is demonstrably present on the host. Cause: the module reads
`cfg.<field>` where the config object has no such key — the bucket is resolved somewhere else (per
course, per catalog entry), so the read yields `undefined`, which never throws and silently selects
the fail-closed branch. Add the field to the config with the env fallbacks in order, and only then
trust a single green unit test, because the tests inject their own `cfg` and cannot see this.

## Proving it: one real round trip, real credentials, no printed secrets

1. **Filtered env file, never argv.** `umask 077; grep -E '^(R2_|CLOUDFLARE_)' .env.local >
   /tmp/r2.env`, then run the probe with `node --env-file=/tmp/r2.env probe.mjs`, and `rm` the file
   afterwards. A credential never appears in a command line, a shell history, or a transcript.
2. **Run against the built artifact, not a dev server**, so the bytes you exercise are the bytes that
   deploy.
3. **Assert the whole lifecycle in one script and print the evidence:** POST the smallest valid image
   (a 1×1 PNG buffer) → 200 + returned URL; GET it → status, content-type, cache-control, and byte
   equality with what was uploaded; DELETE it → `{deleted: true}`; GET again → 404 **with a
   cache-busting query (`?cb=1`) and the `cf-cache-status` header read**, because the un-busted URL
   can keep answering 200 from the CDN edge for the lifetime of a long TTL and would otherwise make
   you report a deletion that did not take effect; and a delete of
   that same URL by a DIFFERENT owner → 404. Then delete the probe object.
4. **Do not write a probe that has to fake a session.** The admin API token reaches the write route
   (the app's write guard accepts it), so the round trip needs no login and no real user's data.
   Use a synthetic owner id that belongs to no record, so the only lasting artifact is the object you
   delete at the end. If a real owner id is unavoidable, prove the object was removed and say so.

## Two behaviours to decide explicitly

- **Removing an image deletes the object**, but only when the URL is one of your own uploads — a
  preset avatar or a bundled template path is not yours to delete. Removal takes effect at the
  storage layer immediately and at the visitor's CDN edge within the cache TTL, so keep the TTL
  short if "Remove" is a promise the UI makes.
- **An upload that is never saved leaves an orphan object.** Accept it (unreferenced and harmless) or
  sweep by prefix age; do not delete on every keystroke, and do not keep an object alive by refusing
  to clean up either.

## Absolute URLs when another host renders the app's pages

If a marketing/static host serves the page through a bridge that forwards only the HTML (not the
images), then every asset URL the app's public API emits into that page must be **absolute against
the app origin** (`config.appUrl` + path). A relative `/avatars/x.webp` is correct on the app host
and 404s for the visitor reading the marketing host — the page renders with a broken hero and
nothing in the app's own tests notices. Emit absolute for images, keep in-app links relative, and
verify by curling the MARKETING url and reading the `src` attributes in the served HTML.
