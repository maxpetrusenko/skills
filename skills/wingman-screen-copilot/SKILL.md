---
name: wingman-screen-copilot
description: Use when building or running the WINGMAN screen copilot.
version: 1.0.0
platforms: [macos]
metadata:
  hermes:
    tags: [screen-capture, gemini-live, macos, copilot, vision]
    category: software-development
---

# WINGMAN — screen-watching copilot ops

Project: `/Users/maxpetrusenko/Desktop/Projects/wingman` (Python venv, `.venv/bin/python -m wingman`).
Watches one screen/window, pushes one routed hint (`SAY`/`DIAGRAM`/`CODE`/`IDLE`) to a
full-screen page on the second display. Docs: `README.md`, `docs/PRD.md`.

## Current task pointer + agent wiring

- **Current exercise (2026-09-11):** `~/Desktop/parking-lot-interview` (AI parking attendant, FDE
  interview rehearsal). Spec that defines done:
  `.venv/bin/python -m pytest practice/test_parking_lot.py -x -q` (last check: `TODO 4: store id and
  spot_type` at `practice/parking_lot.py:80`; `solution/` passes 32, `tests/` green).
- Brain page: `brain/shared/projects/wingman` in the `manager` repo. Row written with the search
  aliases (parking lot interview, parking attendant, next coding task) so a Cursor brain lookup
  actually resolves.
- Cursor wiring: global always-apply rule `~/.cursor/rules/desktop-agents-global.mdc` (brain +
  Hermes skill lookup + current-task block) and repo-local
  `~/Desktop/parking-lot-interview/.cursor/rules/parking-lot-interview.mdc`.
- This is rehearsal, not a product sprint. Give Max the next move and the spec read; do not fill in
  `practice/` stubs or paste `solution/` answers unless he asks for implementation.

## Hard-won facts (do not rediscover)

1. **Gemini Live models are audio-native.** `LiveConnectConfig(response_modalities=[TEXT])`
   is rejected with code 1007: *"The requested combination of response modalities (TEXT) is not
   supported"*. Use `response_modalities=[AUDIO]` + `output_audio_transcription` and render the
   transcript. Live IDs verified working: `gemini-3.1-flash-live-preview` (1.1-1.6s),
   `gemini-2.5-flash-native-audio-latest`, `gemini-3.5-transcribe-live`. Plain vision polling
   uses `gemini-3.7-flash` (~2.2s) — cheaper, deterministic, text-native, so it's the default.
2. **Keep the live context manager alive.** `session = await client.aio.live.connect(...).__aenter__()`
   drops the async CM and the socket dies silently (hint returns empty after a 20s timeout).
   Store the CM (`self._cm`) and call `__aenter__` on it.
3. **Capture works with zero new clicks — via the CuaDriver bundle, not a shell.**
   `screencapture` fails instantly (*"could not create image from display"*) and
   `ffmpeg -f avfoundation -i "Capture screen 0"` **hangs forever** (wrap in
   `timeout -s KILL`) when the caller inherits VS Code's TCC identity
   (`com.microsoft.VSCode`, kTCCServiceScreenCapture=0). `/Applications/CuaDriver.app` carries
   `com.trycua.driver` (LSUIElement, already granted) — `open -a /Applications/CuaDriver.app`
   then `cua-driver call ...` captures fine. `com.apple.Terminal` is also already granted.
   Hermes' own `computer_use` tool holds the grant too; the `dir:/path` capture backend
   replays frames so loops stay testable without any permission.
4. **Window-scoped capture needs pid + window_id.** `get_window_state` requires both (an
   `app` string alone errors). Get them from `list_windows`, filter `app_name`, drop
   chrome/overlay windows (<200x120), prefer titled, take the largest; pass
   `include_accessibility_tree:false` to skip the expensive AX walk for a picture-only grab.
5. **`gemini-3.5-transcribe` returns the text in `part.audio_transcription.text`.**
   `resp.text` is empty and emits a "non-text parts in the response" warning. Latency ~2s;
   local `whisper-cli` with `ggml-small.bin` transcribed a test sentence in 1.0s and is the
   better default when a model file exists.
6. **Live sessions are capped and must be kept alive.** Audio+video without
   `context_window_compression` dies at 2 minutes; the websocket gets a `GoAway` around
   10 minutes. Send frames with `send_realtime_input(video=...)` (not `send_client_content`,
   which only seeds history on 3.x), store the resumption handle from
   `server_content.session_resumption_update`, and reconnect on empty output.
