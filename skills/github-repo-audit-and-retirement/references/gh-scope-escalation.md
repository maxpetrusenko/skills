# gh token scopes and escalating a scope without a browser

## What deletes and what does not

- `delete_repo` is its own OAuth scope. `repo`, `workflow`, `gist`, `read:org`, the admin scopes, and
  `delete:packages` do NOT imply it.
- A classic PAT's scope list is exhaustive — read it literally. An OAuth-app (`gho_`, from `gh auth
  login`) token usually shows fewer scopes than expected.
- Signature of the gap: `HTTP 403: Must have admin rights to Repository` on a repo the user owns.
  That means the token lacks `delete_repo` (or lacks admin), not that ownership or the repo is broken.
- A second token in a secret manager (Doppler/Bitwarden/Keychain) may be even broader and STILL lack
  `delete_repo`. Probe before promising, and do not paste a token around hunting for a better one.

## Read a token's scopes without printing the token

```bash
curl -s -I -H "Authorization: token $TOKEN" https://api.github.com/user | grep -i x-oauth-scopes
# and confirm identity
curl -s -H "Authorization: token $TOKEN" https://api.github.com/user | python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('login'))"
```

Resolve the token from its secret manager into a shell variable for the call, keep it out of the
command text where possible, and never echo the value.

## Probes that prove nothing

- A `DELETE` against a repo name that does not exist returns 404 whatever the token can do — GitHub
  checks existence before permission. Probing a fake name to "test" scope is worthless.
- Conversely, an anonymous `curl` of a private repo returns 404 with no auth — that is the correct
  way to prove privacy, not a sign of anything wrong.
- `gh`'s own "private"/"public" label reflects the authenticated view; pair it with the anonymous fetch.

## Escalating the current gh token to a new scope (no browser launched)

`gh` names its own remedy when an operation 403s on a scope:

```bash
BROWSER=/usr/bin/true gh auth refresh -h github.com -s delete_repo     # pty=true, background=true
```

- `BROWSER=/usr/bin/true` stops gh from launching a browser window on the user's desktop. On the main
  Mac, opening windows unasked is a hard no.
- gh prints `First copy your one-time code: XXXX-XXXX` and then waits on `Press Enter to open ...`.
  Send that Enter from the PTY — it is what starts the device-code poll; with `BROWSER` set to `true`
  nothing launches.
- Then hand the user the code plus https://github.com/login/device and let them approve. The approval
  is theirs. Never type a password or a verification code, and never open a browser for it.
- Background the refresh with a completion notification so the poll outlives your turn.
- State up front that refresh mints a NEW OAuth token and the previous one stops working, so anything
  else holding that exact token must re-auth. When the operation is a one-off (delete a repo, enable a
  single setting), the web UI is often the cheaper trade — offer it and let the user choose.
