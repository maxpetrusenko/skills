# Deploy built static output via GitHub Actions workflow_dispatch + external verify

Use when a Next.js/static repo deploys to a Cloudflare Pages project through a repo GitHub Actions workflow (rather than direct `wrangler pages deploy`), and you need to ship a built output (e.g. a noindex preview page) without touching an in-flight feature branch.

## Push a clean branch, dispatch on it

`workflow_dispatch` accepts a ref. Build the branch off `origin/main` (never an in-flight feature branch — deploying a feature-branch state to production is a real risk), add ONLY the intended output, commit, push, then dispatch:

```bash
cd /path/to/repo
git fetch origin main -q
BR=preview-<slug>; WT=/tmp/preview-<slug>
git worktree add -b "$BR" "$WT" origin/main
# copy only the intended build/output files into the worktree, e.g.:
#   cp -R public/medium/<slug> "$WT/nextjs/public/medium/"
cd "$WT" && git add <intended-paths> && git commit -q -m "feat: export <slug> hosted preview" && git push -u origin "$BR"
cd /path/to/repo && git worktree remove --force "$WT"; git worktree prune

gh workflow run <workflow.yml> --repo <owner>/<repo> --ref "$BR"
sleep 6
RUN=$(gh run list --repo <owner>/<repo> --workflow=<workflow.yml> --branch="$BR" --limit 1 --json databaseId --jq '.[0].databaseId')
gh run watch "$RUN" --repo <owner>/<repo> --exit-status
```

The workflow checks out the ref, builds from it, and deploys `wrangler pages deploy ... --branch=main` (the production branch), so the ref only needs the intended output present. `git worktree` keeps the current checkout's dirty/feature work untouched.

## Verify externally, with a fresh fetch

```bash
curl -s -o /dev/null -w "HTTP %{http_code} -> %{url_effective}\n" \
  -L -A "Mozilla/5.0" -H "Cache-Control: no-cache" --max-time 40 "$URL"
html=$(curl -s -L -A "Mozilla/5.0" -H "Cache-Control: no-cache" --max-time 40 "$URL")
echo "$html" | grep -oE "<title>[^<]*</title>" | head -1   # final title
echo "$html" | grep -oE "noindex,nofollow" | head -1        # preview mode marker
echo "$html" | grep -oE "<unique source marker>" | head -1  # a stable phrase from the page
```

- `--cache-control` is NOT a valid curl flag on macOS builds — use `-H "Cache-Control: no-cache"` to avoid a stale edge cache 404 after a just-finished deploy.
- Follow redirects with `-L`; an extensionless URL often 308s to `.../index.html`.
- Confirm content markers (title, noindex, a source marker) in the fetched body, not just the status code. A 200 with the wrong/old title is not a pass.

## Benign annotation

A workflow deploy step may log `The process '/usr/bin/git' failed with exit code 128` as an annotation. This is wrangler's optional git-provenance op failing in CI, not a deploy failure — the step still concludes green and the URL serves 200. Judge the deploy by the external fetch, never by that annotation.
