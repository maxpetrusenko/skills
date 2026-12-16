# Partial deploy: ship ONE page into a CI-owned static site from a dirty repo

Use when adding a single page/article to an already-live Pages site whose deploy
directory is shared with other agents' uncommitted work (a dirty tree), or when
the site is normally published by a workflow rather than by hand.

## Rule 1 — know who owns the deploy path before you ship

Look for a workflow that deploys on push to the production branch
(`.github/workflows/*site*.yml`). If one exists, a direct
`wrangler pages deploy` is a TEMPORARY live state, not a shipped change: the next
site push makes CI redeploy that directory from git, and anything you uploaded
but never committed silently disappears.

Ship in two steps: direct upload (live now) AND commit + push (durable). Then
confirm the CI run's deploy job went green, not just that the URL served 200.

## Rule 2 — never upload the working tree of a shared repo

`wrangler pages deploy <dir>` uploads the WHOLE directory, so deploying the
working tree publishes every other agent's in-flight edits. Stage a tree from
committed state plus only your files, and deploy that:

```bash
rm -rf /tmp/staged && mkdir -p /tmp/staged
git archive HEAD site | tar -x -C /tmp/staged
cp site/blog/<new-page>.html /tmp/staged/site/blog/
cp site/sitemap.xml site/llms.txt /tmp/staged/site/   # see Rule 4 before copying shared files
cp -r site-tools /tmp/staged/                          # run the repo's own gates on the staged tree
cd /tmp/staged && python3 site-tools/validate-site.py
```

The repo validators resolve paths relative to their own location
(`Path(__file__).resolve().parent.parent / "site"`), so copying `site-tools/`
next to the staged `site/` validates the STAGED tree, not the working tree.

## Rule 3 — base on origin/main, not a stale local HEAD

`git fetch` first. If the fetched commits don't touch the directory you are
deploying, the base is equivalent — confirm, don't assume:

```bash
git diff --stat HEAD origin/main -- site/     # empty = base is equivalent
```

If they DO touch it, staging from local HEAD would roll live content back. A
local branch that is behind origin is itself the tell that a push needs care.

## Rule 4 — git stages WHOLE files, so a shared index drags in other edits

If a shared file (sitemap, index, llms.txt) already carries an uncommitted line
from someone else, `git add <file>` stages BOTH your change and theirs. Rebuild
that file from HEAD plus your change only, then stage the rebuilt version.

Corollary: check whether the other agent's additions reference files that are
NOT committed. Staging them makes the repo's own validators fail on dangling
references (e.g. sitemap URLs with no file on disk).

## Rule 5 — commit without touching anyone's working tree

Use a detached worktree at `origin/main`; no rebase, no stash, no risk to the
dirty checkout:

```bash
git worktree add --detach /tmp/wt origin/main
cp <your files> /tmp/wt/<paths>/            # only your files
cd /tmp/wt && python3 site-tools/validate-site.py
git add <your files> && git commit -m "feat(site): add <page>"
git push origin HEAD:main                   # single clean commit onto origin/main
cd - && git worktree remove /tmp/wt --force && git worktree prune
```

This yields a one-commit delta containing only your change — other agents'
uncommitted work is neither committed nor clobbered. Verify the push printed the
`<old>..<new> HEAD -> main` range.

Two setup traps when the worktree is an app lane rather than a one-commit delta:

- **`git worktree add <path> main` fails outright on a repo that already holds `main`** —
  `fatal: 'main' is already used by worktree at …` — and that is the normal state once two or three
  lanes are open. Cut the lane with an explicit branch instead:
  `git worktree add -b feat/<lane> <path> origin/main`. Do not drop the `-b` to get past the error:
  branching from a remote ref without it yields a detached HEAD, and the platform reads a detached
  worktree as non-production, so the deploy lands on a preview while printing success.
- **Symlink the env file the repo actually HAS.** A worktree carries no `.env*`, and a symlink whose
  target does not exist is worse than no symlink: `next build` aborts with
  `ENOENT: no such file or directory, stat '<worktree>/nextjs/.env'`, which reads like a broken build
  configuration rather than a dangling link. List the real checkout's env files first and link the
  ones present — `.env.local` is the common one, and a repo tracking only `.env.local.example` has no
  `.env` to link at all. Link `node_modules` from the real checkout in the same pass; a worktree has
  none, and several gates refuse to run without it.

## Rule 6 — a custom-domain 404 right after deploy is propagation

A newly added path can 404 on the CUSTOM DOMAIN for a minute or two after a
production deploy while the deploy hash URL and `<project>.pages.dev` already
serve 200. Re-check with a cache-buster (`?cb=$(date +%s)`) before debugging; it
clears on its own. Only treat a 404 as real if it persists.

If it persists, the other suspect is the production branch: run
`wrangler pages deployment list --project-name <project>` and confirm the newest
deployment reads Environment=Production, Branch=<production branch>.

