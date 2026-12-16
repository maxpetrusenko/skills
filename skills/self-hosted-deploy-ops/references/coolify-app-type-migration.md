# Migrating a Coolify app to a pull-only `dockerimage` app

Use when a Coolify app still builds on the host (git-linked, `build_pack: dockerfile`) and the goal is an
app that only pulls a prebuilt image. Coolify 1.6.x behaviour; API base is the instance URL from
`~/.config/coolify/config.json` (default instance; tokens live there per instance).

## Why the field flip is not the migration

`PATCH /applications/{uuid} {"docker_registry_image_name":"…","docker_registry_image_tag":"…"}` returns 200
and the app will RUN the registry image — but the record is still a git app. Every deploy still logs
`Importing <repo>:<branch> (commit sha …) to /artifacts/<deployment_uuid>` (a repo clone on the box) and
only skips the compile because that commit's tag exists locally. `build_pack` cannot be changed
(`422 The selected build pack is invalid`) and the app type is fixed at creation, so the only pull-only end
state is a NEW app.

## 1. Create the image app

CLI (preferred — it wraps the same API and takes the flags you need):

```bash
coolify app create dockerimage \
  --server-uuid <server> --project-uuid <project> --environment-name production \
  --docker-registry-image-name ghcr.io/<owner>/<repo> --docker-registry-image-tag latest \
  --ports-exposes 3000 --domains https://tmp.example.com \
  --name <app>-image --health-check-enabled --health-check-path /api/status
```

API equivalent: `POST /api/v1/applications/dockerimage`. A minimal body (project/server/environment/image/
ports) succeeds; extra fields are what 422, so add them one at a time when debugging a create.
`project_uuid` from `coolify project list`, `server_uuid` from `coolify server list`, environment from
`coolify project get <project>`.

## 2. Copy the env and verify it by HASH, never by printing

```bash
coolify app env list <old> --format json --show-sensitive > ~/.hermes/state/app-env.json
# json -> 0600 .env (values never printed to the transcript)
chmod 600 /tmp/app.env
coolify app env sync <new> --file /tmp/app.env --runtime --is-literal
```

- `--is-literal` for ALL values is the safe choice: a secret containing `$` must not be interpolated.
- Parity check: sha256 each value per key on both apps and diff the maps. Expect identical key sets and
  zero mismatches; print only the mismatched KEYS.
- Values can come back blank from `/envs` on some rows; the CLI `--show-sensitive` export is the reliable
  source for the copy, and the running container (`docker exec <c> printenv <KEY>`) is the source of truth
  when a single value is in doubt.

## 3. Config the copy does not carry

- Health check: `health_check_enabled`, `health_check_path`, `scheme`, `method`, retries — set them
  explicitly; a missing health check makes a broken boot look like a healthy deploy.
- Memory/CPU limits, `custom_labels`, `ports_exposes`, `ports_mappings`, persistent storages: compare
  `coolify app get` output between the two apps and copy anything non-default.
- Domain: `{"domains":"https://<live-host>"}`. A host still claimed by another app returns
  `409 Domain conflicts detected` naming the holder — add `"force_domain_override": true` rather than
  editing the other app first (see the cutover below).

## 4. Pin the tag per deploy (a dockerimage app has no git link)

Nothing resolves a commit for the app, so the pipeline must set the tag it wants pulled, immediately
before triggering:

```bash
PATCH  /api/v1/applications/<uuid>  {"docker_registry_image_tag":"<full-commit-sha>"}
ssh <host> 'sudo docker pull <image>:<sha>'                    # pre-pull
POST   /api/v1/deploy              {"uuid":"<uuid>","force":true}
# prove: docker inspect <container> --format '{{.Image}}' == the pre-pulled image id (host-side)
```

Tag equality alone is not proof; the image ID equality is (pitfall 36). Rollback is the same three calls
with an older built sha — no revert, no rebuild.

## 5. Cutover without a gap

1. Deploy the new app on a temporary host and verify it on the box (`docker exec` the loopback port), so the
   live app is untouched until this point.
2. Give the new app the live domain with `force_domain_override: true`. Both apps now answer the same Host
   with the same image, so traffic is correct on either while the proxy settles.
3. Verify the live host, then stop the OLD app — **while watching the live probes**, because stopping a
   git-linked app has been observed taking the new app's container down with it. Recovery is
   `coolify app start <new-uuid>`, well under a minute.
4. Keep the old app stopped (not deleted) until the new one has served real traffic; then delete it.
5. Remove the retired app's GitHub deploy key (`DELETE /repos/<o>/<r>/keys/<id>`) and prove the build host's
   clone still fetches (`git fetch` in the builder's checkout) — the builder must keep working.

## 6. Token abilities, and what a starved runner costs you

- Coolify API tokens carry `abilities`: `["*"]`, `["read","write","deploy"]`, `["root"]`. A
  deploy-only token can `POST /deploy` but fails the tag `PATCH` with 401/403 — check abilities before
  blaming the pipeline (`select name, abilities, last_used_at from personal_access_tokens` in `coolify-db`).
- `POST /deploy` plus the tag `PATCH` IS the whole deploy, so a queued/starved CI deploy job is never a
  blocker: run the three calls by hand, prove the image ID, and let the pipeline reproduce it later.
- Coolify's CLI has no `--build-pack` flag and no `deploy` subcommand in 1.6.x: `app create|update|env|…`
  plus `deployments list|logs`. Use the API for anything the CLI does not expose.

## 7. Repoint EVERY workflow that can deploy this app — a fallback that still builds on the box undoes the migration

Converting the app removes the on-box build for the pipeline you converted, not for the others. A repo with
a primary image pipeline AND a legacy fallback deploy workflow will, on its own trigger, clone the branch and
compile on the production host again — the same OOM the conversion exists to remove. Audit by what each
workflow's trigger can actually reach, not by its name:

`grep -n 'paths:\|on:\|runs-on\|/api/v1/deploy\|docker buildx\|/artifacts/build.sh' .github/workflows/*.yml`

- Repoint the fallback's build step at the BUILD host and its pre-pull at the PRODUCTION host (they are
  different machines with different secret families), then let it trigger the pull.
- Make the fallback pin the tag itself (section 4). With no git link, a fallback that triggers a deploy
  without setting `docker_registry_image_tag` pulls whatever tag the app last stored — an older build,
  silently.
- Prove it on the LOG, not the config: a correct deploy contains no `Importing <repo>:<branch> to
  /artifacts/…` line and no `bash /artifacts/build.sh`. Also confirm the retired app record no longer carries
  `git_repository`, that its GitHub deploy key is deleted, and that the build host's clone still fetches.
