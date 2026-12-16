# Publishing a local repo, and proving it landed

Depth for `github-publish-and-verify`. Two halves: what to check before the push, and how to prove it afterwards.

## 1. Pre-push secret scan (only what git will publish)

Session, attempt and platform tokens usually live in gitignored state files, so a disk-wide grep is noise. Scan exactly the set git would send:

```bash
cd <repo>
TOKEN='<the live token literal, if one has been seen this session>'

# what git will publish
git ls-files -co --exclude-standard

# 1. the known token literal anywhere in the tree (shows whether it is ONLY in ignored files)
grep -rlF "$TOKEN" . --exclude-dir=.git --exclude-dir=.venv

# 2. generic secret shapes, restricted to publishable files
git ls-files -co --exclude-standard | while read -r f; do
  grep -qIE 'sk-[A-Za-z0-9]{20}|ghp_|gho_|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|xoxb-' "$f" && echo "HIT: $f"
done
```

A token appearing only in files that `git status --ignored --short` shows as ignored (`.env`, `.interview.env`, `.interview_state.json`, token caches) is not being published. Confirmed-ignored means the push is clean; report that in one clause instead of silently doing nothing. Never print the secret value into the transcript.

Before a first publish from a scaffolded repo, glance at what `.gitignore` holds back and confirm the runtime dirs are covered (`.venv/`, `__pycache__/`, `.pytest_cache/`, `.ruff_cache/`). An untracked `.venv` is the common accidental bulk-add.

## 2. Batch publishing several repos

Per repo: resolve the path, `git remote -v` (if `origin` exists, only commit and `git push -u origin <branch>`), commit outstanding changes, then create and push. An empty tree is fine: nothing to commit just removes the commit step.

```bash
cd <repo>
gh repo create "$(basename "$PWD")" --public|--private --source=. --remote=origin --push --description "<one line>"
```

Repos are namespaced per owner, so reusing the local directory name is safe; check `gh repo list <owner> --limit 30` first when the name may already exist under a different local path. Prefer HTTPS remotes (gh's default) for repos under `~/Desktop`.

## 3. Prove it landed (three independent checks)

`gh repo create --push` echoes a URL even when the push is partial, and a tracking branch in `git status` only proves the local ref moved. Confirm against GitHub:

```bash
OWNER/REPO=owner/repo; LOCAL_PATH=.

# a. visibility, default branch, GitHub-side push timestamp
gh repo view "$OWNER/REPO" --json name,visibility,url,pushedAt,defaultBranchRef \
  --jq '"\(.name) | \(.visibility) | \(.defaultBranchRef.name) | pushed \(.pushedAt) | \(.url)"'

# b. the remote really has the branch you think
git ls-remote --symref "https://github.com/${OWNER/REPO}.git" HEAD

# c. blob count at remote HEAD vs local tracked files
gh api "repos/${OWNER/REPO}/git/trees/HEAD?recursive=1" --jq '[.tree[]|select(.type=="blob")]|length'
git -C "$LOCAL_PATH" ls-files | wc -l
```

Counts must match: local tracked files after the commit equal blobs at remote HEAD. A mismatch means ignored files were swept in or a path was never staged, so inspect before reporting success. Git does track intentionally empty files, so a 0-byte placeholder counts on both sides; that is not a mismatch.

Run all three per repo and, when several went up, collapse them into one compact block with a line per repo. Same evidence standard as any other external write: a successful command is not a successful task until the target has been read back.
