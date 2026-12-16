---
name: github-repo-audit-and-retirement
description: "Use when auditing repos or retiring one (private/delete)."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [github, repositories, visibility, deletion, scopes, audit]
    related_skills: [github-operations, github-repo-management, github-auth]
---

# GitHub repo audit and retirement

Class of work: working out which repositories exist and how they differ, then changing a
repo's public exposure — making it private, or deleting it. The retirement half is
irreversible, so the order of operations is the deliverable.

## Always-on rules

1. **Verify the user's premise against the live API before answering.** A pasted repo list is
   routinely stale, truncated, or attached to the wrong repo; answering it as given produces a
   confidently wrong comparison. Correct the premise in one line, then answer the actual question.
2. **Recon before mutating.** Forks, tags, releases, stars, open issues, GitHub Pages, and whether
   ANY local clone exists. A repo with no local clone exists only on GitHub.
3. **Back up before destroying, never after.** `git clone --mirror` plus a sha256'd tarball, made
   and verified while the repo still exists. Quote the commit count, ref count and sha256 back to
   the user — those numbers are the recovery proof, and they are owed even if the destructive step
   later stalls on authorization.
4. **Verify the effect from GitHub, not from the command.** A success exit code is not proof: read
   the visibility field AND fetch the repo anonymously (`curl -o /dev/null -w '%{http_code}'`,
   404 = hidden), or confirm the repo is gone from `gh repo list`.
5. **Never work around a missing scope with a different token hunt.** Probe what the token can do,
   then either escalate the scope with the user's one approval or hand the action to the user.
   Never type credentials or verification codes, and never open a browser window on the user's
   desktop to complete authorization.
6. **When a destructive step needs the user, do everything that does NOT need them first**, then
   present exactly one blocking ask with the concrete code/URL and what it enables. No status narration.

## 1. Enumerate and reconcile

```bash
gh repo list $GH_USER --limit 100 --json name,description,visibility,updatedAt,primaryLanguage \
  --jq '.[] | "\(.name) | \(.visibility) | \(.updatedAt) | \(.description)"'
```

## 2. Diff a set of repos

Path listing needs no clone; shallow-clone only when file contents matter.

```bash
for r in repo-a repo-b; do
  gh api repos/$GH_USER/$r/git/trees/HEAD?recursive=1 --jq '.tree[]|select(.type=="blob")|.path' > /tmp/$r.paths
done
comm -3 <(sort /tmp/repo-a.paths) <(sort /tmp/repo-b.paths)
```

Report as: shared-path count, the two difference lists, then what each difference MEANS
(proctoring/CI/container artifacts vs bench-only fixtures, holdouts, answer keys). When two repos
are near-duplicates, say which one is the superset instead of presenting them as unrelated; when one
is unrelated, say that plainly. A tree listing alone does not prove a repo is unrelated — read its
description/README and grep for the shared project name before calling two repos the same exercise.

## 3. Public -> private

```bash
gh api repos/$OWNER/$REPO --jq '"visibility=\(.visibility) pages=\(.has_pages) forks=\(.forks_count)"'
gh repo edit $OWNER/$REPO --visibility private --accept-visibility-change-consequences
gh api repos/$OWNER/$REPO --jq '.visibility'
curl -s -o /dev/null -w '%{http_code}\n' https://api.github.com/repos/$OWNER/$REPO   # 404 = hidden
```

- `--accept-visibility-change-consequences` is mandatory or the edit is refused.
- Check `has_pages` first: Pages stops serving once the repo is private, so name what else depended
  on the public URL (a site, a badge, a shared link).
- Existing forks stay public after the parent goes private — name them if any exist.
- Flag the content consequence, not just the setting: if the repo published a holdout, an answer key,
  or a live token, say which paths burned what so the user can judge the exposure.

## 4. Deletion

```bash
ARCH=~/Desktop/Projects/_archives/github-repo-archive; mkdir -p "$ARCH"; cd "$ARCH"
git clone -q --mirror https://github.com/$OWNER/$REPO.git "$REPO.git"
git -C "$REPO.git" rev-list --all --count ; git -C "$REPO.git" for-each-ref | wc -l ; git -C "$REPO.git" fsck --no-progress
tar czf "$REPO.git.$(date +%F).tar.gz" "$REPO.git" ; shasum -a 256 "$REPO.git.$(date +%F).tar.gz"
gh repo delete $OWNER/$REPO --yes          # needs delete_repo — see references/gh-scope-escalation.md
```

Verify gone: anonymous fetch 404, absent from `gh repo list --limit 100`. Report the archive path,
commit/ref counts, sha256, and that the tree is recoverable (recipe in section 5).

## 5. Restore from the archive

The backup made in step 4 is a full recovery point, and it is the answer when the user asks where a
retired repo's work went, or wants the tree back for a live task.

```bash
ARCH=~/Desktop/Projects/_archives/github-repo-archive; rm -rf /tmp/restore; mkdir -p /tmp/restore
tar xzf "$ARCH/$REPO.git.<date>.tar.gz" -C /tmp
BR=$(git -C "/tmp/$REPO.git" symbolic-ref --short HEAD)   # the mirror's own branch
git clone -q "/tmp/$REPO.git" "/tmp/restore/$REPO"
git -C "/tmp/restore/$REPO" checkout -q "$BR"
cp -R "/tmp/restore/$REPO" <original-path>               # only when the old working clone is gone
```

- A bare mirror has no working tree: `HEAD` names the branch and a fresh clone of it checks that
  branch out — read `symbolic-ref --short HEAD` instead of assuming `main`, or the checkout fails and
  you hand over an empty directory.
- Verify the restored tree with something real before reporting it (`python3 -m py_compile`, the repo's
  own test command, a directory listing), state the absolute path, and quote the mirror's commit count
  from the backup.
- **Restoring is not re-publishing.** Bring the working tree back locally; recreating the GitHub remote
  is a separate, explicit decision, and a retired repo often has no local clone left precisely because
  the user wanted it out of the way.

## Reporting shape (this user)

Plain text for the CLI, no markdown furniture. Lead with what is already DONE and verified, then the
one thing still blocking, then what remains after it. Absolute paths for artifacts, exact commands for
anything he may prefer to run himself. Offer the web-UI route
(Settings -> Danger Zone -> Delete this repository, confirm by typing the name) as the cheap
alternative when the API path costs him a token re-auth.

## Support files

- `references/gh-scope-escalation.md` — token scope facts (`delete_repo` is its own scope), the
  no-browser device-code escalation with `BROWSER=/usr/bin/true`, and the probes that prove nothing.
