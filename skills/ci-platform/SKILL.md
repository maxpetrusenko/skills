---
name: ci-platform
description: "Use when onboarding a repo onto Max's fast deploy lane."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [ci, deploy-lane, merge-queue, gitea-mq, exact-tree-proof, image-reuse, github-actions, self-hosted-runners]
    related_skills: [merge-queue-operations, self-hosted-deploy-ops, release-verification-gates, github-workflow, tantrastudio-project]
---

# The fast deploy lane (ci-platform)

Trigger: "make this app use our fast deploy system", "put this repo on the fast lane", "onboard
<repo> to the merge queue", "why is our deploy slow", or any request to give a repo the same
serialized-merge + exact-tree-proof + proof-based-verify pipeline that TantraStudio runs.

This skill is the **repo-agnostic playbook**. It is derived from the TantraStudio lane, which is
live and measured; it is not a proposal. `merge-queue-operations` remains the war-story skill (the
provider comparisons, the false-measurement traps, the failure archaeology) — read it when a step
here behaves unexpectedly, not to decide the architecture.

## Read these, in this order

1. `references/HANDBOOK.md` — what the architecture is, why each piece exists, the trust model, the
failure modes, rollback, metrics, and the stop criteria. **Start here.**
2. `references/CONFIG_REFERENCE.md` — every env var, secret, repo variable, runner label, App
permission, label and check name, with the measured TantraStudio values as known-good examples.
3. `references/NEW_REPO_CHECKLIST.md` — the 30-60 minute onboarding run, step by step, with the
evidence each step must produce.
4. `references/ACCEPTANCE_TESTS.md` — the ten checks that define "the lane is accepted". A lane is
not done because a landing was green; it is done when this list passes and the evidence table exists.
5. `references/MIGRATION_EXAMPLE_TANTRASTUDIO.md` — the real implementation as a worked example,
with app-specific details fenced off from the generic pattern.
6. `templates/*.yml` — the four workflow shapes to copy into the target repo.
7. `scripts/*` — the three proven helpers (tree proof lookup, tree-tagged image reuse, the
accumulating metrics collector).

## The stack, in one screen

| Piece | What it is | Failure posture |
| --- | --- | --- |
| Landing controller | gitea-mq (label-driven queue, own App credentials, own Postgres) | queue down = nothing lands, nothing deploys |
| Serialization | `GITEA_MQ_BATCH_MAX=1` + one deploy seat | queue is the only writer of trunk |
| Required check | a job named exactly `verify` on the candidate branch | no green check = no queue entry |
| Exact-tree proof | landed tree must equal a candidate tree whose `verify` was completed/success | fail-open to full verify |
| Phase 1 reuse | image published as `<registry>/<repo>:tree-<tree>` by every run past verify | fail-open to full build |
| Phase 1b re-stamp | two-line Dockerfile re-declares `RELEASE_SHA`/`RELEASE_IMAGE` | wrong-identity guard |
| Phase 2 skip | main skips the heavy verify only when a candidate proof for that tree exists | measured 0.90m vs 6.2-6.4m |
| Actor enforcement | build+deploy gated on `github.actor` in `DEPLOY_LANE_ACTORS` | unknown actor = no build, no deploy |
| Audit | untested landing on main opens/refreshes one deduped issue with the evidence | armed with the gate |
| Metrics | `scripts/collect-ci-metrics.py` accumulates verify medians, retries, proof-skip share, waste | measure before changing anything |
| Stop rule | no new build engine, no cache server, no cross-job caching below a >=30% across-job win | Phase 2 is the practical optimum |

## Hard rules (short form; the handbook has the reasoning)

1. **Trees, never branch names or commit shas.** A result is valid for `{pr, head_sha, base_sha}`;
the artifact identity is the git tree.
2. **Arm enforcement LAST.** `DEPLOY_LANE_ENFORCED=true` changes what runs; arm it after one landing
is proven end to end, or trunk silently stops deploying.
3. **Read the actor from the run the landing TRIGGERED, never from the merge commit** (an App merge
carries the generic `GitHub <noreply@github.com>` committer identity; arming that matches nobody and
fails closed).
4. **Every new mechanism fails open to the old behaviour** — missing proof, unreadable registry, API
error, timeout all end in the full verify + full build path.
5. **Read the repo's CI contract tests before touching any workflow a required check depends on.**
They grep for literal command strings; a wrapper or a dropped step condition turns the REQUIRED check
red for every candidate.
6. **A job name is an interface.** The required check name is the job key, not the workflow title;
other workflows read job names (e.g. `Deploy to Coolify`) to grade deploys. Renaming one silently
breaks a gate.
7. **Keep generic and app-specific apart.** Everything in the stack table is generic; the toolchain
commands, Dockerfile, container app id, status endpoint, golden-path checks, browser specs and
registry names are app-specific and belong in the target repo's own files.

## Generic vs app-specific (do not let the next app inherit TantraStudio assumptions)

- **Generic:** queue serialization, entry label, required check name, exact-tree proof and its
fail-open shape, tree-tagged image reuse and re-stamp, proof-based verify skip, actor enforcement,
audit issue, fallback paths, acceptance procedure, metrics collector, stop criteria.
- **App-specific:** toolchain commands (`pnpm test:unit|typecheck|lint|build`), Dockerfile and image
inputs, container host and app UUID, status endpoint and release-identity mechanism, golden-path/live
gate, browser suites, registry/image names, SSH secrets, path manifests.

## Stop criteria (do not re-open)

Treat the pipeline as accepted. Do not add a new build engine, a cache server, cross-job caching, or
another architecture phase unless a measurement is materially different (>=30% across jobs with no
change to what runs, what gates it, or who is trusted). See HANDBOOK section 16 for the measured
numbers and the closed list.
