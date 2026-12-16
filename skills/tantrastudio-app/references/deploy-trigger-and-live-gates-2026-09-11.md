# Deploy trigger, live gates, and the rollout-mix trap (verified 2026-09-11)

## The chain, end to end

1. Push to `main` -> `.github/workflows/fast-coolify-deploy.yml`.
2. Job `gates` (unit + offline golden path, typecheck, lint) must pass; job `deploy`
   starts only then, and only on push to main or dispatch.
3. `deploy` SSHes to the VPS and POSTs `/api/v1/deploy`, then **polls the running
   container's image tag until it carries `${{ github.sha }}`** (Coolify tags the
   image it builds with the commit sha). A queued deploy is not a live deploy -
   without that wait, a green job only meant "accepted" and every live check graded
   the previous build.
4. `compile` -> `live-golden-path-gate.yml`, triggered by `workflow_run` on a
   **successful** `Fast Coolify Deploy` on main, runs the live golden-path gate plus
   `.github/scripts/cadence-gate.mjs` against the build that just shipped.

Jobs `e2e` and `browser` run in parallel with the deploy: they still fail the run
when red, they just no longer gate production. That split is deliberate - see
"Playwright in front of the deploy" below.

## Diagnosing "the push did not ship"

```
gh run list --workflow fast-coolify-deploy.yml --limit 5 --json databaseId,headSha,conclusion
gh run view <databaseId> --json jobs     # read PER-STEP verdicts
coolify app deployments list dj6dgxzvwuyn7e43shdtbu4m
```

- `Deploy to Coolify: skipped` = an earlier step failed. This was the real bug on
  2026-09-11: the Playwright suite was red across `nav-behavior` / `nav-submenus`
  (/blog/*, /team, /404 ...), so ONE job ran unit -> ... -> browser -> deploy and the
  deploy step never executed. No Coolify row, no new image, "fixed" commit invisible
  in production.
- No row at all + no run = a trigger problem. There is NO repo webhook
  (`gh api repos/maxpetrusenko/TantraStudio/hooks` -> `[]`) and Coolify's API is not
  internet-reachable (public `187.77.7.226:8000` times out; the CLI's default context
  is the Tailscale address `100.109.220.85:8000`). The GitHub Action IS the trigger.
- `--log-failed` on a Playwright job dumps thousands of lines; read the step
  verdicts first, then drill in.

## A rollout is not a deploy: two containers serve at once

Coolify keeps the old container healthy while the new one starts, so Traefik answers
from EITHER build for a minute or two. A live check run in that window reports a mix of
old and new behaviour and looks like a half-applied fix (2026-09-11: 4 raw-text echoes
and the canned scope boundary from the old build alongside the new human-handoff reply).
Always confirm a single image is serving before trusting a live result:

```
ssh -o BatchMode=yes -i ~/.ssh/contabo_vmi3203669_ed25519 max@173.249.52.27 \
  "sudo docker ps --format '{{.Image}}\t{{.Status}}' | grep -i tantrastudio"
```

Two lines = still rolling. One line whose tag is your sha = a clean sample.

## Ship from a CLEAN WORKTREE

The working copy at `~/Desktop/Projects/tantraStudio` can sit many commits behind
`origin/main` while its files look current. On 2026-09-11 local `main` was 1 ahead / 26
behind, origin-only files (`src/practitioner-*.js`) were missing from disk, and
`git diff origin/main -- <path>` reported untracked-but-present files as DELETED.
Committing from that tree deletes origin's newer work - the feature-preservation
failure mode. Recipe:

```
git worktree add /tmp/ts-ship origin/main -b <branch>
# for each file your lane changed, verify the base first:
git show origin/main:<path> | diff - <path>      # only YOUR change should appear
# copy ONLY those files into the worktree, then:
pnpm install --frozen-lockfile
pnpm test:unit && pnpm test:golden-path && pnpm typecheck
git add <exact files> && git diff --cached --name-only && git commit
git push origin <branch>:main
```

If `git show origin/main:<path> | diff - <path>` reveals deletions of newer work (the
workflow files bit us that way), hand-merge onto origin's version instead of copying.

## Test counts: untracked tests are not CI reality

`tests/public-chat-golden-100.test.mjs` exists on disk but is untracked, so
`pnpm test:unit` counts it locally and CI does not. Real numbers come from the clean
worktree (218 tests, not 256). Never report a local red from an untracked file as a
shipping blocker; never silence it either - say which file and who owns it.

## Live gate commands

```
node .github/scripts/cadence-gate.mjs                 # S1 loop transcript, S2 duplicate
                                                     # idempotency, S3 human handoff,
                                                     # S4 golden path, S5 widget wiring
REPORT_PATH=/tmp/cadence-gate.json node .github/scripts/cadence-gate.mjs
WAIT_FOR_DEPLOY=1 pnpm test:golden-path:live          # golden path + consent + CORS
```

Both scripts write their report even when the run fails; a 504 during a rolling restart
must never eat the verdict.
