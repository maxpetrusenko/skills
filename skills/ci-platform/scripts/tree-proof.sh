#!/usr/bin/env bash
# PHASE 2 — exact-tree proof lookup, as a standalone testable script.
#
# Semantics are identical to the production step in
# `.github/workflows/build-push-image.yml` ("Prove this tree was already verified green by a queue
# candidate"): fail-open, tree identity (never commit-sha equality), the candidate's `verify` job must
# be completed/success on a run of THIS workflow on a candidate branch, within a window, and the
# landing actor must be a lane actor.
#
# HTTP is `gh api` piped to a LOCAL `jq`. Two traps decided that shape:
#   * node's built-in fetch can fail with UNABLE_TO_GET_ISSUER_CERT_LOCALLY on hosts without a CA
#     bundle for node (it works in CI and fails on a laptop, which is the worst combination);
#   * **`gh api --jq` is gojq-based and REJECTS `--arg`/`--argjson`** — it exits 1 with
#     "unknown flag: --arg", which a fail-open lookup silently swallows. Never write a lookup that
#     can only fail open: run the filter through a real jq instead.
#
# Usage (in a workflow step, with the workflow's own token and `actions: read`):
#   - name: Prove this tree was already verified
#     id: tree_proof
#     env:
#       GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
#       LANE_ACTORS_RAW: ${{ vars.DEPLOY_LANE_ACTORS }}
#     run: bash .ci-platform/tree-proof.sh
#   - name: Install dependencies
#     if: steps.tree_proof.outputs.skip != 'true'
#
# Requires: GITHUB_REPOSITORY, GITHUB_SHA, GITHUB_REF, GITHUB_ACTOR, GH_TOKEN, GITHUB_OUTPUT, gh, jq.
# Optional: WORKFLOW_FILE (default build-push-image.yml), CANDIDATE_PREFIX (default gitea-mq/),
#           PROOF_WINDOW_HOURS (default 24), VERIFY_JOB_NAME (default verify), TREE, MAX_RUNS (50).
#
# Writes: skip=true|false, and on a hit proof_run=<id> / proof_job=<id>. ANY error => skip=false.
#
# Local test (proves the whole path end to end, read-only):
#   GITHUB_OUTPUT=/tmp/tp.out GITHUB_REPOSITORY=<owner>/<repo> GITHUB_SHA=<landed sha> \
#   GITHUB_REF=refs/heads/main GITHUB_ACTOR='<app-slug>[bot]' LANE_ACTORS_RAW='<app-slug>[bot]' \
#   GH_TOKEN=$(gh auth token) bash tree-proof.sh
set -uo pipefail

repo="${GITHUB_REPOSITORY:?}"
sha="${GITHUB_SHA:?}"
ref="${GITHUB_REF:?}"
actor="${GITHUB_ACTOR:-}"
out="${GITHUB_OUTPUT:-/dev/stdout}"
workflow="${WORKFLOW_FILE:-build-push-image.yml}"
candidate_prefix="${CANDIDATE_PREFIX:-gitea-mq/}"
window_hours="${PROOF_WINDOW_HOURS:-24}"
verify_job="${VERIFY_JOB_NAME:-verify}"
max_runs="${MAX_RUNS:-50}"

export HTTPS_PROXY="" HTTP_PROXY=""    # a set proxy breaks gh/API traffic on some self-hosted boxes
tree="${TREE:-$(git rev-parse 'HEAD^{tree}' 2>/dev/null || true)}"

emit() { printf '%s\n' "$1" >> "$out"; }
emit "skip=false"                       # ALWAYS start fail-open

if [ "$ref" != "refs/heads/main" ]; then
  echo "ref ${ref} is not main - always running the full verify here"
  exit 0
fi
if [ -z "${tree:-}" ]; then
  echo "could not compute this commit's tree - running the full verify"
  exit 0
fi

# ACTOR GATE: only a landing by a lane actor may skip. An unconfigured lane yields ',,' and matches
# nobody, so nobody can obtain a skipped verify for content the lane did not land. Both sides are
# comma-padded so a short actor name cannot match a longer list entry.
case ",${LANE_ACTORS_RAW:-}," in
  *",${actor},"*) echo "landing actor ${actor} is a lane actor (tree ${tree})" ;;
  *) echo "landing actor ${actor} is not a lane actor - running the full verify"; exit 0 ;;
esac

for dep in gh jq; do
  command -v "$dep" >/dev/null 2>&1 || { echo "${dep} is not installed here - running the full verify"; exit 0; }
done

cutoff=$(( $(date -u +%s) - window_hours * 3600 ))
if ! runs=$(gh api "repos/${repo}/actions/workflows/${workflow}/runs?per_page=${max_runs}" 2>/dev/null \
  | jq -r --arg p "${candidate_prefix}" --arg self "${sha}" --argjson cutoff "${cutoff}" '
      .workflow_runs[]
      | select(.event == "push")
      | select(.head_branch != null and (.head_branch | startswith($p)))
      | select((.created_at | fromdateiso8601) >= $cutoff)
      | select(.head_sha != $self)
      | "\(.id) \(.head_sha)"'); then
  echo "proof lookup unavailable (gh api or jq failed) - running the full verify"
  exit 0
fi

candidates=$(printf '%s\n' "${runs:-}" | grep -c . || true)
echo "landed tree ${tree}; candidate runs considered: ${candidates}"

while read -r run_id run_sha; do
  [ -n "${run_id:-}" ] || continue
  cand_tree=$(gh api "repos/${repo}/commits/${run_sha}" 2>/dev/null | jq -r '.commit.tree.sha // empty') || true
  [ -n "${cand_tree:-}" ] || continue
  [ "${cand_tree}" = "${tree}" ] || continue
  proof_job_id=$(gh api "repos/${repo}/actions/runs/${run_id}/jobs" 2>/dev/null \
    | jq -r --arg j "${verify_job}" \
        '.jobs[] | select(.name == $j) | select(.status == "completed" and .conclusion == "success") | .id' \
    | head -1)
  if [ -n "${proof_job_id:-}" ]; then
    echo "PROOF: tree ${tree} == candidate run ${run_id} (${run_sha:0:8}), job ${proof_job_id} completed/success"
    emit "skip=true"
    emit "proof_run=${run_id}"
    emit "proof_job=${proof_job_id}"
    {
      echo "### Verify SKIPPED - this tree was already verified by a queue candidate"
      echo "proof_run: ${run_id}  proof_job: ${proof_job_id}  candidate: ${run_sha}"
    } >> "${GITHUB_STEP_SUMMARY:-/dev/null}"
    exit 0
  fi
  echo "tree matches candidate run ${run_id} (${run_sha:0:8}) but its '${verify_job}' job is absent or not completed/success - not a proof"
done <<< "${runs:-}"

echo "no candidate verify proof for tree ${tree} - running the full verify"
