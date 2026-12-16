# Claude Code session forensics

Locating a Claude Code thread, reading it, and proving why it stopped. Paths are under
`~/.claude` unless noted.

## 1. Find the thread

```bash
# recent threads in one project bucket (slug = cwd with / -> -)
ls -lat ~/.claude/projects/-Users-<name>/*.jsonl | head -20

# every transcript touched in the last N hours, all buckets
find ~/.claude/projects -name '*.jsonl' -newermt '-3 hours'
```

Bucket name = the session cwd flattened: `/Users/maxpetrusenko` -> `-Users-maxpetrusenko`,
`/private/tmp/x` -> `-private-tmp-x`. Worktrees and scratch dirs get their own buckets, so a
thread that looks missing is often in a sibling bucket.

## 2. Summarise a transcript (stdlib only)

```python
import json, os, glob, time

def txt(c):
    if isinstance(c, str): return c
    if isinstance(c, list):
        out = []
        for x in c:
            if not isinstance(x, dict): continue
            t = x.get("type")
            if t == "text": out.append(x.get("text", ""))
            elif t == "thinking": out.append("[think] " + x.get("thinking", "")[:200])
            elif t == "tool_use": out.append(f"[tool {x.get('name')}] " + json.dumps(x.get("input", {}))[:250])
            elif t == "tool_result":
                cc = x.get("content"); out.append("[res] " + (cc if isinstance(cc, str) else txt(cc))[:250])
        return "\n".join(out)
    return ""

f = os.path.expanduser("~/.claude/projects/-Users-maxpetrusenko/<session-id>.jsonl")
msgs = []
for line in open(f, errors="ignore"):
    try: j = json.loads(line)
    except Exception: continue
    if j.get("type") in ("user", "assistant"):
        b = txt((j.get("message") or {}).get("content"))
        if b.strip(): msgs.append((j.get("timestamp", ""), b))
for ts, b in msgs[-10:]:
    print("-" * 60); print(ts); print(b[:1200])
```

Filter with `j.get("type")`; ignore lines that are pure metadata or have empty text.
The first `user` message whose text is not `<...>` boilerplate is the thread topic.
Useful single entries: `last-prompt` (last user prompt), `cost-state` (spend, tokens,
lines added), `system/turn_duration` (`pendingBackgroundAgentCount`, `version`), `pr-link`.

## 3. Map live processes to sessions

```bash
ls -lat ~/.claude/sessions/*.json          # LIVE pids only: sessionId, cwd, name, status, version
ls -lat /tmp/cc-socks/                     # <pid>.sock per live session
ps -eo pid,ppid,lstart,command | grep claude | grep -v grep
```

`claude --resume <session-id>` is the way back in; hand it over with the id.

## 4. Prove the death and its cause

```bash
# last lines of the transcript: an enqueue with no later remove = died holding it
# (same pattern holds for the sibling session that died with it)
grep -n 'queue-operation' <transcript>.jsonl | tail -10
tail -c 20 /private/tmp/claude-501/<slug>/<session>/tasks/<task-id>.output   # "[killed]"

# rule out an OS crash
ls -lat ~/Library/Logs/DiagnosticReports | head -20
log show --last 25m --predicate 'process CONTAINS "claude"' --style compact
log show --start "YYYY-MM-DD HH:MM:SS" --end "..." --style compact | grep -iE 'jetsam|SIGKILL|SIGSEGV|killed'

# client-side trigger: the self-update + daemon restart
cat ~/.claude/.last-update-result.json      # version_from / version_to / outcome
cat ~/.claude/daemon.log                    # "--- daemon start --- version=... pid=..."
cat ~/.claude/daemon.status.json
```

Signatures: `Entering exit handler` + `XPC connection invalidated ... cancelled the
connection by calling xpc_connection_cancel()` = the process exited itself (update,
quit, TUI restart) — not a kernel kill. No `.ips`, no jetsam, no signal => do not report
"crashed"; report "exited at <t>, in-flight work killed, cause = <trigger>".

Noise to dismiss: `node-*.ips` with `parentProc: python3` and
`Library not loaded: /usr/local/opt/icu4c/lib/libicui18n.*.dylib` — a script invoking a
broken Homebrew node, unrelated to Claude Code.

## 5. What survived (the part the user actually needs)

A killed session's transcript is intact; only in-flight background work died. Report the
durable state, verified on the host that owns it, not from the transcript:

- Background copies / long jobs launched by the session: read their own log and exit code.
  A detached remote job routinely finishes after the orchestrating session is dead.
- Cron/launchd lanes the session installed: `crontab -l | grep -n <block>`, compare against
  the `crontab-backup-*` snapshots next to the fleet logs to see what was added and when.
- Services the session started: `pgrep -fl <service>` and a real request, not a title.
- Lane output freshness is the honest liveness signal: a lane whose log mtime is days old
  is not running, whatever the crontab says.
- Run these checks on the host that holds the credentials and the cron install; a
  workstation's proxy can block or fail the same authenticated call.
