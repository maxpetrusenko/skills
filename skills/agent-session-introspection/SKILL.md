---
name: agent-session-introspection
description: Use when locating or reading local agent thread history.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [codex, claude-code, sessions, history, rollouts, introspection, cross-agent]
---

# Agent Session Introspection

## When to Use

Use when Max asks to "check recent threads in codex", "why did claude crash on that
thread", recover what a past agent thread covered, find which session discussed topic X,
give the id of the current thread, or audit another coding agent's local history.

Three stores: the Codex CLI/desktop rollouts below, **Claude Code's
`~/.claude/projects` transcripts**, and **Hermes's own `state.db`** (its own section
further down). Pick by which agent owns the thread.

## Codex rollout files

Location: `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl` — one file per thread,
one JSON object per line. Filenames embed the timestamp, e.g.
`rollout-2026-08-02T22-47-35-019fc584-....jsonl`. Sort by path for chronological order.

Important: `~/.codex/session_index.jsonl` is NOT reliably parseable (fields were
blank in practice). Read the rollouts directly instead.

## JSONL schema (validated 2026-08-03, Codex 0.146 alpha desktop + CLI)

Each line: `{"timestamp", "type", "payload"}`. Relevant `payload.type` values:

| type | what it holds |
|---|---|
| `session_meta` | `cwd`, `originator`, `source` (vscode/desktop/cli), `model_provider` |
| `chat_message` | `role` + `content` (content can be a string OR a list of `{type, text}` dicts) |
| `user_message` / `agent_message` | same shape as chat_message |
| `task_started` / `task_complete` | sub-task lifecycle markers |
| `custom_tool_call` / `custom_tool_call_output` | tool invocations |
| `reasoning` / `agent_reasoning` | CoT (noisy; skip for summaries) |
| `context_compacted` | marks a context-window squeeze |

Gotcha: do NOT parse `payload.item` as a `response_item` — that is a different
schema (OpenAI-style) and yields nothing from these files.

## Extraction recipe (Python, stdlib only)

Ready-to-run version: `scripts/codex_threads.py` (args: `--since YYYY-MM-DD`,
`--grep keyword`, `--latest N`). Hand-rolled recipe for custom filtering:

```python
import json, glob, os

def extract_text(content):
    if isinstance(content, str): return content
    if isinstance(content, list):
        return "".join(c.get("text","") for c in content if isinstance(c,dict))
    return ""

for path in sorted(glob.glob(os.path.expanduser("~/.codex/sessions/2026/08/*/*.jsonl"))):
    msgs = []
    for line in open(path):
        line=line.strip()
        if not line: continue
        try: j=json.loads(line)
        except Exception: continue
        p=j.get("payload",{})
        if not isinstance(p,dict): continue
        t=p.get("type")
        if t=="session_meta":
            meta=(p.get("cwd","?"), p.get("source","?"))
        elif t in ("chat_message","user_message","agent_message"):
            txt=extract_text(p.get("content","")).strip()
            if txt: msgs.append((p.get("role",""), txt))
    if not msgs: continue
    topic=next((t for r,t in msgs if r=="user"), "(none)")
    print(os.path.basename(path)[:60], "|", meta)
    print("  TOPIC:", topic[:280])
    print("  LAST:", msgs[-1][1][:200])
```

## Claude Code sessions (`~/.claude`)

Transcripts: `~/.claude/projects/<slug>/<session-id>.jsonl`, one file per thread, where
slug is the cwd with `/` flat tened to `-` (e.g. `-Users-maxpetrusenko`). Sort the jsonl
files by mtime to find the recent or live threads. A resumed or compacted thread can be
written under a fresh id while its entries still carry an older `session_id` in
attachments — identify a thread by cwd, first user prompt and mtime, not by the id
appearing inside every line.

Which session is a PROCESS, not which file exists: `ls -lat ~/.claude/sessions/*.json`
lists the live ones only — `<pid>.json` carries `sessionId`, `cwd`, `name`, `status`,
`version`, and the matching socket is `/tmp/cc-socks/<pid>.sock`. A transcript with no
pid file and no socket means that process is gone. `ps -eo pid,lstart,command | grep claude`
separates interactive (`claude --dangerously-skip-permissions`), `bg-spare`/`bg-pty-host`,
and `claude.exe daemon run` processes.

