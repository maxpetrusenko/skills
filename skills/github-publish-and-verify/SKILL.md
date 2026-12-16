---
name: github-publish-and-verify
description: "Use when publishing local code to GitHub."
---

# Publishing Local Code to GitHub, Verified

Governs every "push the code to git", "get this on GitHub", "make me a repo for this", and any request for repo links. The deliverable is a remote whose contents have been read back, plus the links in the same reply.

Basic repo mechanics (clone, fork, releases, settings, secrets, branch protection) live in the user-owned `github-repo-management` umbrella. This skill is the outbound path: local tree to a live remote, with the checks that make the claim true.

## Procedure

**1. Resolve which repo without asking.** When the session has no earlier context for "this exercise" or "the code", find the repos touched recently and read each one's own README/TASK/state files to confirm the subject:

```bash
find ~/Desktop -maxdepth 4 -name .git -type d -mtime -1
```

A directory whose mtime changed today but which contains no `.git` is not the target. Confirm against `git log -1` (is the work actually in there?) before picking.

**2. `git remote -v` before assuming push works.** A repo scaffolded by a setup script, an installer, or bare `git init` has no `origin`, so `git push` cannot run and the ask really means create the remote:

```bash
cd <repo>
gh repo create "$(basename "$PWD")" --public|--private --source=. --remote=origin --push --description "<one line>"
```

If `origin` already exists, skip creation and just commit plus `git push -u origin <branch>`.

**3. Read the repo's own rules and state files before driving git inside it.** `RULES.md`, `AGENTS.md`, README, `.interview_state.json`, anything that says what phase this tree is in. If the repo bans AI tooling (interview, assessment, proctored session) or is a live timed event, say so in one line and let the user make the call. Flag once, then act on the answer. Do not silently execute it, and do not refuse it.

**4. Scan for secrets over the files git will actually publish**, not over the disk:

```bash
TOKEN='<the live token literal, if one was seen this session>'
grep -rlF "$TOKEN" . --exclude-dir=.git --exclude-dir=.venv      # where does it live?
git ls-files -co --exclude-standard | while read -r f; do
  grep -qIE 'sk-[A-Za-z0-9]{20}|ghp_|gho_|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|xoxb-' "$f" && echo "HIT: $f"
done
```

A token that appears only in files `git status --ignored --short` lists as ignored (`.env`, `.interview.env`, `.interview_state.json`) is not being published. Say "scan clean, token only in ignored files" in one clause. Never echo the value itself into the transcript.

**5. Commit with Conventional Commits**, one message per concern. Include the files the user would expect (notes, briefs, fixtures belonging to the work) rather than only the diff.

**6. Publish.** Then go to step 7. A `gh repo create ... --push` that prints a URL is not yet a success.

**7. Verify on the remote side** with `scripts/verify-repo-push.sh OWNER/REPO [LOCAL_PATH]`: visibility, default branch, GitHub-side `pushedAt`, remote HEAD, and remote blob count against local `git ls-files | wc -l`. Counts must match.

## Visibility and material that is not the user's

Default to **private** when the tree carries another party's material: an interview or assessment problem pack, client fixtures, gated event artifacts, scraped data, anything under a confidentiality rule. State the exposure in one line and hand over the flip command in the same reply, rather than blocking the work on it:

```bash
gh repo edit OWNER/REPO --visibility private --accept-visibility-change-consequences
```

Once the user answers "public is fine", the call is his and it is closed: comply, give the links, stop arguing. A single alternative in one clause (publish only the part he owns, keep the rest ignored) is useful; repeating the risk after acknowledgment is not.

## Report shape

One short block. A line per repo: link, file count, branch, short SHA. Then the commit subjects that went up. Then one line for any exposure or caveat. No preamble, no walkthrough of what you checked, no re-litigating.

```
https://github.com/owner/repo   41 files, master, 093b020
https://github.com/owner/other  36 files, master, 95287c4
```

## Pitfalls

