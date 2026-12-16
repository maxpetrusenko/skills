# Private ops repo hygiene

Use this when creating a private GitHub repo to track local agent/control-plane operations, cron prompts, log-derived docs, scripts, and implementation plans.

Field-tested pattern from a Hermes ops repo creation session:

1. Verify GitHub identity and scopes first:
   ```bash
   gh auth status
   gh api user --jq '.login'
   git config --global user.name
   git config --global user.email
   ```
2. Check candidate repo names before creating:
   ```bash
   for r in name-a name-b; do gh repo view "$GH_USER/$r" --json nameWithOwner,isPrivate,url 2>/dev/null || echo "$r available"; done
   ```
3. Do not dump an entire runtime directory. Stage a curated repo with:
   - selected non-secret scripts
   - sanitized cron/job config extracts
   - log-derived incident/timeline docs
   - implementation plans
   - `.gitignore`, `SECURITY.md`, manifest/checksum file
   - local validator script
4. Hard-exclude secrets and live state:
   - `.env`, `auth.json`, `state.db`, `*.db`, request dumps, cookies, browser profiles, OAuth blobs, Chrome profiles, raw sessions/snapshots
5. Add a local validator that checks:
   - forbidden path names
   - common secret patterns (`gh*_`, `sk-`, `AIza`, `auth_token`, `ct0`, key/secret/password assignments)
   - Python syntax via `ast.parse`
   - Node syntax via `node --check`
   - Bash syntax via `bash -n`
6. Run the validator before committing and again after push:
   ```bash
   python3 tests/validate_repository.py
   git status --short --branch
   ```
7. Create private repo and push:
   ```bash
   git init -b main
   git add ...
   git commit -m "chore: initial private ops baseline"
   gh repo create "$GH_USER/repo-name" --private --description "Private ops repo" --source . --push
   ```
8. Workflow-scope pitfall: if push is rejected with `refusing to allow an OAuth App to create or update workflow .github/workflows/... without workflow scope`, move the workflow to a disabled template path and amend:
   ```bash
   mkdir -p docs/ci
   cp .github/workflows/ci.yml docs/ci/github-actions-ci.yml.disabled
   git rm -f .github/workflows/ci.yml
   rmdir .github/workflows .github 2>/dev/null || true
   git add docs/ci/github-actions-ci.yml.disabled
   git commit --amend --no-edit
   git push -u origin main
   ```
   Then report clearly that CI is staged, not active, until the token has workflow scope.
9. Verify privacy and file tree from GitHub, not just local git:
   ```bash
   gh repo view "$GH_USER/repo-name" --json nameWithOwner,isPrivate,visibility,url,viewerPermission,defaultBranchRef \
     --jq '{nameWithOwner,isPrivate,visibility,url,viewerPermission,defaultBranch:.defaultBranchRef.name}'
   gh api "repos/$GH_USER/repo-name/git/trees/main?recursive=1" --jq '.tree[].path' | sed -n '1,120p'
   ```
10. Run an extra secret-pattern search across the repo if tools are available. Zero matches is the expected final proof.

Reporting format for Max: short terminal-readable summary: repo URL, local path, privacy proof, validator results, caveats, and exact files/paths for plans or disabled CI templates.