## Rule 7 — if you already committed on the dirty branch, cherry-pick (don't rebase)

Committing on the shared, behind-origin branch is easy to do by accident. Do NOT
then rebase or stash the 100+ dirty files just to push it — that risks the other
agents' work. Replay the single commit in a clean worktree instead:

```bash
git worktree add -b <tmp-branch> /tmp/wt origin/main
cd /tmp/wt && git cherry-pick <your-commit-sha>     # resolve conflicts, see below
git push origin <tmp-branch>:main                   # FF onto origin/main
cd - && git worktree remove /tmp/wt --force && git branch -D <tmp-branch>
```

Then drop the now-duplicate local commit WITHOUT touching the working tree:
`git reset --mixed origin/main` (moves HEAD only; the dirty files are untouched).
Stay on the main repo for that reset — a worktree shares the object DB but not
HEAD.

Two git traps hit on the way:

- **A conflicted `git stash pop` leaves the path UNMERGED**, and
  `git checkout -- <file>` then errors `path '<file>' is unmerged`. Run
  `git reset -q <file>` first, then `git checkout -- <file>`. The stash entry is
  kept when the pop conflicts — do not drop it; the other agent's edit is still
  in there.
- **A cherry-pick can conflict even when your edits and upstream's are on
  different LINES**, if those lines sit in the same hunk (e.g. two neighbouring
  `<div class="nav-drop">` rows). Resolve by keeping upstream's line and
  re-adding only your own edit — pull the sides out with a small Python regex on
  the `<<<<<<< HEAD … ======= … >>>>>>>` block and stitch them, rather than
  hand-editing one minified line. Assert 0 `<<<<<<<` remain AND that both the
  upstream token and your new token are present.

Before committing, diff only the files you touched between your base and
`origin/main` (`git diff <base> origin/main -- <paths>`) — it tells you exactly
which of them can conflict and which are identical (no-op copies).

## Rule 8 — a tree behind origin/main is a REGRESSION, and omissions do not clean up

Rule 3 is a gate, not a formality: RUN it. Deploying from a checkout behind the remote tip
replaces current live pages with older ones and drops pages that were already shipped — measured:
the home page reverted and ~6,600 lines of live content went missing while every local validator
passed. The only early warning was the follow-up `git push` being rejected as non-fast-forward.

Recovery, in order:

1. Stop shipping from that tree.
2. Put the live site back by deploying the remote tip itself:
   ```bash
   git worktree add --detach /tmp/fix origin/main
   wrangler pages deploy /tmp/fix/site --project-name <project> --branch <production-branch>
   ```
3. Prove recovery by byte-diffing the live page against the tip's file (see Verify).
4. Re-apply your change as a fresh commit on top of the tip (Rule 5 or Rule 7), push, and let CI
   deploy it.

Two behaviours that make this hard to read:

- **Omissions do not propagate.** A deployment that lacks files the previous one had can leave
  those paths answering 200 — observed: a page and two PDFs kept serving after a deploy without
  them, while a nonexistent path correctly 404'd. The origin behaves like a union of deployments,
  so probing one arbitrary path proves nothing and cleanup-by-omission is not real. Deploying the
  correct superset is what resolves it.
- **A rejected push is protective, not a nuisance.** Non-fast-forward means the remote moved;
  rebase onto the new tip and re-verify rather than forcing, and treat it as the signal that your
  local base was never what you believed it was.

## Verify — all three hosts plus every discovery surface

```bash
for h in "https://<hash>.<project>.pages.dev" "https://<project>.pages.dev" "https://<custom-domain>"; do
  curl -sL -o /dev/null -w "%{http_code} $h\n" "$h/<path>"
done
curl -sL "https://<custom-domain>/<path>" -o /tmp/live.html
# assert on BODY MARKERS, not status alone: title, canonical, JSON-LD count, one unique body phrase
grep -o '<title>[^<]*</title>' /tmp/live.html
grep -o '<link rel="canonical"[^>]*>' /tmp/live.html
grep -c '"@type": "BlogPosting"' /tmp/live.html
# and every discovery surface, with a cache-buster
curl -sL "https://<custom-domain>/sitemap.xml?cb=$(date +%s)" | grep -c "<path>"
curl -sL "https://<custom-domain>/<index-page>?cb=$(date +%s)" | grep -c "<path>"
curl -sL "https://<custom-domain>/llms.txt?cb=$(date +%s)" | grep -c "<path>"
```

A 200 with the wrong title is not a pass; a green deploy job is not proof of live
content.

Strongest cheap check — the live bytes must equal the file you meant to ship:

```bash
diff <(curl -s "https://<custom-domain>/<path>") /tmp/staged/site/<path> && echo "live == intended"
```

Run it for the pages you changed AND for one page you did not intend to touch — a stale-base
regression shows up on the untouched pages first (Rule 8).
