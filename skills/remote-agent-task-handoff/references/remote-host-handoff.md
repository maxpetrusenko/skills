# Hand-off recipe: card creation, dispatch, pickup proof

Commands that worked for handing a card to a Hermes worker on another host (a Mac mini, a build host,
a VPS) from a control-plane session. Substitute the ssh alias and profile names after live discovery —
neither is stable across hosts.

## 0. Discovery on BOTH hosts, before authoring

```bash
# control plane
hermes profile list && hermes kanban boards list && hermes kanban list
ps aux | grep -iE 'kanban|dispatch' | grep -v grep          # is anything dispatching?

# target host, login shell so PATH is right
ssh mini 'export PATH="$HOME/.local/bin:$PATH"; hermes profile list; hermes kanban boards list; hermes kanban assignees'
ls ~/Desktop/Projects            # which repos exist here at all
```

Three answers you need before writing anything: which PROFILES exist on the target host, which BOARD
the work belongs on, and whether anything will DISPATCH it.

## 1. Which host owns the card

Signals the card belongs on the remote host:

- the repos exist only there — the control plane may have no checkout at all;
- the credentials or permissions the work needs are host-local by policy;
- the target host carries the toolchain, build cache, canonical copy or gbrain engine the deliverable
  touches.

Creating the card on the local board and describing the remote work in prose is the failure mode: no
worker is spawned and the user believes something is queued.

## 2. Card creation that survives a re-run

Build the body in a local file, ship it with the card, and run a small script you `scp` over — bodies
are long and full of backticks, and heredocs over ssh mangle them.

```bash
ssh mini 'export PATH="$HOME/.local/bin:$PATH"; \
  hermes kanban create "<class-level title>" \
    --assignee <existing-profile> \
    --created-by <control-plane-name> \
    --priority 10 \
    --idempotency-key <stable-key-for-this-handoff> \
    --body "$(cat /abs/path/on/target/card-body.md)" \
    --json'
```

- `--idempotency-key`: re-issuing the same handoff returns the existing card id instead of creating a
  second card. Use a stable slug, never a date.
- `--json`: parse `task_id` out of it. That id is what `--parent`, `attach`, `show` and `runs` need.
- There is no `--body-file` flag.
- `--workspace` defaults to `scratch`, which is deleted when the task completes. Name real deliverable
  paths in the body, or pass `--workspace dir:<abs path>`.

Then link the dependent card in its OWN creation call, with the parent id you just captured:

```bash
hermes kanban create "<fix what the check found>" --assignee <same-profile> \
  --parent <wiring-card-id> --idempotency-key <key> --body "$(cat card-fix.md)"
```

A child created with an unfinished parent starts `todo` and promotes itself when the parent is done.

## 3. Attach instead of sharing a filesystem

The worker cannot read the control plane's disk. `scp` the reference doc to the target host first, then:

```bash
hermes kanban attach <task_id> /abs/path/on/target/host.md --author <control-plane-name>
```

Put a copy of any reference material in a stable home-directory path on the target host too, and name
that path in the card — an attachment is easy to overlook, a path in the body is not.

## 4. Make dispatch actually happen

```bash
ssh mini 'python3 -c "import yaml,os;print(yaml.safe_load(open(os.path.expanduser(\"~/.hermes/config.yaml\"))).get(\"kanban\"))"'
```

- `dispatch_in_gateway: true` → the gateway claims cards every `dispatch_interval_seconds`. Leave it
  alone.
- `dispatch_in_gateway: false` → nothing claims the card. Start the standalone daemon (it refuses
  without `--force` while a gateway process is up, and prints that hint):

```bash
nohup hermes kanban daemon --interval 60 --force --pidfile "$HOME/.hermes/kanban-daemon.pid" \
  > "$HOME/.hermes/logs/kanban-daemon.log" 2>&1 &
```

Guard it: if the pidfile exists and `kill -0 $(cat pidfile)` succeeds, it is already running — do not
start a second one. Confirm the PID maps to the daemon before trusting it:

```bash
ps -o pid,etime,command -p "$(cat "$HOME/.hermes/kanban-daemon.pid")"
```

Then say plainly that this process dies with the next reboot.

## 5. Prove the pickup

```bash
hermes kanban list                 # status must move past `ready`
hermes kanban show <task_id>       # events: created -> attached -> claimed -> spawned -> heartbeat
hermes kanban runs <task_id>       # run state, elapsed, profile
```

Success looks like: `[run 1] claimed {lock: <host>:<daemon pid>, expires: ...}` then
`[run 1] spawned {pid: ...}` then `[run 1] heartbeat` lines a minute apart, and the child card still
`todo`. Allow a full dispatch interval plus spawn time before checking; a first check inside the
interval shows `ready` and proves nothing either way.

## 6. Comment the traps immediately

```bash
hermes kanban comment <task_id> --author <control-plane-name> "..."
```

Carry: absolute host-local paths for every repo/tool/reference dir the card names; which skills and
brain pages to read FIRST; which supplied reference material is out of scope; environment traps (a
PATH entry a wrapper needs, broker or credential gating, hash-matching on approvals, which workspace
survives completion); and the evidence contract — inventory before edits, counts that carry the tool
version and commit SHA, and the instruction to report a contradictory measurement rather than
silently override it.

Every fact left out of this comment is a fact the worker discovers by failing at it, or assumes.
