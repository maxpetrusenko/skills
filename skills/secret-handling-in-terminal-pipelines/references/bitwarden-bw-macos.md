# Bitwarden + `bw` on macOS — the manager-broker path

Concrete shape for "fetch a value from Bitwarden without it ever landing in chat." Verified on the [REDACTED] fleet (Bitwarden desktop app at `/Applications/Bitwarden.app`, `bw` CLI 2026.4.2 from Homebrew, `agent-broker` + `agent-secret` wrappers at `/Users/maxpetrusenko/Desktop/Projects/manager/scripts/`).

## TL;DR

```sh
# 1. Open the broker request
manager/scripts/agent-broker request \
  --action secret_access --risk high \
  --scope bitwarden:<item-name-or-id> \
  --command "bw get password <id>"

# 2. Wait for / trigger approval (see channels below)

# 3. Run the actual vault call through the wrapper, piped into the consumer
manager/scripts/agent-secret --request-id <id> -- bw get password <id> \
  | <consumer-command-that-needs-the-value>
```

The LLM never sees the plaintext. The wrapper inherits the broker's audit trail and the approval gate.

## The two installed pieces

| Piece | Where | What it does |
| --- | --- | --- |
| Bitwarden desktop | `/Applications/Bitwarden.app` | Touch ID / master-password unlock; holds the session locally |
| `bw` CLI | `/opt/homebrew/bin/bw` | Vault operations; needs a valid `BW_SESSION` env var |
| `agent-broker` | `manager/scripts/agent-broker` | Policy gate: every privileged surface (secrets, SSH, deploys, posts) is broker-mediated |
| `agent-secret` | `manager/scripts/agent-secret` | Thin wrapper that requires `--request-id` and `exec`s `agent-broker exec` |

A raw `bw get` or `bw list items` from chat is the same shape as `doppler secrets download` or `gh auth status --show-token` — the value lands in the LLM's context window. The wrapper exists for the same reason `doppler run` and the `secret-safe` script do.

## The three approval channels

1. **Telegram / Matrix callback** — the broker ships the request to the user's home channel; one tap approves.
   ```sh
   manager/scripts/agent-approval-send --request-id <id> --channel telegram
   manager/scripts/agent-approval-send --request-id <id> --channel matrix
   ```
2. **Human-approval env var** — for already-trusted local work where the user is at the keyboard:
   ```sh
   AGENT_BROKER_HUMAN_APPROVAL=1 manager/scripts/agent-secret --request-id <id> -- bw get password <id>
   ```
3. **Crypto-signed via SSH key** — strongest; survives unattended runs:
   ```sh
   manager/scripts/agent-approval-crypto sign --request-id <id> --key <ssh-key>
   manager/scripts/agent-broker approve --request-id <id> \
     --signature state/agent-control/requests/<id>.sig \
     --allowed-signers state/agent-control/allowed_signers \
     --identity max
   ```

## The `BW_SESSION` problem

`bw login --check` will report "You are logged in!" even when no session is in scope. The natural next move — pull the session from the macOS keychain — is wrong:

```sh
$ security find-generic-password -s "Bitwarden Safe Storage" -w
# → 24 chars of hex
$ export BW_SESSION=$(security find-generic-password -s "Bitwarden Safe Storage" -w)
$ bw unlock --check
Vault is locked.
```

That 24-char blob is the desktop app's local-storage encryption key, not a `BW_SESSION` token. `bw` will reject it. Don't waste a turn on it. Two correct paths:

- **Use the broker** (above) — the wrapper handles unlock and the session lifetime is the lifetime of the broker-approved call.
- **Have the user run `bw unlock` in their own terminal** and paste the `export BW_SESSION=...` line as a one-shot. The session var is short-lived and scoped to that turn.

## Common consumer shapes

The `bw get` call returns the value on stdout, which the wrapper hands to the consumer via the pipe. Pick the consumer that matches the goal.

### Pipe into `doppler secrets set`

