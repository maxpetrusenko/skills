---
name: coolify-image-deploy
description: Use when migrating a Coolify app to a Docker image.
---

# Coolify: Docker-Image deploy & off-VPS builds

Hard-won findings from deploying a Next.js app (Tantra Studio) to a self-hosted Coolify 4.0.0-beta.473 on an overcommitted VPS. Coolify host `coolify.maxpetrusenko.com`; API base `http://<vps>:8000`; token is a Coolify API token (format `TEAMID|token`) — never hardcode it in code; pull it from env / the local `~/.config/coolify/config.json`.

## The field-name trap (most common mistake)
- The app record exposes **`docker_registry_image_name`** + **`docker_registry_image_tag`** — NOT `docker_image`. PATCHing `docker_image` returns `422 This field is not allowed`. The correct fields ARE writable via `PATCH /applications/{uuid}` (returns 200).
- **You CAN flip an existing Git app to a Docker image in place** (verified on this install, 2026-09: PATCHing `docker_registry_image_name` + `docker_registry_image_tag` on a Git app makes its deploys use the registry image, and keeps all env vars, FQDN, healthcheck and storage). `build_pack` stays `dockerfile` and `build_pack: "dockerimage"` is still **rejected as invalid** — don't try to change it. Flipping in place is preferable to creating a new app because the new-app route forces you to recreate ~100 env vars, the domain and the volume by hand.
- **But Coolify SILENTLY falls back to building on the VPS if the image isn't already present locally** — see the next section. Flipping in place is only safe once that fallback is neutralised.

## Create a Docker-Image app (the only real path)
`POST /api/v1/applications/dockerimage` — accepts:
```json
{"name":"...","project_uuid":"...","server_uuid":"...","environment_name":"production","docker_registry_image_name":"ghcr.io/OWNER/REPO","docker_registry_image_tag":"<immutable-sha>","ports_exposes":"3000","ports_mappings":"3001:3000"}
```
- `project_uuid` (from `/api/v1/projects`), `server_uuid` (from `/api/v1/servers`), and `environment_name` are required. `fqdn` is **not** allowed on create (422) — set it afterward. On success it auto-assigns an `*.sslip.io` validation domain (resolves to the VPS public IP) — handy for validating without DNS.
- The new app's `build_pack` will be `dockerimage`; image fields set. Set health check (`health_check_*` PATCH) and storage separately.

## Coolify API that is NOT exposed on this install
- **Registries**: `GET/POST /api/v1/registries` and `/sources` → 404. You cannot create a container registry via API.
- **Persistent storage**: `POST /applications/{uuid}/persistent-storages` → 404; PATCHing `persistent_storage` field → 422 "not allowed". So you can't mount a volume via API — set it in the Coolify dashboard, or copy data manually (see gotcha).
- **Domains**: PATCHing `fqdn` on an app → 422 "not allowed" (set domains in the dashboard).

## GHCR private-image auth on the VPS
- The Coolify **container has no `docker` CLI** (`docker: not found`) — Coolify executes Docker via the **host** as **root**. So authenticate the host root user: `sudo docker login ghcr.io -u OWNER --password-stdin` (a read:packages PAT is enough to PULL a private image; no write:packages needed). Test: `sudo docker pull ghcr.io/OWNER/REPO:sha`.
- A read-only PAT (e.g. Doppler `GITHUB_TOKEN`, `read:packages`) CAN pull but CANNOT flip a package public (`PATCH /user/packages/container/<name>/visibility` → 404). A workflow `GITHUB_TOKEN` also can't change a **user-owned** package's visibility. So keep GHCR **private** + log the VPS in.
- GHCR repo names MUST be lowercase (`ghcr.io/maxpetrusenko/tantrastudio`, not `TantraStudio`) or `docker buildx` rejects with "repository name must be lowercase".

## The no-volume data gotcha (critical)
- An app with `DATA_FILE=/data/tantra-store.json` and **no volume mount** keeps its data in the **container writable layer**. A `docker restart` preserves it; an **image recreate (deploy) wipes it**. Before any image swap, copy the data out: `docker cp <container>:/data/tantra-store.json /tmp/` then into a named volume (`docker run --rm -v vol:/dst -v /tmp:/host alpine sh -c 'cp -a /host/tantra-store.json /dst/'`). `--volumes-from` does NOT work when there's no volume (`cp: can't stat '/data/'`).
- Practically: keep app data in a **named volume mounted at `/data`** so image upgrades don't drop enrollments/purchases.

## The silent on-VPS build fallback (the expensive trap)
Setting the image fields is NOT enough. When a deploy runs, Coolify **begins its own `docker pull` of the image, abandons it before the layers finish, then logs `Image not found (<ref>). Building new image.` and builds from git on the VPS.** Symptoms and truth:
- The fallback message is buried in a long log; grep the deployment log for `Image not found` vs `image found` — that single line is the difference between a pull and a full on-VPS build.
- Coolify's own pull runs as `docker pull <ref> 2>/dev/null`, so **the reason the pull failed is deliberately hidden**. Never debug this from the pull output.
- The check appears to be effectively "is the image present in the host's local daemon". With the image already local, the same deploy logs `No configuration changed & image found (<ref>)` and takes **0 build steps**.
- Note the two phrases are near-opposites but both contain "found" — `Image not found` and `image found`. Match case-insensitively and read the whole line.

**Fix — pre-pull on the host before triggering the deploy.** From CI, SSH to the host and `sudo docker pull <registry>/<image>:<sha>` FIRST, then POST the Coolify deploy API. The image is then local, Coolify's check passes, and the build never happens. Verified end-to-end: `Building docker image -> 0`.

## Sequencing the deploy after the image exists
- A CI workflow with a `paths:` filter will not run for a commit that only touches e.g. workflow files, so **no image is published for that commit** and Coolify builds instead. Trigger the deploy from the SAME workflow that publishes the image (immediately after the push step), not from a separate push-triggered workflow.
- Wait for the tag to be genuinely visible in the registry before deploying (`docker manifest inspect <ref>`, retry ~90s). A push and an immediate deploy can race, and the loser is a silent on-VPS build.
- Prefer **immutable `<sha>` tags** over `:latest` so a deploy is traceable and rollback is `:previous-sha`. Confirm what `:latest` currently points at before relying on it — it may be older than what is live.

## Build-off-VPS pipeline (recommended for fragile hosts)
1. GH Actions `.github/workflows/build-push-image.yml`: `docker/build-push-action` with lowercase `ghcr.io/OWNER/REPO:`<sha> tags (build-args not needed if no NEXT_PUBLIC_*). Push **private**; do NOT make public.
2. On the VPS, `sudo docker login ghcr.io` with a read:packages PAT (host root).
3. Create a **new** Coolify Docker-Image app, set the immutable `<sha>` tag, copy env + health + limits + **data volume**, validate on the sslip.io domain or a mapped port, then cut over the real domain. Pull-only — no build on the VPS.
4. Never trigger a Git build on an overloaded host (swap maxed → OOM/522).

## Rollback
- Keep the old app/container intact. If the new image fails, stop it and restore the prior image/tag (immutable SHA tags make this trivial — `:91bd2aa` instead of `:latest`).
