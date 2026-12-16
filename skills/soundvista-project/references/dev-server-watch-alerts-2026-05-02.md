# SoundVista dev-server watch alert lesson — 2026-05-02

## Context

During a SoundVista parity continuation, the CRA dev server was started with:

```bash
REACT_APP_DEV_AUTH_BYPASS=1 PORT=3200 npm start
```

A Hermes background process had a broad watch pattern matching `Compiled successfully`. After many hot reloads and a few transient partial-edit compile failures, queued alerts kept arriving for the old process ID even after the process was killed.

## What happened

Old watched process:

- Hermes session: `proc_0d808946f0eb`
- PID: `24940`
- It emitted historical sequences like:
  - `Compiled successfully!`
  - `Failed to compile.`
  - `Failed to compile.`
  - `Compiled successfully!`

The current app state was already healthy:

```bash
npm run build
curl -sS -o /dev/null -w '%{http_code}\n' http://localhost:3200/lobby
```

Both passed / returned `200`.

After killing the noisy watcher, a clean server was started without relying on that old watch process:

```bash
REACT_APP_DEV_AUTH_BYPASS=1 PORT=3200 npm start
```

The new live PID was `63056`, while the old PID no longer existed.

## Future handling

When repeated Hermes alerts mention an old background process ID:

1. Poll or list Hermes background processes first:

```bash
# via process tool
process list
```

2. Confirm OS-level PID state if needed:

```bash
ps -p <old_pid> -o pid=,stat=,command= || true
ps -p <new_pid> -o pid=,stat=,command= || true
```

3. Verify the app directly instead of trusting queued watcher text:

```bash
curl -sS -o /dev/null -w '%{http_code}\n' http://localhost:3200/lobby
npm run build
```

4. If the old process is gone and direct verification is healthy, treat repeated alerts as stale notification residue. Do not keep re-debugging the same dead proc ID.

5. If the exact same stale process ID continues to arrive repeatedly after verification, do not keep emitting user-visible status lines for each duplicate. Internally suppress/ignore the duplicate backlog unless one of these changes:
   - a new Hermes process ID appears;
   - the route probe starts failing;
   - the user explicitly asks for another check;
   - a fresh compile failure appears from a live process.

## Additional live-process wedge observed

Later the alert stream switched to a new live Hermes process:

- Hermes session: `proc_39be228a372b`
- Command:

```bash
BROWSER=none PORT=3201 REACT_APP_DEV_AUTH_BYPASS=1 REACT_APP_DEV_AUTH_BYPASS_EMAIL=max.petrusenko@gmail.com REACT_APP_DEV_AUTH_BYPASS_NAME=Alex ./node_modules/.bin/react-scripts start
```

This process reported `Compiled successfully!`, but the route probe hung:

```bash
curl -I --max-time 15 http://127.0.0.1:3201/lobby
# curl: (28) Operation timed out after 15001 milliseconds with 0 bytes received
```

`lsof` still showed a listener, but on a child Node PID:

```bash
lsof -nP -iTCP:3201 -sTCP:LISTEN
# node <child_pid> TCP *:3201 (LISTEN)
```

Fix used:

1. Kill the Hermes background process, not just the child listener:

```bash
# via process tool
process kill proc_39be228a372b
```

2. Restart cleanly without a broad `Compiled successfully` watch pattern:

```bash
BROWSER=none PORT=3201 REACT_APP_DEV_AUTH_BYPASS=1 REACT_APP_DEV_AUTH_BYPASS_EMAIL=max.petrusenko@gmail.com REACT_APP_DEV_AUTH_BYPASS_NAME=Alex ./node_modules/.bin/react-scripts start
```

3. Verify both listener and route response:

```bash
lsof -nP -iTCP:3201 -sTCP:LISTEN
curl -I --max-time 10 http://127.0.0.1:3201/lobby
# HTTP/1.1 200 OK
```

## Pitfall

A watch pattern like `Compiled successfully` is too broad for CRA. It fires on ordinary Sass/hot reload recompiles and can also surface historical output containing old failures. A successful compile does not guarantee the dev server is serving requests: in one observed case CRA reported success while `/lobby` hung for 15s. Prefer direct build/route verification for final state, and if a live process is wedged, kill/restart the Hermes background session cleanly. Repeated duplicate alerts can become terminal spam; after one grounded verification, silence is usually better than reassuring the user ten times about the same dead proc.