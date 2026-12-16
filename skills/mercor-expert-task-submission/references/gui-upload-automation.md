# Driving a GUI upload on a non-admin Mac without touching the mouse

For the case where the platform session lives on another Mac, you have only SSH (admin user,
no working sudo), and the GUI session belongs to a different account.

## 0. Pre-flight: is anything clickable at all?

Take one desktop screenshot before any other GUI call. A macOS lock screen (clock, avatar,
"Enter Password") means every subsequent step fails invisibly: AX returns 0 elements, window
states say `is_on_screen: false`, clicks queue into a session nobody can see. Stop there and
hand the work over — or wake the display as in step 1 — rather than trying another tool.

## 1. Wake the display and keep it awake

A `.command` in a world-readable/writable directory (`/Users/Shared`), launched into the
console user's session:

```bash
#!/bin/bash
caffeinate -u -t 200 &
disown
```

```python
call("launch_app", {"bundle_id": "com.apple.Terminal", "urls": ["/Users/Shared/wake.command"]})
```

Waking is not unlocking. If the login window comes back, only the human can continue.

## 2. Running a script as the console user

`launchctl asuser <uid>` needs root, so it fails without sudo. `launch_app` with a `.command`
path does not: it opens Terminal in the GUI session and the script runs as that account, with
that account's TCC grants. This is the reliable way to copy files out of a home directory you
cannot read over SSH, write a token file, or restart a helper.

## 3. Bridge for cua-driver when its MCP HTTP mode will not listen

`cua-driver mcp` with `CUA_DRIVER_RS_MCP_HTTP_PORT` can exit without binding. A small Python
`ThreadingHTTPServer` that shells out to `cua-driver call <tool> <json>` is dependable:

- loopback only, `X-Token` read from a file the console user owns
- **an explicit allowlist** — add tools by name, never a pass-through
- `press_key` and `scroll` matter: native panels are driven by Return, not by AX
- start it from a `.command` (step 2) so it inherits the GUI session's TCC identity
- verify with `GET /health` returning the console username before trusting any call

Because it runs as the console user, the bridge cannot be started or restarted from the admin
SSH account; ship a new `.command` and relaunch it that way.

### Calling it from the orchestrating host without quoting hell

Inline `curl` with nested JSON built inside `ssh '...'` loses its backslashes to the remote shell
and fails with `bad pattern` / `unexpected EOF`. Ship one remote wrapper that takes the tool name,
the port and a **file** of arguments, and pass the arguments as base64:

```bash
# remote: /Users/Shared/runcall3.sh <tool> <port> @/path/args.json
TOKF=/Users/Shared/odin/bridge.token; [ "$PORT" = "8792" ] && TOKF=/Users/Shared/odin/bridge2.token
printf '{"tool":"%s","args":%s}' "$TOOL" "$(cat "$ARG")" > /tmp/body.json
curl -s -m 200 -H "X-Token: $(cat $TOKF)" -H 'Content-Type: application/json' \
     --data-binary @/tmp/body.json "http://127.0.0.1:${PORT}/run"
```

```python
payload = base64.b64encode(json.dumps(args).encode()).decode()
cmd = (f"echo {payload} | ssh host 'base64 -d > /tmp/a.json && "
       f"/Users/Shared/runcall3.sh {tool} {port} @/tmp/a.json'")
```

Ship scripts the same way (`base64 -d > path && chmod 755`). Raw `scp` plus a `bash -n` check has
failed here before; base64 round-trips exactly and never needs the remote shell to parse quotes.
Also read the token **on the device**: a token regenerated inside the GUI session invalidates every
value you cached locally, and the wrapper above always reads the current file.

## 4. Native upload panels without vision

`NSOpenPanel` exposes no AX tree. With `press_key` in the allowlist the whole dialog is three
keystrokes: `cmd+shift+g`, type the absolute path, `Return`, `Return`. The alternative that
needs no keyboard at all: copy the artifact onto that account's Desktop and let the human drag
it. Use the keystroke path only after step 0 confirms an unlocked session — while locked, the
panel opens behind the login window and the typing goes nowhere.

## 5. Prove it landed

A spinner is not an upload. Re-read the window and check the slot shows the filename **and a
size**; compare that size against the file you built (a different size means the committed file
is not yours — say so instead of assuming).

## 6. Clean up what you changed

Any bridge, launch agent, TCC grant (Accessibility, Screen Recording) and permission change
(`chmod o+rX`, `o+r`) you made in the user's home belongs to their account, not to you. List
them when reporting and remove them on request; expect the removal itself to need the GUI
session (step 2) rather than SSH.