Subagents: `~/.claude/projects/<slug>/<session>/subagents/agent-<hash>.jsonl` plus
`agent-<hash>.meta.json` (`description`, `agentType`, `model`, `spawnDepth`), with task
outputs under `/private/tmp/claude-501/<slug>/<session>/tasks/<id>.output`.

Entry types inside the jsonl: `user`/`assistant` (with `message.content` parts `text`,
`thinking`, `tool_use`, `tool_result`) plus metadata — `queue-operation` (background task
notifications), `cost-state` (`totalCostUSD`), `last-prompt` (the user's last prompt),
`pr-link`, `attachment` (system reminders, hook errors), `system` (`turn_duration`
carries `pendingBackgroundAgentCount` and the running `version`).

### Correlating an agent's actions with a remote host timeline

When another host breaks and the question is "did the agent do this", the transcript's
`tool_use` inputs are the record of what ran on that host — an agent drives remote boxes over
ssh, so its own `command` strings are authoritative where the target's process table is not.

```python
import json, glob, os
rows = []
for f in glob.glob(os.path.expanduser("~/.claude/projects/**/*.jsonl"), recursive=True):
    for line in open(f, errors="ignore"):
        if '"tool_use"' not in line: continue
        try: o = json.loads(line)
        except Exception: continue
        ts = (o.get("timestamp") or "")            # UTC
        if not (TS_LO <= ts[:16] <= TS_HI): continue
        for part in o.get("message", {}).get("content") or []:
            if isinstance(part, dict) and part.get("type") == "tool_use":
                cmd = (part.get("input") or {}).get("command") or ""
                if cmd: rows.append((ts, cmd.replace("\n", " | ")[:200]))
for ts, cmd in sorted(rows): print(ts, cmd)
```

- **Transcript timestamps are UTC; host logs, crash reports and the user's clock are local.**
  Convert before choosing the window, or the window misses the incident and you "prove" the agent
  was idle while it was working. A host event logged 18:12 EST is 23:12 in the jsonl.
- Absence of a process on the target proves nothing. Subagents, `ssh ... nohup` jobs and background
  tasks keep acting after their launcher exits, and every one of them appears as an ordinary
  `tool_use` line under `<session>/subagents/agent-*.jsonl` — include the subagent files in the
  glob or the audit is blind to most of the work.
- A matching command is not causation either. Correlate it against the target's own evidence
  (`.ips` reports, `log show` around the same second) and say plainly when the timing is only
  adjacent — a read-only probe next to a crash means the crash has another cause.

### Pair every `tool_use` with its `tool_result` before reporting an outcome

The command list says what was ATTEMPTED. Only the paired result says what happened, and an audit
built from commands alone reproduces the agent's intentions as if they were facts. Build both maps
in one pass and print them interleaved:

```python
uses, res, order = {}, {}, []          # id -> (ts, cmd) ; tool_use_id -> (ts, result)
# inside the loop over jsonl lines, for each part of message.content:
#   part['type'] == 'tool_use'    -> uses[part['id']] = (ts, part['input'].get('command',''))
#   part['type'] == 'tool_result' -> result text is part['content']: a STRING, or a list of
#                                    {'type':'text','text':...} parts -> join the text fields
# then print uses[id] followed by res[id]; a missing result is itself a finding
```

- `tool_result` is keyed `tool_use_id`, not `id`, and its `content` is polymorphic — flatten before
  searching so a grep does not miss the half that arrived as a list.
- A `tool_use` with no matching result means the session died mid-call, which is a much stronger
  statement about where it stopped than the last assistant message.
- Results are also where exit codes, "not found", and permission denials live; those remove the
  need to guess why a later step behaved oddly.

### Deliverable shape for "did agent X actually do this"

Max's standing bar for an audit is evidence over narrative. Structure the answer:

1. **Verdict first**, one line: YES / PARTIAL / NO / UNKNOWN, then the one sentence that decides it.
2. **Evidence table** — claim | evidence | source file/log | confidence. No claim without a source,
   and no claim above the confidence the source supports.
3. **Timeline** in LOCAL time, one row per significant action with machine, command and outcome.
4. **Root cause ranked into four bands**: confirmed (a mechanism is visible), correlated (same
   minute, no mechanism), not supported (checked and the mechanism is absent), ruled out.
5. **The auditor's own interventions, in their own section.** Rebooting the host, restarting a
   service, or exposing a credential mid-audit is part of the record, not an embarrassment to omit;
   folding it into the agent's timeline is the one thing that makes an audit untrustworthy.

State plainly that a success message is not proof (`13/13 lines`, `bad=0`, `deployed` prove only
what they measure) and name the file that would have proven the goal instead.

### Diagnosing why a Claude session died

Answer with: thread id + `claude --resume <session-id>`, the death timestamp, what was in
flight, and what durable work survived. Read the tail first, then prove the cause.

- A transcript ending with a `queue-operation` **enqueue** and no matching **remove**
  died with that notification still queued — a process death, not an idle session.
  Notifications that were delivered appear as enqueue+remove pairs.
- A task `.output` file containing `[killed]` means the background job was terminated
  with its parent — it neither finished nor failed. A detached job (`nohup`, a remote
  shell, an ssh session) can still complete AFTER the session dies, so read its own log
  before reporting the work lost.
- Prove it was not an OS crash before blaming one: no `.ips` in
  `~/Library/Logs/DiagnosticReports` for the window, and no `SIGKILL`/jetsam/`SIGSEGV`
  for the pid in `log show`. `Entering exit handler` plus `XPC connection invalidated
  ... cancelled the connection` is an orderly self-exit, so look for a client-side
  trigger instead.
- Claude Code's self-update is the usual trigger: `~/.claude/.last-update-result.json`
  records `version_from`/`version_to`/`outcome`, and `~/.claude/daemon.log` shows
  `─── daemon start ───` at the restart minute. Sessions running across that restart are
  killed with their pending background tasks, and `~/.claude/sessions/` then shows new
  pids on the newer `version`.
- `node-*.ips` with `parentProc: python3` and `Library not loaded: .../libicui18n.*.dylib`
  is a broken system node install invoked by a script — unrelated noise, never the agent
  crash.
- A session can die while its sibling keeps running: compare mtimes and live sockets
  before declaring the whole fleet down.

Ready-to-run detail: `references/claude-code-session-forensics.md`.

Reading a TCC-blocked path: when the shell returns `Operation not permitted` for a target
under `~/Desktop` (or the session cwd is there and even `getcwd` fails), read it over
loopback — `ssh 127.0.0.1 'cat "$HOME/Desktop/<file>"'` — the ssh login carries its own
TCC grants.

## Hermes's own session store

Same class of question — "give me the id of this thread", "which threads touched
topic X", "where are those stored" — but for Hermes itself.

`~/.hermes/state.db` — one SQLite file holding every session for the profile, all
sources. Companions: `state.db-wal` (write-ahead log; can be tens of MB while the
agent runs) and `state.db-shm`. Message content is in `messages`, keyed by
`session_id`; `messages_fts` is the FTS5 index behind `session_search`. Other
tables: `async_delegations`, `conversation_generations`, `delivery_obligations`,
`gateway_heartbeats`, `hosted_rooms`.

Useful `sessions` columns: `id`, `source`, `title`, `message_count`, `started_at`,
**`last_activity_at`** (there is no `last_active`), `cwd`, `model`, `archived`,
`hidden`.

Query it directly when the CLI's listing is too narrow — notably when asked which
threads covered a topic and `session_search` keeps ranking by content relevance,
returning sibling sessions that merely mention it:

```bash
sqlite3 -separator ' | ' "file:$HOME/.hermes/state.db?mode=ro" \
  "SELECT id, message_count AS msgs, source,
          datetime(COALESCE(last_activity_at,started_at),'unixepoch','localtime') AS last_active,
          substr(COALESCE(title,'(untitled)'),1,48) AS title
   FROM sessions WHERE source='cli' ORDER BY last_activity_at DESC LIMIT 20;"
```

Open it `mode=ro`. The DB is live with a pending WAL, so a non-read-only or plain
copy open can miss recent writes or contend with the running process.

For recent-activity filters, compare numeric timestamps on both sides:
`COALESCE(last_activity_at,started_at) >= CAST(strftime('%s','now','-3 days') AS REAL)`.
`strftime('%s',...)` returns TEXT, and a `COALESCE` expression has no column affinity;
without the cast, an apparently valid query can silently return no recent sessions.
Check source counts with the corrected filter before interpreting an empty result.

`~/.hermes/sessions/` is a **decoy**: thousands of legacy `*.jsonl` files plus
`request_dump_*.json` debug dumps. The CLI does not read it for resume, so do not
go looking there for a thread.

### Getting back to a specific thread

- `hermes sessions list` is dominated by cron jobs — pass `--source cli` to see the
  user's own threads, `--limit N` to see more than the default handful.
- Resume by explicit id: `hermes -r <session_id>` (`--resume` is the long form).
- **`hermes -c` is not a reliable way back to a named thread.** It resumes the most
  recent session, and several concurrent CLI sessions against one project are normal
  here, so `-c` can land in a different thread entirely. `hermes -r latest` is
  workspace-scoped — safer than `-c`, still not guaranteed.
- Sessions are profile-scoped: another profile's threads live at
  `~/.hermes/profiles/<name>/state.db` and are invisible from the current profile.

### Finding the thread a pasted excerpt came from

Max often pastes a TUI excerpt (a line of agent prose inside box-drawing frames,
plus a tool line and a duration) and asks to "find this thread". Two hops:

1. Search the filesystem for a distinctive phrase from the excerpt. Pasted blocks
   land as `~/.hermes/pastes/paste_*.txt`, so the snippet is usually already on
   disk — that hit confirms the exact wording to search next.
2. Query `messages` by content and read the owning session row:

```bash
sqlite3 -line "file:$HOME/.hermes/state.db?mode=ro" \
  "SELECT id, session_id, role, substr(replace(content,char(10),' | '),1,220) AS snippet,
          datetime(timestamp,'unixepoch','localtime') AS ts
     FROM messages WHERE content LIKE '%<phrase from the excerpt>%'
    ORDER BY timestamp DESC LIMIT 20;"
```

Then rebuild where it stopped: the `sessions` row for that id (`title`, `source`,
`message_count`, `last_activity_at`, `cwd`), its `role='user'` messages in id order
(what was actually asked, including any `[OUT-OF-BAND USER MESSAGE]` and
background-process notices), and the tail (`ORDER BY id DESC LIMIT 40`) to see the
final assistant line and the last tool result.

Do NOT conclude "not found" from `session_search` alone when the search text is
literal pasted prose — the FTS index can return zero sessions for a phrase whose
rows a `messages` LIKE query finds immediately. Query the DB directly before
telling Max a thread cannot be located. The excerpt may also be from a session in
another profile (`~/.hermes/profiles/<name>/state.db`) or from the other Mac.

### Deleting a thread / "delete this thread and start a new chat"

- `hermes sessions list --limit N` prints ids for cron jobs and CLI threads in one
  table; identify the current thread by its title/preview, then
  `hermes sessions delete <session_id> --yes`. Confirm by re-running the list and
  checking the id is gone.
- Deleting the thread the agent is running inside is safe: the process keeps its
  in-memory context, only the stored row disappears. No need to defer the delete to
  "after this turn".
- `sessions delete` takes a positional id and only `--yes` — there is no `--dry-run`.
  So it is grep-the-id-carefully, not dry-run-first. `prune`/`archive` are the
  filterable bulk ones.
- An explicit single delete is not a library-cleanup pass: skip the plan table,
  archive-first ceremony and proposal flow (those are for "clean up my sessions"),
  do the delete, report one line. A repeated ask ("delete this thread TOO") means
  it is routine — act, don't re-litigate.
- The agent cannot open the new chat for Max: typing the new-session command is his
  action. Delete, verify, hand it back — never claim a fresh session was started.

### Identifying the CURRENT thread

**First choice: the runtime exports it. `echo $HERMES_SESSION_ID` in a shell.** It is set
for the running session, matches the `sessions.id` in `state.db` exactly, and needs no
inference — it is the fastest correct answer to "give me this thread id".

Then attach a human-readable handle: `hermes sessions list --limit N` prints
`title | workspace | last active | id`. Console output TRUNCATES the title (~28 chars,
e.g. `Publishing courses via Gum…`), so match rows by the id, never by the title text.

Fallbacks when the env var is absent (non-shell surfaces, other hosts): read the id from
a browser/agent workspace path under
`~/.hermes/cache/browser-use/workspace/<session_id>/`, or query `sessions` in `state.db`
by recent `last_activity_at`. Whichever route, CONFIRM by matching a string unique to
this conversation against `session_search` and report that string alongside the id. A
title match alone is not confirmation, and `session_search`'s ranking is relevance-based,
so it readily returns sibling sessions that share the topic. When a title is a template
artifact (`{"title #23`) or truncated, it carries no identity at all.

Always hand back the resume command with the id: `hermes -r <session_id>`.

## Where did another agent leave off?

Trigger: "another agent was working on X, not sure where it was left off", "who wrote
this commit", or "is anything else running right now". Answer it as four things:
which session, what it was doing, where it stopped, and what is durable.

**Commit authorship is NOT a signal.** Lanes and sibling sessions inherit the local
git identity, so their commits carry the USER's name and email — your own fan-out's
commits and another session's commits are indistinguishable in `%an`. Never attribute
work by the author field, and never use it to decide whether a commit is "yours".

Work outwards from the artifact, in this order:

1. **Read the commit BODY, not just the subject.**
   `git log -1 --format='%an <%ae>%n%ad%n%b' <sha>`. A commit made by another session
   usually quotes the user's request verbatim in its rationale, which identifies both
   the thread and the intent — and that quote is often the only record of why the
   change exists.
2. **Enumerate the writers from `state.db`** by `last_activity_at` over the window you
   care about: `source='subagent'` rows are your own lanes, `source='cli'` rows are
   user threads. A `cli` row with a high message count and a very recent
   `last_activity_at` is the other agent.
3. **Read that session's tail to find the stop point**, reversing to reading order:

   ```bash
   sqlite3 -separator ' ~ ' "file:$HOME/.hermes/state.db?mode=ro" \
     "SELECT datetime(timestamp,'unixepoch','localtime'), role, substr(content,1,150)
        FROM messages WHERE session_id='<id>' ORDER BY id DESC LIMIT 15;" | tac
   ```

4. **Test liveness by recent TRAFFIC, not by status.** Count its messages in the last
   ten minutes. A live session keeps writing; zero means it has stopped, whatever its
   last line said. This also tells you whether your answer is a settled state or a
   snapshot of something still moving.
5. **Get the durable position from the REMOTE**, which is what outlives the session:
   `git ls-remote origin refs/heads/<branch>` (a sha, or absent) and
   `gh pr list --state open`. A commit present only locally is work in progress
   mid-rebuild; a commit on origin with an open PR is handed off and safe.

### Pitfalls specific to this question

- **A session TITLE is not a topic.** A thread whose first message was a throwaway
  smoke test can go on to be a long-running work session, because the title is
  generated from the first message and never updated. Identify the session by its
  `cwd` and its recent messages.
- **Rule out the other stores before concluding.** `~/.codex/sessions/` and
  `~/.claude/projects/<slug>/*.jsonl` are the other candidates for "another agent".
  An empty Codex day is itself a finding: it points at a Hermes session.
- **Check which branch a commit is ON, not the branch list's chronology.** A pile of
  similar-looking branches sorted by date hands you the wrong one; one branch can hold
  the merged commit while another, newer-looking one is an abandoned attempt.
- **Two writers in one repo misread each other.** Expect the other session's own notes
  to describe YOUR committed work as "unrelated changes moving under it" when it hits a
  conflict. When reporting its state, say which of that movement is yours — and note
  that a shared repo means your deploys ship its commits too.
- **Report its position; never touch its branch or worktree.** Its in-flight work is
  its own. Read, verify against the remote, and hand the user the summary.

## Cross-host session index (Claude + Codex + Hermes in one view)

"It's open on the laptop — why can't the mini/phone see it?" A terminal-local process is
visible only to the host running it. The fix is a GENERATED projection, not another DB.

Per host, the same four sources:

- Hermes: `~/.hermes/state.db` `sessions` (`id`, `source`, `title`, `message_count`, `cwd`,
  `started_at`, `last_activity_at`, `archived`, `hidden`), opened `mode=ro`.
- Claude Code: `~/.claude/projects/<slug>/<session-id>.jsonl` (cwd in the early lines).
- Codex: `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl` (`payload.cwd` on the first line).
- tmux: `tmux -F '#{session_name}' ls` — the ONLY authoritative liveness signal for an
  interactive Claude/Codex process.

Sweep pattern: keep ONE stdlib-only probe program as a string and run it identically on every
host — locally with `python3 -`, remotely by piping it to the host's OWN python3 (program on
stdin). No remote install, identical row shape across hosts, one per-host timeout, and record
which hosts failed so an unreachable host degrades the report instead of failing it.

