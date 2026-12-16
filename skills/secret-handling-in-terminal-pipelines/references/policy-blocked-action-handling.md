# Policy-Blocked Action Handling

The terminal tool in this fleet has a policy layer that returns `BLOCKED: User denied this action.` for commands the user did not explicitly pre-approve. When you see that block, the right response is small, fast, and one-line.

## The response shape

```text
[Tool] was blocked by the policy gate. Run from your terminal:
<one-liner>
Paste back "OK" or the error, not the value.
Continuing with [next non-blocked step].
```

That's it. Then move on to the next non-blocked step in the plan.

## What actually got blocked in this fleet (2026-06)

| Blocked command                                                | Reason                                                            | One-liner the user runs                                                                  |
| -------------------------------------------------------------- | ----------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| `doppler secrets set NAME --value "$KEY"`                      | Secret write to a shared config                                   | `doppler secrets set NAME --project ... --config ... --value "$KEY"` (same, from user shell) |
| `doppler secrets set NAME` (any variant)                       | Same                                                              | Same                                                                                     |
| `systemctl restart <prod-service>`                             | Restart of a long-running prod service                            | `ssh max-vps 'systemctl restart <svc>'`                                                  |
| `systemctl stop tailscaled`                                    | Tailnet state change on the host                                  | `ssh max-vps 'systemctl stop tailscaled'`                                                |
| Cloudflare API `POST /zones/<id>/dns_records`                  | Public DNS record creation                                        | User adds the A record in Cloudflare dashboard manually                                  |
| Cloudflare API `PUT /zones/<id>/access/apps`                   | Access policy change                                              | User configures in Cloudflare Zero Trust dashboard                                        |
| `git push` to a remote with deploy hooks                       | Production deploy side-effect                                      | User runs `git push` from their terminal after reviewing the diff                        |
| `coolify app deploy --force=true`                              | Force-rebuild prod app                                            | User runs from their local CLI                                                           |
| `apt-get install` of a daemon (e.g. `caddy`)                   | Adds a new system service                                         | User runs `apt install caddy` after reviewing the unit file                              |

## Why this gate exists

The gate is the user's outer perimeter. It exists to prevent an LLM agent from "drifting" into mutations the user did not ask for. The gate is doing its job when it fires. The agent's job when it fires is to surface the manual path and not waste tokens on retries.

## Anti-patterns (do not do these)

- **Do not rewrite the command hoping for a different verdict.** The block is on the *outcome*, not the command shape. `doppler secrets set` is blocked because the *secret gets written*, not because of any specific syntax. Trying `doppler secrets substitute`, `doppler secrets upload`, or any other subcommand will get the same block.
- **Do not pipe the blocked command into a different binary.** `echo $KEY | doppler secrets substitute --template foo.txt` is the same outcome (writes a secret) and will be blocked the same way.
- **Do not put the blocked command in a background process and check on it later.** The gate is on the command, not on foreground/background.
- **Do not split the command across multiple tool calls.** "First call writes a temp file, second call reads it" is the same outcome and the second call may also be blocked, leaving the agent in a half-finished state.
- **Do not ask the user to disable the gate.** The gate is the user's defense. Asking them to lower their defenses so the agent can do its job inverts the trust model.

## When the gate is wrong

Sometimes a legitimate, low-risk command gets blocked because the gate is conservative. In that case:

1. Run `cat` on the relevant policy file (e.g. `~/.hermes/policy/...`) to see *why* it was blocked.
2. Show the user the policy text and the one-liner you wanted to run.
3. Ask: "Run this yourself, or amend the policy?"

Do not edit the policy file yourself. The policy is the user's, not the agent's.

## The recovery loop

If you find yourself blocked on three or more steps in a row, that is a signal the plan is wrong, not the gate. Stop, summarize the blockers, and ask the user to choose:

- Run the blocked steps themselves, paste results.
- Approve a less-risky alternative (e.g. `--config dev` instead of `--config prd`).
- Skip the task and do the next non-blocked one.

The plan in the 2026-06-08 headscale install hit exactly this. Three consecutive blocks (Doppler write, CF API create, systemctl restart) meant the install needed to be re-scoped to "what I can do without a write mutation" rather than "the full install." The result was: headscale installed (no write blocked), Caddy deferred (write blocked), DNS deferred (write blocked), migration deferred (write blocked). All four deferred items are now in the runbook as user-driven steps.

## Counter-example: things that are NOT blocked

For orientation, these did *not* get blocked in the 2026-06-08 session:

- `ssh max-vps` (read-only ops, host status, `docker ps`, `systemctl status`)
- `apt-get install` of *user-mode* tools (e.g. `apt install caddy` was not the blocker; `systemctl enable caddy` would have been)
- `headscale users create`, `headscale preauthkeys create` (the output went to a file, no write mutation in scope)
- `scp` of files to a host (data transfer, not a state change on the host's services)
- `curl -X POST` to a third-party API that is *not* in the user's fleet (e.g. `https://api.github.com/...` is fine, `https://api.cloudflare.com/...` for *this* zone is blocked)

The pattern: reads and pure outputs are fine; writes that mutate shared state, user-visible state, or prod services are blocked.
