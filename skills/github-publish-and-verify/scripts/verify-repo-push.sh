#!/usr/bin/env bash
# Verify that a repo's push actually landed on GitHub.
# Usage: verify-repo-push.sh OWNER/REPO [LOCAL_PATH]
# Exits non-zero when the remote blob count and local tracked count disagree.
set -euo pipefail

repo="${1:?usage: verify-repo-push.sh OWNER/REPO [LOCAL_PATH]}"
local_path="${2:-.}"

gh repo view "$repo" --json name,visibility,url,pushedAt,defaultBranchRef \
  --jq '"\(.name) | \(.visibility) | \(.defaultBranchRef.name) | pushed \(.pushedAt) | \(.url)"'

echo "remote HEAD: $(git ls-remote --symref "https://github.com/${repo}.git" HEAD | head -1)"

remote_blobs=$(gh api "repos/${repo}/git/trees/HEAD?recursive=1" --jq '[.tree[]|select(.type=="blob")]|length')
local_files=$(git -C "$local_path" ls-files | wc -l | tr -d ' ')
echo "blobs at remote HEAD: ${remote_blobs} | local tracked files: ${local_files}"

if [ "$remote_blobs" != "$local_files" ]; then
  echo "MISMATCH: remote and local file counts differ - inspect before reporting success" >&2
  exit 1
fi
