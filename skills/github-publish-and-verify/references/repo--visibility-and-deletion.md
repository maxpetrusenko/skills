# Private versus deleted, and the delete_repo scope gate

The visibility flip itself lives in SKILL.md (`gh repo edit OWNER/REPO --visibility private
--accept-visibility-change-consequences`). This file covers what comes after that: verification, the request to
delete, and the scope you need to do it.

## Verify the flip from outside the account

```bash
gh api repos/OWNER/REPO --jq '"\(.full_name) visibility=\(.visibility) private=\(.private) pages=\(.has_pages)"'
curl -s -o /dev/null -w '%{http_code}\n' https://api.github.com/repos/OWNER/REPO   # expect 404
```

The anonymous 404 is the check that matters. `.private: true` alone says what GitHub intends, not what an
unauthenticated reader gets. Read `has_pages` before flipping: a repo with Pages enabled changes or loses its site,
and an owner Pages root repo cannot be private at all.

## Deletion needs a scope the normal token does not have

- Visibility change needs `repo`. Deletion needs `delete_repo`.
- `gh auth status` prints `Token scopes`; or
  `curl -sI -H "Authorization: token $TOK" https://api.github.com/user | grep -i x-oauth-scopes`.
- A PAT with a wide admin set (`admin:org`, `delete:packages`, `workflow`) can still lack `delete_repo`.
  `delete:packages` is not `delete_repo`.
- `403 Must have admin rights to Repository` on a DELETE means scope, not ownership. Do not read the 404 from a
  probe against a nonexistent repo name as evidence that delete scope works.

## Before any delete

Confirm nothing lives only on GitHub, then make a recoverable copy.

```bash
gh api repos/OWNER/REPO --jq '"forks=\(.forks_count) stars=\(.stargazers_count) issues=\(.open_issues_count) archived=\(.archived)"'
find ~/Desktop ~/Documents -maxdepth 4 -type d -name '*REPO*'
git clone --mirror https://github.com/OWNER/REPO.git REPO.git
git -C REPO.git rev-list --all --count && git -C REPO.git fsck --no-progress
tar czf REPO.git.$(date +%F).tar.gz REPO.git && shasum -a 256 REPO.git.$(date +%F).tar.gz
```

A mirror keeps every ref, so the archive restores into a fresh remote. Keep it outside the repo tree and report its
path.

## Minting the scope with one user approval

`gh auth refresh` opens a browser by default, which is off-limits on Max's main Mac without explicit OK. Point
BROWSER somewhere harmless and the device flow still works, because nothing about it needs gh to open anything.

```bash
# background pty process
BROWSER=/usr/bin/true gh auth refresh -h github.com -s delete_repo
```

1. Poll the process output for the one-time code it prints.
2. Send a newline to the pty so gh stops waiting at the prompt and starts polling the device endpoint.
3. Give the user only the code plus `https://github.com/login/device`, and say the process is waiting.
4. On exit, confirm the added scope in `gh auth status`, then run the operation.

Warn before starting: `gh auth refresh` mints a new token, so any other tool holding the old `gho_` token stops
working and needs re-auth. If the user changes their mind, kill the process instead of approving; no token is issued
and nothing needs undoing.

## Order of operations

Back up, flip to private, then ask again about deleting. Private is reversible in one command, so when the request
is ambiguous between private and deleted, do private and hand over the exact remaining delete command. Never delete
as a step toward an outcome the user has not stated, and never delete a repo you have not mirrored.
