# Deploy to the WIP-heavy site repo via a temporary worktree (2026-08-25, negative-time)

The maxpetrusenko.com repo accumulates a LOT of other agents' untracked WIP across many
`nextjs/public/medium/<slug>/` dirs. When you go to deploy a preview for a new slug, an
in-place `git checkout main` / `git pull` routinely **aborts** on untracked files that
collide with remote-tracked paths — and the colliding list keeps GROWING as you move files
aside (move one slug, the next one collides). Do NOT fight it file-by-file. Use a temporary
worktree at `main`; it never touches your messy working tree.

## Why not the stash route

The skill's older stash/scoped-add notes work when you're already on a clean-enough branch.
But when the WIP is a pile of untracked slugs and you're on a feature branch, `git stash -u`
is too broad and `git checkout main` aborts. The worktree isolates the deploy completely.

## Recipe (run from the repo root, on whatever branch you're on)

```bash
cd /path/to/maxpetrusenko.com

# 0. stage your slug files ONCE, physically (they'll be re-added in the worktree)
cp -r nextjs/public/medium/<slug> /tmp/<slug>-backup        # keep a copy

# 1. get latest remote main, then create a worktree AT main (clean checkout)
git fetch origin main
git worktree add /tmp/neg-deploy main
git -C /tmp/neg-deploy pull --rebase origin main            # ensure latest

# 2. restore your slug into the worktree, scoped-add, commit
mkdir -p /tmp/neg-deploy/nextjs/public/medium/<slug>
cp -r /tmp/<slug>-backup/. /tmp/neg-deploy/nextjs/public/medium/<slug>/
git -C /tmp/neg-deploy add -A nextjs/public/medium/<slug>/
git -C /tmp/neg-deploy status --porcelain nextjs/public/medium/<slug>/   # expect only your files
git -C /tmp/neg-deploy commit -m "feat(medium): add <slug> hosted preview"

# 3. push main, verify it landed on remote main, then tear down the worktree
git -C /tmp/neg-deploy push origin main
gh api "repos/appDevelopment-tech/maxpetrusenko.com/contents/nextjs/public/medium/<slug>/index.html?ref=main" --jq '.path'   # confirm present (the nextjs/ prefix is REQUIRED)
git worktree remove /tmp/neg-deploy --force
```

## After the push: trigger the deploy + verify (per the deploy-race pitfall)

```bash
gh workflow run "Cloudflare Pages Fallback Deploy" -R appDevelopment-tech/maxpetrusenko.com --ref main
gh run list -R appDevelopment-tech/maxpetrusenko.com --workflow "Cloudflare Pages Fallback Deploy" --limit 1 --json databaseId,headSha,status
# confirm the run's head_sha is YOUR commit, then:
gh run watch <runId>
gh api repos/appDevelopment-tech/maxpetrusenko.com/actions/runs/<runId> --jq '{conclusion,head_sha}'
# ground truth = live 200 + body markers + every asset 200. A git-128 annotation on the
# Post-Checkout step is the known cosmetic submodule warning — conclusion:success is what matters.
```

## Notes

- `git worktree add /tmp/x main` only works if `main` is not already checked out in another
  worktree. If the main working tree is on a feature branch (common here), main is free — so
  this works. If `main` IS checked out, use `git worktree add --detach /tmp/x origin/main`.
- Never `git checkout -f` or discard untracked colliding files to force a switch — that deletes
  other agents' WIP. Move-and-restore in /tmp only, or (better) avoid the switch entirely with a
  worktree.
- If you moved any colliding untracked files aside earlier, restore them afterward (preserve, never
  delete) — they might be another worker's in-progress slug.
- The worktree route ALSO avoids committing the WIP to main, which the stash route can risk.