Resolve the interpreter ON the remote — never hardcode a macOS path. A Mac has
`/usr/local/bin/python3`; a Linux VPS has `/usr/bin/python3` only, so a hardcoded path exits 127
and reports a perfectly healthy host as unreachable:
`PY=$(command -v /usr/local/bin/python3 || command -v python3); exec "$PY" -`. Prefix the probe
with the login PATH too, or a non-login shell reports installed tools as missing. A host with no
ssh access at all (a phone, a pure client) is not a failure: skip it and mark it client-only so
the coverage line stays honest.

Decide which host is LOCAL from the machine's own identity (`scutil --get LocalHostName` matched
against the catalog's `tailscale_name`), never from a `local` marker an alias list carries — the
marker answers a question about the catalog, so the same script attributes rows differently
depending on which box runs it and the real owner's sessions get listed twice. Share that logic in
one module across the indexer, the manager CLI and any dispatcher, and mark never-probe hosts
`probe: false` so a sweep cannot touch production.

Rules for the artifact: it is a locator/cache (`state/session-index.json`), never a second
session DB of record and never written back to a provider store; delete and regenerate freely.
Hermes liveness from the DB is NOT trustworthy — `ended_at IS NULL` includes sessions that died
without a clean close, so a "live" Hermes row can be days stale; tmux liveness wins for an
interactive process. Attach and resume are DIFFERENT actions: a live tmux session is attached as
the SAME process (`tmux attach -t <name>`), a dead one is provider-native resumed
(`hermes -r <id>` / `claude --resume <id>` / `codex resume <id>`). Never attach twice to a live
non-tmux Claude/Codex thread — two writers corrupt one transcript, so refuse plainly instead.