7. **Voice needs no grant here.** Microphone is already allowed for the host identity;
   `ffmpeg -f avfoundation -i ":0" -ac 1 -ar 16000 -f s16le -` streams PCM for a VAD loop.
   Relevant nuance: the `voice` trigger (hint after ~2.5s of silence post-speech) is the
   highest-signal trigger — that's when a person is actually stuck.
9. **Window BEFORE server = blank forever.** `--open` used to launch the second-screen window
   before uvicorn bound the port; the page load fails and WKWebView never retries, so the
   window sits there empty. Order matters: start the server, wait for the port to accept
   (`_wait_port`), then launch the window. This is the bug that made the first demo look dead.
10. **Chrome `--app --window-position` is a trap** here: Chrome opened with 0x0 bounds and no
   title and nothing appeared. `wingman/window.py` (borderless AppKit NSWindow sized with the
   target `NSScreen.frame()`, WKWebView, accessory activation policy, `orderFrontRegardless`)
   is deterministic and never steals focus. Do not map a level to
   `AppKit.kCGMaximumWindowLevel` — that constant does not exist in pyobjc; use
   `NSStatusWindowLevel`.
11. **Floating windows are invisible to `cua-driver list_windows`** (layer-0 only). Verify the
    second-screen window through Quartz instead:
    `Quartz.CGWindowListCopyWindowInfo(kCGWindowListOptionAll, kCGNullWindowID)` → filter owner
    `Python` + width>700, check `kCGWindowLayer`/`kCGWindowIsOnscreen`. To prove the page
    actually loaded (not a blank pane), read the server's `clients` count in `/state` — it is
    `len(state.subscribers)`, so `clients: 1` means a hint page is attached and streaming.
12. **Port 8787 belongs to Hermes' own web UI** (`~/.hermes/hermes-webui/server.py`, watchdog
    respawns it). wingman defaults to **8799**. Never kill a listener on 8787 to free the port.
13. **AppKit gotchas:** `NSWindow` has no `setResizable_` (resizability comes from
    `NSWindowStyleMaskResizable` in the style mask); `AppKit.kCGMaximumWindowLevel` does not
    exist (use `NSStatusWindowLevel`); give the window Titled|Closable|Miniaturizable|Resizable
    so Max can drag/resize/close it — a borderless fullscreen window was rejected outright.
14. **Anti-churn design that Max accepted:** the panel is a stable page — a step rail, a
    persistent answer outline (merged from `OUTLINE n|status|text` patches the model emits),
    clickable assumptions (`ASSUME label|basis`), and ONE move line. The card is replaced only
    when the move differs (token Jaccard < 0.5), the step advances, or Ask is pressed. Verified:
    59 frames / 65s with zero card changes and zero model calls while the screen was static.
    Do not let a hint stream rewrite the page on every tick — that was the original complaint.
15. **pkill patterns:** the loop runs as `.venv/bin/python -m wingman run`, so `pkill -f "wingman run"`
    is required. Match `-m wingman` when counting processes, and never `grep -c wingman` over
    `ps aux` — the pattern matches your own shell command line and the count lies.

## Display geometry on this Mac

Built-in = display index 0 (1512x982, main). LG ULTRAWIDE = index 1, 3440x1440 at
`(-3440,-391)` (left of main). Target the *secondary* display for hints; `wingman displays`
prints the live geometry. Launch: `wingman run --open` (Chrome `--app=` window pinned with
`--window-position`), fallback `set_window_frame` via cua-driver.

## Trigger policy (why hints don't spam)

Send a frame to the model only when dHash hamming distance `>= change_bits` (default 3) AND
`>= interval` (6s) elapsed, or `>= max_interval` (45s), or on `/ask`. A static editor costs
zero calls. Logs: `~/.wingman/sessions/*.jsonl` (frame hash, trigger, latency, hint).

## Verify before claiming done

```bash
open -a /Applications/CuaDriver.app     # capture identity (no prompt, no window)
.venv/bin/python -m wingman doctor      # backends + model + displays
.venv/bin/python -m wingman run --app Cursor --mic-file rec.aiff --port 8787
curl -s localhost:8787/state | python3 -m json.tool | head -30   # frames_seen, heard, history
.venv/bin/python tests/e2e_check.py     # 8 checks: SSE, history, page markers
```

A `dir:/path` capture backend replays dropped image files, so the whole loop is testable
without touching the screen. Verify a voice change with `say -o /tmp/x.aiff "sentence"`
plus `wingman listen --file /tmp/x.aiff` rather than recording Max's mic.

## Known level of trust

Vision hints can assert a defect that is not there (observed: a bogus `NameError` claim about
`parking_lot.py`'s `exit()`). Treat a hint as a prompt to look, never as truth, and say so
when reporting results.
