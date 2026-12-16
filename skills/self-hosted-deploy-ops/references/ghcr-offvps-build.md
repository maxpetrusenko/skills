# Build off-VPS via GHCR + Coolify (swap-exhausted self-hosted host)

When a self-hosted host is swap-maxed (5G/5G) with many containers, any on-host `next build` OOMs it (load → 700+, origin dies, app serves 522). Do not build on that host. Build the image on GitHub Actions, push to GHCR, and have Coolify pull it.

**Host sizing / headroom.** A git-build CAN succeed once (it is not deterministic — the same host built this app successfully one run), but it is still the operation that has killed the box before. For future deploys, use the GHCR pull path (not a git build), and keep host headroom in mind: on a ~8GB / swap-5G VPS running many containers, plan to upsize the host to 16–24GB RAM before relying on any on-VPS build or adding containers. Also mount a volume at `DATA_FILE`'s dir (e.g. `/data`) BEFORE the next image swap — the app's state currently lives in the container layer and a recreate drops it.

## 1. GitHub Actions workflow `.github/workflows/build-push-image.yml`

```yaml
name: Build & Push Image (off-VPS)

on:
  push:
    branches: [main]
    paths: ['Dockerfile', 'app/**', 'components/**', 'lib/**', 'src/**', 'public/**', 'next.config.ts', 'package.json', 'pnpm-lock.yaml', 'pnpm-workspace.yaml', '.github/workflows/build-push-image.yml']
  workflow_dispatch:

concurrency:
  group: build-push-${{ github.ref }}
  cancel-in-progress: true

env:
  REGISTRY: ghcr.io

jobs:
  build-push:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write
    steps:
      - uses: actions/checkout@v4
      # GHCR requires LOWERCASE repo in the image name
      - run: echo "IMAGE_NAME=${GITHUB_REPOSITORY,,}" >> "$GITHUB_ENV"
      - uses: docker/setup-buildx-action@v3
      - uses: docker/login-action@v3
        with: { registry: ghcr.io, username: "${{ github.actor }}", password: "${{ secrets.GITHUB_TOKEN }}" }
      - uses: docker/build-push-action@v6
        with:
          context: .
          push: true
          tags: |
            ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}:latest
            ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}:${{ github.sha }}
          cache-from: type=gha
          cache-to: type=gha,mode=max
```

`GITHUB_TOKEN` in a workflow has `packages: write`, so the push succeeds. No build args are needed if the app pulls all runtime config from Coolify env (no `NEXT_PUBLIC_*` build-time vars).

## 2. GHCR package auth facts

- Image tag must be lowercase: `ghcr.io/maxpetrusenko/tantrastudio:latest` (repo name `TantraStudio` → append `,,`).
- Packages default to **private**. A workflow `GITHUB_TOKEN` cannot change visibility of a **user-owned** package: `PATCH /user/packages/container/{name}/visibility` returns 404 on the run (GitHub hides it) — so do NOT wrap that step in `|| echo` and think it public; verify with `curl https://ghcr.io/v2/<owner>/<repo>/manifests/latest` (200 = public, 401 = private).
- A **`read:packages` PAT can pull a private image** — that is sufficient as Coolify's registry credential. Verify by exchanging a pull token:
  `PT=$(curl -s -u "<owner>:<PAT>" 'https://ghcr.io/token?service=ghcr.io&scope=repository:<owner>/<repo>:pull' | jq -r .token)` then `curl -H "Authorization: Bearer $PT" https://ghcr.io/v2/<owner>/<repo>/manifests/latest` → 200.
- Inspect the package (owner / visibility) with a packages-scope token: `GET /user/packages/container/<name>` → owner, visibility, package_type, html_url.

## 3. Coolify: switch the app to pull the image (you must CREATE a Docker-Image app, not PATCH in place)

**Verified caution: the in-place switch does NOT work.** `PATCH /api/v1/applications/{uuid}` ACCEPTS `docker_registry_image_name` + `docker_registry_image_tag` (returns 200) on an existing git-sourced app, and `docker_image`/`fqdn` are rejected ("This field is not allowed" — false-negative probe; the accepted names are `docker_registry_image_*`). BUT it does NOT change the source: the deploy still shows `commit=HEAD` and `build_pack` stays `dockerfile`, so Coolify builds from git (on-VPS) and kills a swap-exhausted host. `build_pack:"dockerimage"` is rejected (422 "The selected build pack is invalid").

