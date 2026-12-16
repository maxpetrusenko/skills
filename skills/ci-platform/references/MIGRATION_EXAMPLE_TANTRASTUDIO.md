# Worked example — TantraStudio

The lane in production, with app-specific details fenced off. Use this to see the pattern in a real
repo, not to copy TantraStudio's choices into a different app.

## Shape

| Thing | Value |
| --- | --- |
| Repo | `maxpetrusenko/TantraStudio` (private, Next.js, pnpm, Docker) |
| App | `app.tantrastudio.app`, Coolify app uuid `sqg8nsbluilspwmnppzlkye2` |
| Queue | gitea-mq, compose project at `/opt/gitea-mq` on the builder host, image `gitea-mq:v0.1.0-tantra.1`, public URL `https://mq.tantrastudio.app` (Cloudflare tunnel in the queue's own compose stack) |
| Queue actor | `tantra-studio-merge-queue[bot]` (App id 5013084) |
| Runner pools | `contabo-builder` (shared: verify/gates/audit/browser) and `contabo-deploy` (one seat: build/deploy/rollback/live gate) |
| Registry | `ghcr.io/maxpetrusenko/tantrastudio` — `:<sha>`, `:latest`, `:tree-<tree>` |
| Prod host | Contabo VPS (12 GB, ~49 containers, **zero free swap**) — never builds |

## Files that implement it

| File | Role | Generic or app-specific |
| --- | --- | --- |
| `.github/workflows/ci-pr-verify.yml` | PR-head required check, job named `verify` | generic shape; the six steps are app-specific |
| `.github/workflows/build-push-image.yml` | main + candidate: `verify` (with the Phase 2 proof), `build` (tree tag + reuse), `Deploy to Coolify`, `audit-untested-landing` | generic mechanics; the app-specific parts are the path manifest, image, Coolify UUID, status endpoint |
| `.github/workflows/fast-coolify-deploy.yml` | manual fallback + rollback path, same actor gate | generic idea; build-on-host is app-specific |
| `.github/workflows/rollback.yml`, `live-golden-path-gate.yml`, `schema-drift-gate.yml`, `browser-tests.yml` | rollback, post-deploy live gate, report-only gates | app-specific |
| `.github/ci/application-paths.json` | the single-source path manifest, deep-equaled by the contract test into four workflows | app-specific |
| `tests/ci-contract.test.mjs` | asserts the verify job's literal commands and the trigger path lists | generic requirement |

## The generic pipeline, as configured here

1. PR opens -> `ci-pr-verify.yml` runs job `verify` on `contabo-builder` (15 min cap), publishing the
   check the queue requires. No `push` trigger (the contract test forbids it, and the main-side gate
   lives in the build workflow).
2. Operator adds the `merge-queue` label -> the queue creates `gitea-mq/<pr>` merging the PR into main
   and runs the SAME `build-push-image.yml` on it, which publishes the image under
   `:tree-<tree>` (Phase 1) — only reachable after that candidate's `verify` is green.
3. On the candidate's green `verify`, the queue merges the pinned head to main.
4. On the main push, `verify` computes `HEAD^{tree}` and asks the Actions API whether any `gitea-mq/**`
   run of this workflow within 24h has that same tree with a `verify` job `completed/success`
   (Phase 2). Hit -> the heavy steps are `skipped` (measured ~0.90m vs ~6.2-6.4m), with `proof_run`
   and `proof_job` written to the job summary. Miss/error -> full verify.
5. `build` runs on the single `contabo-deploy` seat: it looks for `:tree-<tree>` and, when present,
   re-stamps it (two-line Dockerfile setting `RELEASE_SHA`/`RELEASE_IMAGE`) instead of recompiling,
   then pushes `:<sha>` + `:latest`; the compile step is gated on `reused != 'true'`.
6. `Deploy to Coolify` pre-pulls `:<sha>` on the host, records the image id, PATCHes the Coolify app's
   `docker_registry_image_tag`, triggers the deploy and only goes green when the running container's
   image **id** equals the pre-pulled id (the proof it was a pull, not an on-box build).
7. `audit-untested-landing` runs with `always()` on armed main pushes and files/refreshes one
   `untested landing on main` issue when the actor is not a lane actor.
8. `live-golden-path-gate.yml` fires on `workflow_run` of the build workflow, grades the job named
   `Deploy to Coolify`, and asserts the app's `/api/status` `release.sha` equals the landed sha.

## App-specific details (do NOT port these)

- `pnpm test:unit|typecheck|lint|build` and the two Playwright specs pinned into the PR gate.
- The 24-entry application path manifest, mirrored into four workflows by the contract test.
- Coolify app uuid, host SSH secrets, `BUILD_HOST_DIR`, memory caps `5G`/`512M`, admission floors.
- `src/release-identity.js` + the `GIT_SHA`/`IMAGE_REF` build args and `RELEASE_*` env names.
- `/api/status`, the golden-path suite, the schema/SEO gates, the browser suites.
- Registry/image name and the lowercase `IMAGE_NAME` computation (`tr`, not `${VAR,,}`: one runner
  has bash 3.2).

## Measured results (n quoted)

| Metric | Value |
| --- | --- |
| identical-tree rate (candidate-path ceiling) | **11/43 = 0.26** |
| PR-head verify median | 6.12m |
| candidate verify median | 4.98m |
| main verify, proof hit | ~0.90m |
| main verify, full fallback | ~6.2-6.4m |
| clean PR-ready -> live | ~10-13m |
| flake retry rate (8 days) | 6/133 = 4.5% (~0.43m waste per landing) |

## What was measured and closed (do not re-open)

- **Turborepo engine wrap: rejected.** PR closed `wontfix`, never merged: it lost the tree_proof gate
  and wrapped `pnpm test:unit` in a way the CI contract test reads as a hidden required command.
- **Cross-job caching: measured out.** eslint 0-2% across jobs, tsc none/slower than cold, the
  bundler cache cannot leave the workspace without bespoke copying; the candidate-path ceiling is
  0.26, so a perfect cache still cannot pay for its machinery.
- **Phase 2 proof reuse is the practical optimum** under these measurements.