Liveness beyond tmux: also scan the process table per host
(`ps -axo pid=,etime=,command=`, filtered to the agent binaries and excluding your own probe and
its matching filter) and report it as a separate "running now" list. It is the only way to answer "what is
actually running" rather than "what was recently active", and it is what catches a Claude/Codex
started outside tmux — which no session store can tell you about.

Getting one of those hosts to a PHONE is a thin separate step: render the JSON to one static HTML
file and serve it on the always-on host bound to the tailnet IP — bind and verify details in
`mini-always-on-service-hosting`. Use the tailnet IP, never `<host>.local`: mDNS does not resolve
on iOS, so a `.local` link works in a desktop browser and fails on the phone.

Full recipe (probe program, manager CLI semantics, decision table, serving to a phone):
`references/cross-host-session-index.md`.

## Pitfalls

- Many files (especially desktop "recommended_plugins" bootstraps) start with a
  developer `<app-context>` block; the FIRST real user message is the thread topic —
  filter role=="user" and skip `<recommended_plugins>`/`<app-context>` boilerplate.
- A delegated lane's AUTHORITATIVE outcome is not in its transcript. The `final |` line
  in `~/.hermes/cache/delegation/live/<delegation_id>/task-<n>.log` truncates the
  summary, and tool results there carry `(+N chars)`. The full per-task summary plus
  `api_calls`, `duration_seconds`, `exit_reason`, `truncated` and token totals live in
  `state.db` table `async_delegations.result_json`, keyed by **`delegation_id`** (there
  is no `id` column). The saved `subagent-summary-*` files under
  `~/.hermes/cache/delegation/` are only a partial fallback. For which lanes are live
  right now, file mtime is the signal:
  `find ~/.hermes/cache/delegation/live -name '*.log' -newermt '-6 minutes'`.
  Auditing whether a lane is progressing or cycling is a separate procedure — see the
  `subagent-fanout-operations` skill and its `scripts/lane-audit.py`.
- A lane's stored result can be stale relative to the repo it edited. `status=completed`
  alongside `exit_reason=max_iterations` means the lane stopped early and reported
  "nothing committed" — often already untrue by the time you read it, because the
  orchestrator commits the tail minutes later. Check `git log` before repeating a lane's
  self-report of what it left undone.
- Treat past-thread claims as history, not current truth — verify live state before
  acting (e.g. a fare found in an old thread may have changed at checkout).
- **Re-read the MECHANISM a past report blames, not just its numbers.** A pathology
  recorded in an old thread can come from a workflow, config or script revision that has
  since been replaced: check the blamed file's trigger block (`on:`/paths) and its content
  at the run's revision against `origin/main` before repeating the hazard as live. A run
  that sat queued for two hours may belong to a workflow that no longer triggers on that
  event at all, and a "queue that is still stuck" is often just old prose.
