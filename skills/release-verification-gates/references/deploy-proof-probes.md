# Deploy-proof probe battery

Copy-paste probes for proving a release state. Each one answers a question the user will ask; run the
relevant pair before answering, and quote the output rather than a summary of it.

## Is the release pushed, and how far ahead of production?

```bash
git fetch origin
git ls-remote origin refs/heads/<branch>
git rev-list --left-right --count origin/main...<branch>     # "0  N" = N commits ahead
git rev-parse --short origin/main
```

## What does production serve right now for the thing I changed?

```bash
curl -s https://<custom-domain>/sitemap.xml | grep -c '<loc>'
curl -s -o /dev/null -w '%{http_code}\n' https://<custom-domain>/<changed-route>
curl -s https://<custom-domain>/<changed-route> | grep -c '<new-marker>'
```

Pair every production probe with the same probe against the built export or the preview, so the
answer is a delta and not a claim.

## Did the preview rebuild yet?

```bash
P=https://deploy-preview-N--<site>.netlify.app
for i in $(seq 14); do
  printf 't+%ss: old=%s new=%s\n' "$((i*20))" \
    "$(curl -s -m 20 "$P/" | grep -c '<old-string>')" \
    "$(curl -s -m 20 "$P/" | grep -c '<new-string>')"
  sleep 20
done
```

Grep the rendered HTML for both the removed and the replacement string: 0 plus 1 is the proof.

Prefer this to `netlify api listSiteDeploys`, whose output contains multi-line strings that break a
plain `json.loads` (`strict=False` or `raw_decode` from the first `[` only papers over it); the build
state was never the question anyway.

## Route battery on the new build

```bash
P=https://deploy-preview-N--<site>.netlify.app
for u in / /pricing /blog /blog/<slug> /faq; do
  printf '%-18s ' "$u"
  curl -s -o /dev/null -w '%{http_code} ' -m 25 "$P$u"
  curl -s -m 25 "$P$u" | grep -c 'application/ld+json'
done
```

Run it on every route you touched plus the marketing entry points, because a schema or header change
usually breaks one route nobody thought about.

## Is the functions layer live, without side effects?

```bash
curl -s -o /tmp/resp.txt -w 'status=%{http_code}\n' -m 30 \
  -X POST -H 'Content-Type: application/json' \
  -d '{"email":"not-an-email"}' "$P/api/subscribe"
head -c 200 /tmp/resp.txt
```

A validation rejection (400 plus a JSON error body) proves the function is deployed and reachable while
sending no mail and writing no rows. Never probe a live write endpoint with a valid payload to "check
that it works".

A function-backed route can 500 under `next dev` (no functions runtime) and be 200 on the preview —
check the hosted build before reporting a local 500 as a release bug.

## Did MY commit reach the RUNNING container? (Docker/Coolify hosts)

```bash
# what is serving, and how long has it been up (a few seconds of uptime = you graded a swap)
ssh <host> "docker ps --format '{{.Names}}|{{.Image}}|{{.Status}}' | grep -i <app>"
# if the app exposes its revision, read it instead of inferring anything
curl -s https://<host>/api/status | python3 -c "import json,sys;print(json.load(sys.stdin).get('release'))"
# proof the ARTIFACT carries the new copy, including lazily-fetched client chunks
ssh <host> "docker exec <container> grep -ro '<new-copy>' /app/.next | head -5"
```

A client component that is dynamically imported is NOT in the page's initial HTML, so
`curl <page> | grep '<new-copy>'` prints 0 on a build that genuinely contains it. Grepping the built
output answers the artifact question; the page probe answers the rendering question. Report both.

The image tag is the strongest single fact (deployed short sha == `git rev-parse --short origin/main`),
and a `/api/status`-style revision endpoint makes it a one-call answer. A green pipeline alone is not
it: when the deploy job sits behind a `needs:` chain, the image can be built and pushed while nothing
shipped.

## Remote probe scripts: keep the heredoc's stdin free

```bash
ssh <host> 'bash -s' <<'REMOTE'
C=$(docker ps --format '{{.Names}}' | head -1)
docker exec "$C" grep -rc '<copy>' /app/.next        # no -i here, see below
echo done
REMOTE
```

`docker exec -i` (or any command that reads stdin) consumes the heredoc feeding `bash -s`, so every
line AFTER it silently never runs: the call returns exit 0 with partial output, which reads like a
broken or empty remote. Drop `-i` for non-interactive execs, or hand the reader its own stdin
(`< /dev/null`). Same class: `psql` via `docker exec -i` inside a remote script. End the script with a
line that always prints (`echo done`) so truncation is visible rather than silent.

## Aggregate data probes (no personal data in the transcript)

```bash
# row count
curl -s -D - -o /dev/null "$U/rest/v1/<table>?select=id&limit=1" \
  -H "apikey: $K" -H "Authorization: Bearer $K" -H 'Prefer: count=exact' | grep -i content-range
# counts by a low-cardinality column (status/state) — no PII columns selected
curl -s "$U/rest/v1/<table>?select=status&limit=5000" -H "apikey: $K" -H "Authorization: Bearer $K" \
  | python3 -c "import json,sys,collections;rows=json.load(sys.stdin);print(dict(collections.Counter(r.get('status') for r in rows)))"
# column names only, zero rows returned
curl -s "$U/rest/v1/" -H "apikey: $K" -H "Authorization: Bearer $K" \
  | python3 -c "import json,sys;print(sorted(json.load(sys.stdin)['definitions']['<table>']['properties']))"
```

`content-range: */0` means the table is empty — say "zero rows, measured", not "nobody signed up"
inferred from something else. If a query 401s, test the other credential variable name with
`len`/prefix before concluding anything.

## Prove a removal

```bash
# source sweep first (fast, catches code paths)
grep -rniE '<name>|<email>|<handle>' <src> <functions> <public> 2>/dev/null | grep -v node_modules
# then the rendered surface (the only proof the user sees)
for u in / /about /pricing; do printf '%-10s %s\n' "$u" "$(curl -s -m 25 $P$u | grep -c '<name>')"; done
```

Expect 0 everywhere and the replacement string present. Then list what the sweep cannot reach:
account-dashboard fields (app-store listing contact), DNS, third-party profiles, cached snippets.