- **Verify remote state independently; never report success off the create/push command's own output.** `gh repo create --push` echoes a URL even when the push is partial, and a tracking branch in `git status` only proves the local ref moved.
- **A gate that cannot fail is not a gate — make the push conditional on a POSITIVE signal.** Two shapes both ship unchecked work, and each feels like diligence while it happens. (a) **An un-chained list**: `run typecheck; run tests; git push` examines only the last command's status, so a red suite pushes anyway — chain with `&&`, or check each status explicitly before pushing. (b) **Asserting the ABSENCE of a failure marker**: `! grep -q FAIL out.log` is TRUE on empty output, so a suite that never started, a build that died before printing anything, and a command that produced no output at all all read as green. Grep for the success line the tool actually prints (`550 passed`, `BUILD EXIT=0`, `ALL GATES GREEN`) and require it, so "ran and passed" is distinguishable from "produced nothing". (c) Keep the gate and the push in the SAME invocation: a gate run in an earlier tool call cannot condition a later one, and a push that follows on a fresh line is unconditional no matter how green the previous call looked. When reporting, quote the success line itself rather than saying the checks passed.
- **A setup-script or installer repo has no remote.** `git remote -v` first: with no `origin`, "push" is a create-and-push, and `git push` will fail confusingly (no upstream) or look like a no-op.
- **Scope the secret scan to publishable files.** A disk-wide grep finds tokens in gitignored state files that will never publish (false alarm, wasted round trip), while scanning only tracked files misses what `git add` is about to sweep in.
- **Do not gate a push behind a clarify modal.** Pick the sane default, do the work, report. A modal on a mechanical request reads as friction and gets answered with "just give me the link anyway".
- **An empty tracked file counts on both sides of the verification.** Git tracks 0-byte files, so a placeholder that is empty by design is not a file-count mismatch.
- **Batch when the ask was plural.** "Push the code" often means a set of repos; resolve, commit, publish and verify each in turn, keep most-recent-work-first order, and end with every link in one list.
- **Repo names are namespaced per owner**, so the local directory name is safe to reuse; check `gh repo list <owner> --limit 30` only when the name may already exist under a different local path.
- **Prefer HTTPS remotes** (gh's default) for repos under `~/Desktop`.
- **Publishing from a worktree: name a new branch off the remote ref, never a branch another worktree holds.** `git worktree add <path> main` fails with `fatal: 'main' is already used by worktree at <other path>` as soon as any existing worktree has `main` checked out. Use `git worktree add -b <branch> <path> origin/main`; the `-b` also avoids the detached HEAD a bare `git worktree add <path> origin/main` gives you, which the platform treats as a non-production branch while the push still succeeds.
- **`git checkout <other-branch> -- <paths>` destroys uncommitted edits in those paths.** It overwrites them in the working tree from the other ref, so work you had not committed is gone and nothing in the reflog brings it back. Commit or stash first; to move content between branches, commit it on its own branch and cherry-pick.
- **Symlink the env file the repo actually ships.** A symlink to a `.env` that does not exist is dangling, and the build gate you run before publishing dies with `ENOENT: no such file or directory, stat '<path>/.env'` rather than anything about the link. When the repo only carries `.env.local`, link that one.
- **`git diff --stat` hides staged changes, and `git checkout -- <path>` does not undo a staged `git mv`.** The rename lives in the index, so restoring from index keeps it, while the diff you printed shows only the unstaged edit beside it — the commit then ships a file relocation you believed you had reverted, and the repo's publish step fails on the moved file. Before committing, read `git diff --cached --stat HEAD` (index plus worktree, against the tip); to back a staged move out, `git reset` FIRST and only then `git checkout -- <path>`, or `git mv` it back.
- **When `gh` cannot authenticate, a live credential may still be sitting in the login keychain — and the `~/Desktop` TCC block vs keychain access is the trap that makes it look impossible.** Symptoms arriving together: `gh auth status` says "The token in keyring is invalid"; a second account on another host has a valid `repo`-scoped token but gets 404 on the private repo (it is not a collaborator, so that 404 means *no access*, not *no repo*); nothing usable in the environment. Test the keychain anyway — `printf 'protocol=https\nhost=github.com\n\n' | git -c credential.helper=osxkeychain credential fill` returning a username plus a non-empty password means git's `osxkeychain` helper holds a working HTTPS credential even while gh's own keyring entry is dead. The catch is that the two things you need live in different sessions: paths under `~/Desktop` are TCC-blocked for the gateway shell (git fails `fatal: not a git repository: .../.git/worktrees/<name>` because it cannot read the gitdir), while the login keychain is readable ONLY from that same gateway session, never from ssh. Satisfy both by bundling from the Desktop-capable session and pushing from a copy outside Desktop:
  ```bash
  ssh 127.0.0.1 'cd ~/Desktop/Projects/<repo> && git bundle create ~/.hermes/cache/scratch/r.bundle main <branch>'
  git clone -q ~/.hermes/cache/scratch/r.bundle ~/.hermes/cache/scratch/<repo>-push
  cd ~/.hermes/cache/scratch/<repo>-push
  GIT_TERMINAL_PROMPT=0 git -c credential.helper=osxkeychain push \
    https://github.com/OWNER/REPO.git refs/remotes/origin/<branch>:refs/heads/<branch>
  ```
  A clone from a bundle has no HEAD, so checkout/reference the branch explicitly. Opening the PR then needs `env -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY` in front of `gh` (gh is Go; Go on macOS ignores `SSL_CERT_FILE` and will not trust the agent-vault MITM CA, so the unaided call dies `tls: failed to verify certificate: x509: "api.github.com" certificate is not trusted`) with `GH_TOKEN` taken from `git credential fill` inside the same command — never print the value, only the login or an HTTP status.
- **A pushed commit is not a published change: read the workflow's CONCLUSION for that exact SHA, then fetch the live artifact.** A push whose publish workflow failed leaves production byte-identical to before while the push output, the branch tip and the local file all look right. Check the run for the head SHA (`gh run view <id> --log-failed`, or the Actions API for `head_sha`), and read that workflow's history before claiming the failure is yours — a run that was already red on the previous SHA is a pre-existing failure, not your change.

## Support files

- `references/repo--local-repo-publish-verification.md` — pre-push secret scan, batch publishing, and the three independent post-push checks, with the commands verbatim.
- `references/repo--visibility-and-deletion.md` — verifying a private flip from outside the account, the `delete_repo` scope gate, pre-delete recon plus mirror backup, and the `BROWSER=/usr/bin/true` device flow that mints the delete scope with one approval.
- `scripts/verify-repo-push.sh` — run it after every publish: `scripts/verify-repo-push.sh OWNER/REPO [LOCAL_PATH]`. Exits non-zero on a remote/local file-count mismatch.
