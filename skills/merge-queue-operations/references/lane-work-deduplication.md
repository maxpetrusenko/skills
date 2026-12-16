# Deduplicating the work a landing lane pays for

Use when the queue is landing correctly and the ask becomes throughput or latency: "why does a
landing take 20 minutes", "we compile the same thing twice", "the deploy seat is always busy".
Do the measurement first (this file), then the design, and never touch the enforcement rules in
SKILL.md to buy speed.

## 1. The cost stack, per landing

A landing lane with a candidate branch pays for **three verifies and two builds of one tree**:

- PR-head verify (the queue's required check, and the gate on entering the queue at all)
- candidate verify (the queue's own gate on landing)
- candidate build (same workflow as trunk, so the candidate card normally builds too)
- trunk verify (the post-merge re-verify — the layer that actually enforces identity, SKILL.md 25)
- trunk build + deploy + any armed audit

Measured example (10 landings, one self-hosted seat): verify work was ~16 of ~20.5 runner-minutes,
and trunk-side `landed -> build start` was median 8.2 min / p90 13.3 min because the trunk verify
runs first. So: the verifies are the cost, the trunk verify is the critical-path gate, and the
trunk build is usually already cheap on a warm layer cache. Sample before proposing anything.

Which API field yields which number:

| metric | source |
| --- | --- |
| PR head -> green | `repos/<o>/<r>/commits/<head>/check-runs` → the required check's `started_at`/`completed_at` |
| head green -> candidate created | the queue's own "started testing" log line (`docker logs --since 72h <svc>`) vs the head check's `completed_at` |
| candidate green -> landed | candidate check `completed_at` vs PR `merged_at` |
| landed -> build start / deploy done | the trunk `Build` run's jobs: `jobs[]` name `build` / `Deploy to Coolify`, each `started_at`/`completed_at` |
| runner-minutes | sum of every job's `completed_at - started_at` in that run, plus each check-run's own duration (head verify, candidate verify, candidate build) |

Caveats that make a comparison honest: a green head that sat un-labelled for 20 minutes inflates
`PR-ready -> live` with human latency, so exclude or quote those separately; and a candidate
branch is DELETED at landing, so capture the candidate sha while polling the branch ref and read
its check-runs by sha afterwards.

## 2. Deduplicate by tree

Tag the artifact by the tree it compiled, from every run that reaches the build job (already gated
on verify, so a tag's existence is evidence a verify passed):

```yaml
# in the build job, after the registry login
tree="${TREE:-$(git rev-parse "HEAD^{tree}")}"
docker buildx build --push --tag "$image_ref" --tag "${REGISTRY}/${IMAGE_NAME}:tree-${tree}" .
```

Then the trunk-side build first asks whether an image for **its own** tree already exists, and
consumes it when it does. Because the key is the tree, a PR merged onto a trunk that moved
during its candidate verify (SKILL.md 25) has a different tree, finds no tag, and builds fully —
the correctness of the fallback is a property of the key, not of extra logic.

## 3. The trap: baked release identity

A build-time release identity (`ARG GIT_SHA` / `ARG IMAGE_REF` → `ENV RELEASE_SHA` /
`ENV RELEASE_IMAGE`, read by the app for `/api/status` and asserted against `github.sha` by the
live gate) means a plain retag is WRONG: the reused image carries the candidate's/previous sha,
so the deploy comes up reporting a revision that is not the landing and the live gate goes red.
Re-stamp instead of recompiling:

```yaml
# a throwaway context holding only this Dockerfile
FROM ${REGISTRY}/${IMAGE_NAME}:tree-${TREE}
ENV RELEASE_SHA=${GITHUB_SHA}
ENV RELEASE_IMAGE=${REGISTRY}/${IMAGE_NAME}:${GITHUB_SHA}
```

This is layer-identical to a full rebuild of the same tree **provided those ENV lines live in the
Dockerfile's final stage, after the compile** — check where they sit before promising the saving.
Also keep whatever registry label the original build set, or the package/config consumers drift.

## 4. Fail open, and prove it fired

- Wire the reuse to a step output (`echo "reused=true" >> "$GITHUB_OUTPUT"`) and gate the compile
  step on `if: steps.<id>.outputs.reused != 'true'`. A step that fails yields an empty output, so
  every failure mode — missing tag, unreadable registry, failed pull, failed re-stamp — falls
  through to the full build. Say so in a comment; the next reader assumes it fails closed.
- **A fast build is not proof.** Read the job's `steps[]` from the jobs API: the reuse path shows
  the compile step's conclusion as `skipped`. Both a reused run and a warm full build land in the
  same few minutes, so the per-step conclusions are the only clean evidence.
- Job logs echo the step's own script before its output, and a filter that matches the script's
  text (`${...}`, `echo ...`) will "find" the reuse lines in a run that never executed them —
  filter those out, or read the step's log section directly.

## 5. Report shape

Before/after as one table (landed -> deploy complete; PR-ready -> live; runner-minutes; trunk-side
build wall; and whether the compile ran at all), each row carrying the baseline med/p90 it is
compared against, plus a one-line honest read: a deduplicated compile that was already warm saves
little wall time and ~0 runner-minutes, while the verifies are what the next phase has to move.

## 6. CLI/API quirks that cost time while measuring

- `repos/<o>/<r>/commits/<short-sha>` resolves abbreviated shas; `repos/<o>/<r>/git/commits/<short>`
  answers 404 — use the first, or expand the sha to 40 chars.
- `gh pr create` prints the PR URL, not JSON; don't feed it to a JSON parser. `gh api ... --jq`
  likewise returns plain text.
- Find a candidate's run by `actions/runs?head_branch=gitea-mq/<pr>`; after landing the branch is
  gone, so a `head_sha=` query finds nothing.
- Check-run fields are present-but-null while queued (`started_at: null`): guard before slicing
  (`(c.get("started_at") or "")[11:19]`) or your metric loop dies on the first queued check.
- Ruby's YAML 1.1 parses the `on:` trigger key as boolean `true` — a validator must read
  `d[true] || d["on"]`. Ruby YAML is otherwise the fastest way to assert a workflow edit's shape
  (job list, step order, `if:` conditions) on a host with no PyYAML.
- Candidate runs skip `deploy` and any trunk-only audit by their ref guard, so a candidate card
  legitimately shows those as `skipped` — that is not a failing candidate.