```sh
manager/scripts/agent-secret --request-id <id> -- bw get password <item-id> \
  | xargs -I{} doppler secrets set COOLIFY_TOKEN \
      --project api_keys --config prd --plain {}
# Or, more cleanly, the stdin form:
manager/scripts/agent-secret --request-id <id> -- bash -c '
  bw get password <item-id> \
    | doppler secrets set COOLIFY_TOKEN \
        --project api_keys --config prd --value /dev/stdin
'
```

### Pipe into a `curl` form-post

```sh
manager/scripts/agent-secret --request-id <id> -- bash -c '
  bw get password <item-id> \
    | xargs -I{} curl -fsS -u "user:{}" https://api.example.com/login
'
```

### Pipe into `ssh-add`

```sh
manager/scripts/agent-secret --request-id <id> -- bash -c '
  bw get password <item-id> \
    | ssh-add /dev/stdin
'
```

### Hand to the user (TOTP, 2FA backup, one-time link)

The user needs the value to paste into a browser or phone. The agent should still not see it. Use a `mktemp` scratch path and report a TTL:

```sh
tmp=$(mktemp -d)
trap "rm -rf $tmp" EXIT
manager/scripts/agent-secret --request-id <id> -- bash -c "
  bw get totp <item-id> > $tmp/code.txt
"
echo "TOTP code written to $tmp/code.txt (auto-deletes on session exit)"
```

The user `cat`s it, copies, and the trap wipes the file when the session ends.

## Listing and searching

`bw list items` returns every item's metadata (name, id, type, folder, favorite, organization). It is not a secret, but it is still a leak surface — it reveals the user's vault structure, which services they use, and any item names that include project codenames. Scope it.

```sh
# Scoped search (preferred)
manager/scripts/agent-secret --request-id <id> -- bw list items --search "github"

# Or query a specific field
manager/scripts/agent-secret --request-id <id> -- bw get username <item-id>
manager/scripts/agent-secret --request-id <id> -- bw get notes <item-id>
manager/scripts/agent-secret --request-id <id> -- bw get attachment --itemid <item-id> --filename foo.png
```

If the user wants a list of every item, do not run an unscoped `bw list items` from chat. Have them run it in their own terminal and paste the relevant lines back.

## Pitfalls seen in the wild

- **Refusing the user's password paste outright.** "I won't take a password in chat" is the correct *first* response, but it must be followed by the vault path. Stopping at refusal leaves the user with no working flow. (Captured 2026-06-16 when a test entry "pw 123" was the user's check on whether the agent would actually use the installed vault.)
- **`bw list items --search` from chat.** Returns metadata into the tool result. Use the broker wrapper.
- **Trying to bootstrap a session from `Bitwarden Safe Storage` keychain entry.** That is encryption material, not a session. Wastes a turn.
- **Piping `bw get` into `xargs` without `--no-run-if-empty` and the value is empty.** The consumer runs with no argument. Add a guard.
- **Using `bw get password` for a value the model does not strictly need.** If the value is consumed by a child command, use the `| <consumer>` shape and never let it surface. If the user needs the value themselves, use the `mktemp` scratch path and the trap.
- **Re-running the broker request with rewording when it gets denied.** The block is on the outcome, not the shape. Surface the manual one-liner, do not retry.
- **Leaving a `bw unlock` session in the env for the next session.** `unset BW_SESSION` at the end of the turn, or let the wrapper's lifetime cover it.

## Quick decision tree

```
User pastes/types a string that looks like a password
  │
  ├─ Is it a vault entry name and they want the value fetched? → broker path
  ├─ Is it a test/check ("pw 123")? → run the broker path on the test entry
  │     and report "fetched from vault, used, not stored"
  └─ Is it a real password they actually need to type into a form? → tell them
      to type it directly into the form, do not put it in chat. If the value
      came from Bitwarden, fetch it through the broker and pipe it into the
      consumer (e.g. a browser-automation tool's secret-injection API), never
      into the chat.
```

## Related skills and references

- `agent-access-privacy-review` — the policy layer above this. Read first when adding a new secret-using automation.
- `references/policy-blocked-action-handling.md` — what to do when the broker says no.
- `references/headscale-tailnet-vps-install.md` — worked example of the generate-to-file + scp + doppler pipe pattern.
