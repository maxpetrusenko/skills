#!/usr/bin/env bash
# PHASE 1 — reuse the verified image of this exact tree, as a standalone testable script.
#
# Extracted from the working TantraStudio `.github/workflows/build-push-image.yml` step "Reuse the
# verified image of this exact tree when the lane already built it". Behaviour is identical:
#   * content-addressed by TREE (a moved trunk produces a different tree and therefore no tag, so the
#     fallback to a full build is a property of the key, not of extra logic);
#   * a plain retag would be WRONG when the image bakes a release identity, so the reused image is
#     RE-STAMPED from a two-line Dockerfile that only re-declares RELEASE_SHA / RELEASE_IMAGE —
#     layer-identical provided those lines live in the final stage, after the compile;
#   * FAIL-OPEN: no tag, unreadable registry, failed pull, failed re-stamp => reused=false and the
#     caller builds from scratch.
#
# Usage (in a workflow step on the deploy seat, after `needs: verify` and registry login):
#   - name: Reuse the verified image of this exact tree
#     id: reuse
#     run: bash .ci-platform/image-reuse.sh
#   - name: Build and push the image
#     if: steps.reuse.outputs.reused != 'true'
#
# Env: REGISTRY, IMAGE_NAME, GITHUB_SHA, GITHUB_OUTPUT (or --out FILE), optional: TREE,
# RELEASE_IDENTITY=0 to do a plain retag instead of a re-stamp, WAIT_ATTEMPTS (default 12) and
# WAIT_SECONDS (default 10) for the bounded wait when main reaches the registry before the candidate
# finished publishing. IMAGE_SOURCE_LABEL sets the OCI source label for the re-stamp.
set -uo pipefail

out="${GITHUB_OUTPUT:-/dev/stdout}"
registry="${REGISTRY:?}"
image="${IMAGE_NAME:?}"
sha="${GITHUB_SHA:?}"
attempts="${WAIT_ATTEMPTS:-12}"
wait_s="${WAIT_SECONDS:-10}"
restamp="${RELEASE_IDENTITY:-1}"

emit() { printf '%s\n' "$1" >> "$out"; }
emit "reused=false"                     # ALWAYS start fail-open

tree="${TREE:-$(git rev-parse 'HEAD^{tree}' 2>/dev/null || true)}"
if [ -z "${tree:-}" ]; then
  echo "::warning::could not compute this commit's tree; doing the full build"
  exit 0
fi
base="${registry}/${image}:tree-${tree}"
echo "TREE=${tree}" >> "${GITHUB_ENV:-/dev/null}"

if ! command -v docker >/dev/null 2>&1; then
  echo "::warning::docker is not available here (tree ${tree}); doing the full build"
  exit 0
fi

found=false
for attempt in $(seq 1 "$attempts"); do
  if docker manifest inspect "$base" >/dev/null 2>&1; then
    found=true
    break
  fi
  echo "no image for tree ${tree} yet (attempt ${attempt}/${attempts}), waiting..."
  sleep "$wait_s"
done
if [ "$found" != true ]; then
  echo "no published image for tree ${tree} after $((attempts * wait_s))s - this job will do the full build"
  exit 0
fi
echo "published image for tree ${tree}: ${base}"

ctx="${RUNNER_TEMP:-/tmp}/reuse-context"
mkdir -p "$ctx"
if [ "$restamp" = "1" ]; then
  cat > "${ctx}/Dockerfile" <<EOF
FROM ${base}
ENV RELEASE_SHA=${sha}
ENV RELEASE_IMAGE=${registry}/${image}:${sha}
EOF
  [ -n "${IMAGE_SOURCE_LABEL:-}" ] && printf 'LABEL org.opencontainers.image.source=%s\n' "${IMAGE_SOURCE_LABEL}" >> "${ctx}/Dockerfile"
  tags=(--tag "${registry}/${image}:${sha}" --tag "${registry}/${image}:latest")
  [ -n "${IMAGE_SOURCE_LABEL:-}" ] && tags+=(--label "org.opencontainers.image.source=${IMAGE_SOURCE_LABEL}")
  if docker pull "$base" && docker buildx build --push "${tags[@]}" "$ctx"; then
    echo "re-stamped the verified image for tree ${tree} as ${sha}"
    emit "reused=true"
  else
    echo "::warning::reuse path failed for tree ${tree}; falling back to the full build"
  fi
else
  # No baked release identity: a plain retag is equivalent. Keep the original labels.
  if docker pull "$base" && docker tag "$base" "${registry}/${image}:${sha}" && \
     docker push "${registry}/${image}:${sha}" && docker tag "$base" "${registry}/${image}:latest" && \
     docker push "${registry}/${image}:latest"; then
    echo "retagged the verified image for tree ${tree} as ${sha}"
    emit "reused=true"
  else
    echo "::warning::reuse path failed for tree ${tree}; falling back to the full build"
  fi
fi
