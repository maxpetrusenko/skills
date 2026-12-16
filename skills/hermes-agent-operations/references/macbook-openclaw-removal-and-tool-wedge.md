# MacBook OpenClaw Removal + Tool Wedge Note

Session: 2026-05-01

## Trigger

Max asked whether the MacBook Pro was sleeping, to remove OpenClaw from the MacBook Pro, and clarified the host split: orchestration starts on the MacBook Pro, but most execution should run on Mac mini unless he says to run on his machine.

## Verified facts from the session

- Local host was `macbook-pro`, user `maxpetrusenko`, MacBook Pro `Mac14,9`.
- `pmset` showed the machine awake on AC power, battery 100%.
- Sleep was blocked by `caffeinate` on behalf of `~/.local/bin/fleet-backup.sh`.
- Hermes gateway was running.
- OpenClaw runtime was absent on the MacBook Pro:
  - no `openclaw` command
  - no `~/.openclaw`
  - no `~/.local/bin/openclaw`
  - no `~/.openclaw/bin/openclaw`
  - no matching OpenClaw LaunchAgent/daemon found in the initial sweep

## Operational lesson

For remove/uninstall requests, do not assume there is something to remove. Inspect runtime/service/install surfaces first, then either unload/move only those surfaces or report that the host is already clean.

Do not delete repositories, docs, images, adapters, tests, or knowledge-base pages that merely mention OpenClaw.

## Tool pitfall observed

After one terminal call with a `printf '--- ...'` format, the local terminal/file executor began failing with:

```text
FileNotFoundError: [Errno 2] No such file or directory: '%s'
```

A delegated fresh tool context hit the same executor failure. If this recurs, avoid repeatedly retrying identical terminal calls. Use a different execution surface if available, report the tool-layer failure clearly, and avoid claiming further verification beyond already captured outputs.
