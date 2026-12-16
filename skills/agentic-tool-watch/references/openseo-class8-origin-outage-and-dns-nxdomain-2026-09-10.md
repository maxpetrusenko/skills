# AEO failure class 8 — origin app stack vanished (503 "no available server") + sibling-host DNS NXDOMAIN

Found 2026-09-10 on `ai-math-tutor` / `aitutor.maxpetrusenko.com`. First class in the taxonomy where
the site is **entirely unreachable** and every metadata probe is moot. Probe availability **before**
metadata on every daily scan.

## Signal 1 — origin app stack vanished behind a live reverse proxy

```
https://aitutor.maxpetrusenko.com/         -> 503  size=20  text/plain  body: "no available server"
https://aitutor-session.maxpetrusenko.com/ -> 503  size=20  text/plain  body: "no available server"
```

- `"no available server"` is **Caddy's** reverse-proxy body for zero healthy upstreams.
- Identical through Cloudflare (`server: cloudflare`) and direct to origin via
  `curl --resolve <host>:443:<origin-ip>` — so it is not a CDN/cache artifact and the
  class-7 header probe (`age:` / `cache-status:`) does not apply.
- Sub-paths (`/robots.txt`, `/sitemap.xml`, `/llms.txt`, nonsense path) all return the same
  20-byte 503. **No chrome-stamp 404 is reachable**, so the class-3 discriminator returns
  nothing instead of a chrome-stamp page. Absence of the chrome stamp here means "no app",
  not "clean 404".
- Contrast with a real reverse-proxy 404 (`<500B plain`, e.g. 79B `NOT_FOUND`) and with the
  class-3 chrome-stamp (2KB–50KB HTML carrying the production `<title>`).

## Signal 2 — confirm on the origin with read-only container inspection

`ssh max-vps` (Contabo `vmi3203669` @ `173.249.52.27`, key `~/.ssh/contabo_vmi3203669_ed25519`):

```
docker ps -a | grep -iE "<project>|<codename>"   # -> EMPTY: no containers at all
```

Discriminator that matters: containers merely **stopped** still appear as `Exited (0)` /
`Exited (137)`. An **empty** match means the stack's containers/service were removed entirely —
more than an OOM restart, and a redeploy is required rather than a `docker start`.

Supporting host-pressure evidence on 2026-09-10 (`uptime`, `free -m`):

| Probe | Value |
|---|---|
| load average | 14.48 / 21.98 / 18.05 |
| swap | 5058 / 5119 MB (99%) |
| exited containers | `supabase-analytics` **137**, `supabase-meta` **137** (2 days), `plunk-app` 0, `supabase-storage` 0 |

Exit **137 = SIGKILL/OOM**. On this overcommitted Contabo box, free memory *before* redeploying or
OOM kills the new containers too.

## Signal 3 — deploy pipeline silent

```
gh run list --repo <owner>/<repo> --branch main --limit 10
```

- Last `main` run was 2026-07-23; the repo's only recent commit (`ad47002`, 2026-09-04) produced
  **no workflow run at all**. Nothing rebuilt or re-created the containers.
- Correlate: repo commit date vs last workflow run vs live status. A commit with no run is the
  fingerprint of a workflow that stopped firing (`paths:` filter, `[skip deploy]` marker,
  missing secret, or a paused workflow).

## Signal 4 — sibling host lost its DNS record while still serving at origin

```
curl -s -H 'accept: application/dns-json' \
  "https://cloudflare-dns.com/dns-query?name=<old-studio-host>&type=A"
# -> {"Status":3, ...}   Status 3 = NXDOMAIN
```

- DoH is the authoritative check; `dig +short` against 1.1.1.1 / 8.8.8.8 / 9.9.9.9 agreed, and a
  nonsense-subdomain probe (`zzznonsense42.maxpetrusenko.com`) confirmed **no wildcard**.
- The app itself was healthy at the origin:
  `curl --resolve <old-studio-host>:443:173.249.52.27` → 200, 9142B,
  `<title>Tantra Studio</title>`.
- Net: live app, unreachable hostname. Classify as a DNS-record regression, not a code fix, and
  give it to the owner.

## False-positive trap — never force Host headers at the origin to test other domains

Forcing unrelated hostnames at the shared origin IP returns the *same* Caddy 503 even when their
real public domains are healthy:

```
soundvista.app   (public 200)   --resolve -> 173.249.52.27 -> 503 "no available server"
socialagent.app  (public 308)   --resolve -> 173.249.52.27 -> 503 "no available server"
```

Rule: a 503 counts as "site down" **only** when the hostname's own public DNS resolves to that
origin. Always pair the origin probe with a control sweep of ~10 other portfolio domains to bound
the blast radius before reporting a shared-infra outage.

## Fix recipe (order matters)

1. **Free memory / right-size the VPS** — root cause on this box; a redeploy into 99% swap gets
   OOM-137'd again.
2. **Re-create or redeploy the app stack** in Coolify from `main` (app UUIDs live in the repo's
   deploy runbook, e.g. `docs/coolify-fast-deploy.md`).
3. **Verify with the repo's own smoke gate**, not a manual curl:
   `pnpm smoke:prod -- --frontend-url <frontend> --backend-url <backend>/api/lessons`
4. **Re-add missing DNS records** (owner action) — the studio host had no record at all.
5. Only after the app serves: resume the normal class-1/3/6 metadata audit. Do not open a
   metadata finding on a 503.

## Scan-order rule (apply to every daily run)

Probe `https://<host>/` first. If it is not 200/301/302/308, the day's finding is the outage —
stop the metadata audit, run the origin + DNS diagnosis above, and shorten the re-audit window
(3 days, not 7/14) because availability is not a "next cycle" concern.
