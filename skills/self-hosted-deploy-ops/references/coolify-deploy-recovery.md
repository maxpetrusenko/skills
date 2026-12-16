# Coolify Stuck-Rollout Recovery (social-poster / agent-persona / ai-math-tutor)

Validated 2026-08 on the social-poster Coolify app. Covers the "pipeline is green but
the site never changed" failure class.

## Access

- Server: `ssh max-vps` = root@173.249.52.27 (IdentityFile `~/.ssh/contabo_vmi3203669_ed25519`, alias in ~/.ssh/config).
- Coolify stack: `coolify`, `coolify-db`, `coolify-sentinel` containers.
- Coolify API listens on `127.0.0.1:8000` INSIDE the host (the CI deploy script SSHs and curls it).
- DB queries: write SQL to a local file, then `cat file.sql | ssh max-vps "docker exec -i coolify-db psql -U coolify -d coolify"` (inline quoting through ssh is a nightmare; the file pipe works).

## Source-of-truth tables (ground truth beats the pipeline's report)

```sql
SELECT id, deployment_uuid, application_id, status, created_at
FROM application_deployment_queues ORDER BY id DESC LIMIT 5;
-- status failed/finished; deployment_uuid is the URL segment in Coolify UI

SELECT logs FROM application_deployment_queues WHERE id = <id>;
-- logs is a HUGE JSON array of {command, output, type, timestamp} entries.
-- Parse it (python), don't grep blind. Look at the LAST visible entries:
--   "failed to copy: read tcp [IPv6...]:443: read: connection reset by peer"  -> registry pull flake (below)
--   "Deployment failed: Rolling update failed ... Failed to start container"   -> rollout never swapped

SELECT uuid, name, docker_registry_image_tag FROM applications WHERE uuid='<app-uuid>';
-- docker_registry_image_tag = the TARGET tag set at deploy START, NOT the running image.
-- After a failed rollout it can say the NEW tag while the container still runs the OLD one.
```

- `personal_access_tokens` `token` column is a Laravel Sanctum SHA-256 HASH — NOT usable as a
  `Bearer` token. Every DB token will 401 against localhost:8000. The only working token is the
  GH Actions secret (`COOLIFY_API_TOKEN`) which you cannot read. Don't burn time trying DB tokens.

## Failure 1: "deploy reported success" while the running container is the old image

The CI script (`scripts/ci/coolify-image-deploy.sh`) reads the stored `docker_registry_image_tag`
and compares it to the target. Equal => `deployment_status=skipped_same_image`, all green, NO rollout.
Classic stuck state: a rollout FAILED earlier (pull flake) but Coolify had already stored the new tag,
so every subsequent rerun no-ops. Symptom: `docker ps` shows old image sha, pipeline shows success.

Fix paths:
1. If the tag differs (normal case): pre-pull the image on the server (see Failure 2), then
   `gh run rerun <run> --failed` (re-runs only the failed job, full poll loop).
2. If same-image skip is in play: the API token is unavailable, so do the MANUAL container roll
   (Failure 3), then the stored tag matches reality and future runs are consistent.

## Failure 2: registry pull dies mid-copy over IPv6

`failed to copy: read tcp [2a02:...]:...->[2606:...]:443: read: connection reset by peer` during
`docker compose pull`. Intermittent; layers pull, one resets. Fix: pre-pull on the server so the
deploy's pull step is instant, then rerun the failed job:

```bash
ssh max-vps "for i in \$(seq 1 8); do docker pull ghcr.io/<owner>/<repo>:<tag> && break; sleep 5; done"
```

Get the exact tag from the workflow run log: `gh run view <run> --log | grep -oE 'ghcr.io/[a-z-]+/[a-z-]+:[a-zA-Z0-9._-]+' | sort -u`.

## Failure 3: manual container roll (no API token available)

Recreate the container with the new image while keeping everything Caddy/Coolify depends on.

```bash
ssh max-vps
# 1. capture env + labels
docker inspect <container> --format '{{range .Config.Env}}{{println .}}{{end}}' > /tmp/sp.env
docker inspect <container> --format '{{range $k, $v := .Config.Labels}}{{$k}}={{$v}}{{println}}{{end}}' > /tmp/sp.labels
# 2. capture the run recipe
docker inspect <container> --format 'NET={{range $k,$v := .NetworkSettings.Networks}}{{$k}}{{end}} RESTART={{.HostConfig.RestartPolicy.Name}} MOUNT={{range .Mounts}}{{.Name}}:{{.Destination}}{{end}} HEALTH={{.Config.Healthcheck.Test}}'
```

Keep: the SAME container name (Caddy routes by name on the `coolify` network via caddy_* labels),
same network, same volume, same healthcheck flags, `--restart unless-stopped`.

```bash
docker rm -f <container>
docker run -d --name <SAME_NAME> --network coolify --restart unless-stopped \
  -v <volume>:/data --env-file /tmp/sp.env --label-file /tmp/sp.labels \
  --health-cmd "<same health cmd>" --health-interval 30s --health-timeout 10s \
  --health-start-period 40s --health-retries 5 \
  ghcr.io/<owner>/<repo>:<new-tag>
```

Then verify: `docker ps` shows new image + `(healthy)`; curl the public domains; grep the served
HTML for the expected content (status 200 alone is NOT proof — the old container also returns 200).

## Verification discipline

- "Pipeline green" (Local Gates + build + Trigger Coolify Deploy + Public Canary) does NOT prove the
  container swapped. Always check `docker ps --format '{{.Names}} | {{.Status}} | {{.Image}}' | grep <app>`.
- The deploy script's canary only checks /health + /api/health — a stale container passes it.
- After a manual roll, first curl per route may hit an edge that hasn't reconnected; re-curl before
  concluding the content is missing.