**Reliable path: create a NEW Docker-Image app and cut over.**
- `POST /api/v1/applications/dockerimage` (body: `project_uuid` + `server_uuid` + `name`/`environment_name` + `docker_registry_image_name` + `docker_registry_image_tag`). Get `project_uuid` from `GET /api/v1/projects` (name→uuid) and `server_uuid` from `GET /api/v1/servers`. Verify required fields via an incomplete-body probe (422 names the missing field). **Creation returns 201 + a uuid and auto-assigns an sslip.io validation domain** (`<uuid>.<vps-public-ip>.sslip.io`) that resolves to the VPS — validate the new app there before touching the real domain (no DNS/cert setup needed). `fqdn` is NOT allowed in the POST body (422 "This field is not allowed") — set it via PATCH after. `ports_exposes` + `ports_mappings` ARE accepted at creation, so you can curl a host port directly without a domain.
- Copy the old app's env (secrets) across: `GET /api/v1/applications/{old}/envs` then `POST /api/v1/applications/{new}/envs` (only `key`,`value`,`is_preview`,`is_literal`,`comment` accepted).
- Set the new app's `fqdn` (domain you'll host) + `health_check_*` + `ports_exposes` + `limits_*` to match the old app (read them with `GET /api/v1/applications/{old}`).
- Deploy the new app (pull-only, no build) and confirm it is healthy BEFORE touching traffic; then move the domain off the old app to the new one and stop/remove the old app (two apps cannot share a Coolify domain — cut over, don't run both).
- Immutable tag: use `:${github.sha}` (or the digest) over `latest` so rollback is a tag swap.

## 3b. Authenticate the host to pull a PRIVATE image (no create-app registry needed)

Coolify's own `coolify` container has **no `docker` binary**; it drives the HOST docker (as root). So the credential Coolify uses is the host root's `~/.docker/config.json`. Authenticate the host once, and Coolify's pulls succeed:
```bash
printf '%s' "$GHCR_READ_TOKEN" | ssh <host> 'sudo docker login ghcr.io -u <github-owner> --password-stdin'
# then pre-pull the exact image so a deploy's pull is instant:
ssh <host> "sudo docker pull ghcr.io/<owner>/<repo>:<sha>"
```
This avoids the dashboard registry add entirely. Server-side `docker login` stores creds for the docker user Coolify executes as — do NOT rely on the container's user.

Cancel a queued deploy (stop it before an on-VPS build starts): `POST /api/v1/deployments/{deployment_uuid}/cancel` → `status: cancelled-by-user`. A git-sourced app's deploy shows `commit=HEAD` in `GET /api/v1/deployments/{uuid}` — that is the tell it is building, not pulling; cancel it.

Read the app's current config with `GET /api/v1/applications/{uuid}` (build_pack, git_repository, fqdn, health_check_*, ports_exposes, limits_*, docker_registry_image_name/tag).

## 3c. Data / state: the app's data file lives in the CONTAINER LAYER, not a volume

A Coolify app's runtime state file (`DATA_FILE`, e.g. `/data/tantra-store.json` for the Tantra app's enrollments/purchases) is often **not** on a volume — it lives in the container's writable layer. `docker inspect <c> --format '{{json .Mounts}}'` → `[]` and `HostConfig.Binds` → null. A container **restart** keeps that layer, but swapping the image (a recreate) **wipes it** — a migration to a new image silently drops the state.

Back it up before an image swap; the layer is NOT a volume, so `--volumes-from`/mount-the-vol finds nothing:
```bash
ssh <host> "docker cp <container>:/data/tantra-store.json /tmp/tantra-store.json"          # copy OUT (layer → host)
ssh <host> "docker run --rm -v tantra-data:/dst -v /tmp:/host alpine sh -c 'cp -a /host/tantra-store.json /dst/'"   # host /tmp → named volume
# mount that volume at /data on the NEW app
```
Persistent storage is NOT settable via the Coolify API on this install: `POST /api/v1/applications/{uuid}/persistent-storages` → 404 and the `persistent_storage` PATCH field → 422 `This field is not allowed` — so mounting the volume needs the dashboard. A helper `docker run ... alpine` pulls alpine if absent (fine), and the copy must bind the HOST `/tmp` (a pristine alpine has no `docker` CLI and no host `/tmp`).

**Before starting a whole new-app migration, confirm the CURRENT app didn't already get the change.** A git-push redeploy (Coolify rebuilds from the branch) can ship the fix on the existing container, making the migration unnecessary. Probe the LIVE response for a marker of the new code (`curl https://<host>/<page> | grep -o '<unique-new-string>'`; a favicon: download + PIL avg-color ≈ the brand gold) instead of assuming the box is stale.

What the API does NOT expose is the registry CREDENTIAL: `GET/POST /api/v1/registries` and `/api/v1/sources` both 404 on this install. So:
- If the image is PUBLIC, no credential is needed — just PATCH the image fields + `POST /api/v1/deploy`.
- If PRIVATE, add the registry in the dashboard (Container Registries → add `ghcr.io` / username `<github-owner>` / password = the `read:packages` PAT), or make the package public first. Making a user-owned GHCR package public requires `write:packages` on the OWNER's token — the workflow `GITHUB_TOKEN` can't change a user-owned package (404 on the run) and a read-only PAT can't either — so a private image realistically needs the dashboard registry add.

Coolify dashboard login: username **`root`**, password = `ROOT_USER_PASSWORD` in the `coolify` container (`docker exec coolify printenv ROOT_USER_PASSWORD`). It is NOT in Doppler (checked all projects).

## 4. Trigger danger: both workflows fire on `app/**`

Pushing `app/**` triggers the off-VPS `build-push-image` AND the legacy `fast-coolify-deploy` workflow (which POSTs `/api/v1/deploy` → on-VPS rebuild → kills the box). **Cancel the legacy run** the moment it appears: `gh run cancel <id> --repo <owner>/<repo>`.

Also: only wire `build-push-image` to call `POST /api/v1/deploy` (with `COOLIFY_TOKEN` secret) AFTER the app is switched to pull the image — before that it just retriggers an on-VPS rebuild.

## 5. Multi-stage Dockerfile

Keep the runtime stage lean and COPY the same dir list in both build and final stages (see SKILL.md pitfall 12). The off-VPS build uses the same Dockerfile, so `pnpm build` runs on the ubuntu runner (plenty of RAM), not on the host.
