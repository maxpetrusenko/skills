# Cross-host session index

Answer "why can't my other machine see this thread" and "where is that session" across the
fleet without building a second database. The index is a generated projection over the native
stores; Hermes `state.db` / Kanban stays the truth for Hermes work.

## What to read per host

| Source | Path / command | Fields to keep |
|---|---|---|
| Hermes | `~/.hermes/state.db` `sessions` | `id`, `source`, `title`, `cwd`, `message_count`, `last_activity_at` |
| Claude Code | `~/.claude/projects/<slug>/<session-id>.jsonl` | session id, cwd, first user prompt, mtime |
| Codex | `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl` | `payload.id`/`session_id`, `payload.cwd` (line 1) |
| tmux | `tmux -F '#{session_name}\t#{session_created}\t#{session_attached}' ls` | name, created, attached |

Open the SQLite store read-only:

```python
con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)   # live WAL DB: never open rw
```

## One probe program, every host

Keep the probe as a single stdlib-only string (no yaml/requests) so it runs anywhere the host
owner's python3 exists, and run it identically local and remote:

```bash
python3 - <<'PY'            # local
...probe...
PY

# remote: resolve the interpreter ON the host, never hardcode a macOS path
ssh -o BatchMode=yes -o ConnectTimeout=8 <host> \
  'PY=$(command -v /usr/local/bin/python3 || command -v python3); exec "$PY" -' <<'PY'
...same probe...
PY
```

A hardcoded `/usr/local/bin/python3` is macOS-only: on a Linux VPS the same command exits 127 and
the host gets reported unreachable while it is perfectly healthy. Resolve it as above, and skip
hosts that have no ssh access at all (a phone, a pure client) rather than counting them as
failures — mark them client-only.

Per host: emit a JSON array of rows, never raise — wrap each source in its own try and put the
failure in the row set. Sweep hosts with a per-host timeout, and carry a
`{"host": ..., "ok": false, "error": ...}` entry for anything unreachable so the aggregate is
honest about coverage instead of silently short.

Prefix remote probes with the login PATH (`export PATH=/usr/local/bin:/opt/homebrew/bin:$HOME/.bun/bin:$PATH`,
inserted into the program) — a non-login ssh shell reports installed tools as missing.

## Liveness

- Ask the PROCESS TABLE as well as the stores. `ps -axo pid=,etime=,command=` filtered to the
  agent binaries answers "what is running right now", where the transcripts only answer "what was
  recently active". Exclude your own probe and `grep` from the match, emit these as a separate
  list with pid + elapsed time, and expect the classifier to be heuristic: a wrapper process whose
  command line merely contains the agent name will match. This is the only signal that catches an
  agent started OUTSIDE tmux.
- tmux is the authority for an interactive process. A tmux session means the same process is
  alive and attachable.
- Hermes: `ended_at IS NULL` is NOT liveness — a session that died without a clean close keeps
  a null end. Treat a live Hermes row as "recently active", not "running", and say which.
- Claude: a transcript with no matching `~/.claude/sessions/<pid>.json` and no socket means the
  process is gone (see `claude-code-session-forensics.md`).

## Attach vs resume

| State | Action | Why |
|---|---|---|
| live tmux session owns it | `tmux attach -t <name>` (same process, `ssh -t` when remote) | shares one writer |
| process gone, durable thread | `hermes -r <id>` / `claude --resume <id>` / `codex resume <id>` | native resume, keeps history |
| live non-tmux Claude/Codex | REFUSE and say why | a second writer corrupts one transcript |

No match for a name/query is a normal outcome: print what was searched and exit non-zero rather
than resuming an arbitrary session. Never "--resume anyway" on a guess.

## Serving the projection to a phone

Rendering the JSON to one static HTML file is the whole UI — no framework, no server logic, no
second dashboard. Serve it from the always-on host:

1. Point the generator at the index and have it write a single self-contained page (inline CSS +
   a few lines of JS for filter/search). Copy it to the always-on host as `~/<dir>/index.html`
   and keep sibling pages beside it (`/sessions.html`).
2. Serve with `python3 -m http.server <port> --bind <tailnet-ip>` from that directory. The default
   bind is `0.0.0.0` and serves the whole directory, so an unbound server started in `~/Desktop`
   exposes every file there to the LAN.
3. Verify both directions in a SEPARATE call: the tailnet IP returns 200 and the LAN IP is refused
   (`000`). A 200 on the LAN IP means the bind did not take.

## Privacy of the generated view

A rendered page carries session titles, ids and paths. Keep it out of git (gitignore the generated
file) and regenerate on demand — committing it publishes private thread names into history for no
benefit, and it churns on every sweep.

## Which host is LOCAL (the bug that silently corrupts every row)

Every tool in this pipeline must answer "am I running ON this host?", and getting it wrong is
invisible: it does not error, it attributes rows to the wrong machine.

Never answer it from a field a human maintains. `"local" in host["ssh_alias"]` decides a property
of the CATALOG, not of the machine executing the code. It only ever matches the one host someone
remembered to tag `local`, so the same script returns a different answer depending on which box you
run it from. On the control plane it probed the control plane's own filesystem, labelled every row
`workstation`, and then listed the real workstation sessions a SECOND time over ssh. The same
threads appearing twice under two host names reads like a duplicate-session bug; it is an identity
bug.

Detect it from the machine, in one shared module that every tool imports:

1. `scutil --get LocalHostName` and `hostname -s` (`macbook-pro-5`) compared against the catalog's
   `tailscale_name` — an exact name match is the strongest signal, because it is set per machine
   rather than maintained by hand.
2. Fall back to a username match ONLY when exactly one host claims that user. Two hosts sharing a
   `user` is not an identity — return None rather than guessing.
3. Have `ssh_target(host)` return None for the host you are already on, so a caller physically
   cannot ssh to itself.

Keep it in `scripts/lib/fleet.py`-style shared code and have the indexer, the manager CLI and any
dispatcher import ONE copy. Two tools reimplementing "which host is local" drift apart, and the bug
returns in whichever one was not fixed.

Two riders, learned the same way:

- **Mark production / never-probe hosts `probe: false` in the catalog.** A host can belong in the
  inventory for naming and diagrams without being a probe target. Before this, the indexer ran its
  full agent-CLI probe against the production box purely because it was listed. Iterate
  `probeable_hosts()`, not every catalog entry, and emit a "probe disabled" row so the coverage
  line stays honest.
- **`shlex.quote` every interpolated value when building a remote command** — session ids, cwd,
  branch names. They come out of a JSON file, not a shell, and an unquoted cwd containing a space
  silently splits into two arguments.

Verify from BOTH ends, because the bug only reproduces on the non-controlling host: run the detector
on the workstation (expect its own id) and on the control plane (expect the control plane's id, with
no self-ssh). A fix verified only on the machine that was already correct proves nothing.

## Reporting

Report the owning HOST for every session, not just the id — that is the whole point of the index.
When a session lives on another machine, hand back the exact one-liner that opens it there.
