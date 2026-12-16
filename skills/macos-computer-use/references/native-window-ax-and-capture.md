# Native windows: AX gaps, one-script batching, screen capture

AppKit and SwiftUI apps are not web pages: the accessibility tree may expose names and roles but no
geometry, keystrokes land only in the frontmost window, and the same app often keeps several
invisible duplicate windows. This is the loop that works on them.

## 1. Pick the window that has a tree

```python
wins = [w for w in call("list_windows", {})["windows"]
        if w.get("app_name") == APP and (w.get("title") or "")]
wins.sort(key=lambda w: bool(w.get("is_on_screen")), reverse=True)
pid, wid = wins[0]["pid"], wins[0]["window_id"]
```

A title-less window of the same app returns `elements: []` — probing it looks like broken TCC when
it is only the wrong `window_id`. Title first, then `is_on_screen`.

## 2. Front it, then act

`click` with an `element_token`, and every keystroke, silently do nothing while the window is not
frontmost. `bring_to_front {"pid","window_id"}` and require `activated: true` in the response
before the first click of the sequence. Re-front after anything that steals focus — a background
tracker, a permission dialog, or a second app raising itself between steps.

## 3. Coordinates when `bounds` is null

Serve one window screenshot and read centres off it:

```python
call("get_window_state", {"pid": pid, "window_id": wid,
                         "max_elements": 2,               # keep the JSON tiny
                         "screenshot_out_file": "/Users/Shared/odin/win.png"})
```

`max_elements` also protects against the payload blowing up: AX dumps of a rich window run to
ehundreds of elements, and control characters inside string values break a strict `json.loads`.
Strip them first when parsing a full dump:

```python
s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", raw)
body = json.loads(s, strict=False)
```

When the payload is large (a 100+ element tree runs past ~20 KB) do not try to carry it back through
the SSH pipe at all: truncation and control characters surface as `Invalid control character` or a
half-parsed object, which reads like an AX failure and is not one. Have the on-host shim write the
response to a file and pull it — `curl -s … -o /Users/Shared/resp.json; chmod 644`, then
`scp` and `json.loads` locally. The bridge returns the same bytes; only the transport changes.

Click coordinates are **window-local**; AX `bounds` are screen-native. Do not mix them.

## 4. Verify by pixels, not by readback

Text areas in these windows commonly report an empty AX `value` whether or not text is present, and
an element-token click returns `effect: "unverifiable"`. The only trustworthy check is a second
window screenshot compared against what you typed — take one before and after when a field matters.

## 5. One script, one wait

Each call that carries a screenshot costs tens of seconds end to end. For a multi-step flow, write
the whole sequence as one script that runs inside the GUI session and drives the driver directly:

```python
DV = "/Applications/CuaDriver.app/Contents/MacOS/cua-driver"
def call(tool, args):
    p = subprocess.run([DV, "call", tool, json.dumps(args)],
                       capture_output=True, text=True, timeout=120)
    try:
        return json.loads(p.stdout.strip())
    except Exception:
        return {"_raw": p.stdout[-500:], "_err": p.stderr[-300:]}
```

- Log every step into a list and write it to a file under `/Users/Shared` at the end, with
  `chmod 644`, so the SSH side reads one plain-text report instead of replaying the run.
- Relax permissions with `chmod -R go+rX` (capital X), never `chmod -R 644`, on a directory tree you
  share back. `644` strips the execute bit from every directory and the SSH side then gets
  `Permission denied` listing the very folder it is supposed to read.
- Deliver it as a double-clickable `.command` (base64 over SSH, `chmod 755`) and start it with
  `launch_app` on `com.apple.Terminal` — that inherits the console user's TCC grants.
- `osascript` + System Events is a trap for the same work: without an Automation grant it returns
  `-1719 osascript is not allowed assistive access` while the driver itself works fine. Do not fix
  that by granting Automation — do the same job with the driver (`hotkey {"keys": ["cmd", "w"]}`
  on the exact `pid`/`window_id` closes a window osascript cannot reach).

## 6. Recording the screen with ffmpeg

Discover the device index first; it differs per machine:

```bash
ffmpeg -hide_banner -f avfoundation -list_devices true -i ""   # "[0] Capture screen 0"
ffmpeg -f avfoundation -capture_cursor 1 -framerate 15 -i "0:none" -t 3 -pix_fmt yuv420p out.mp4
ffprobe -v error -show_entries stream=codec_name,width,height -show_entries format=duration out.mp4
```

- `-i "N:none"` records video with no audio; `N` is the screen index from the listing, never assume 0.
- The responsible binary needs Screen Recording. If the shell lacks it, launch the capture from a
  Terminal-owned `.command` instead of trying to grant TCC from SSH.
- A sleeping or locked display yields "could not create image from display" and no file — wake with
  `caffeinate -u -t 5` and keep the session alive with `caffeinate -d -i -m -s` as a LaunchAgent
  (`RunAtLoad` + `KeepAlive`); a bare `caffeinate -t N` dies with whoever started it.
- Verify the artefact before reporting it: expected codec, frame size and duration from `ffprobe`,
  then pull one frame (`ffmpeg -ss 3 -i out.mp4 -frames:v 1 check.png`) and look at it.

## 7. Probe the tree before committing to a method

One `get_window_state` on a titled window decides everything downstream — is this an AX job or a
pixels job?

| Result | Meaning | Route |
|---|---|---|
| 100+ elements, named buttons and `AXMenuBarItem`s | full tree | click by `element_token`, reach menus by name |
| elements present, `bounds: null` everywhere | tree without geometry | token clicks work; pixels only when the pointer must be seen |
| `elements: 0` + `degraded_reason: ax_window_unresolved` | this app does not map its CGWindow to the AX window it owns | stop retrying — screenshot + vision |
| only title-less 30-px / 500-px windows | the app has no document open | open one, re-probe |

`check_permissions` reporting Accessibility and Screen Recording true says nothing about the third
row: that is an app-side mapping gap, and re-fronting or re-granting never clears it. Time-box the
probe to one attempt per window, then pick the route.

## 8. Moving the pointer the way a hand moves

`move_cursor` takes only `x` and `y`; the *window* scope draws a virtual agent cursor, the
*desktop* scope moves the real OS pointer in desktop screenshot coordinates. Clamp a window-local
target to the origin before asking for a real move:
`desktop = (win.bounds.x + local_x, win.bounds.y + local_y)`.

The agent cursor has a motion model of its own — `set_agent_cursor_motion` accepts
`glide_duration_ms`, `arc_size` (0-1, not pixels), `arc_flow`, `spring`, `dwell_after_click_ms` and
`idle_hide_ms`, and `set_agent_cursor_theme` picks the sprite (default `cua.default`). Physics
attaches to a **session**, and a bare `cua-driver call` opens a new one every time, so the config
silently reverts to defaults between calls; `start_session` once, then pass `"session": sid` on
every subsequent call, and read `get_agent_cursor_state` to confirm the values stuck. What the
display renders is what a recording shows, so a *recorded* demo wants the real pointer plus
`-capture_cursor 1`; reach for the agent cursor when a person is watching the screen live.

Either way the pointer path is yours to sample: quadratic Bezier, smoothstep timing, a perpendicular
bow scaled to the distance, damped tremor, and an overshoot-and-correct on long reaches:

```python
def bezier_path(a, b, steps=28, tremor=0.8):
    ax, ay = a; bx, by = b
    dx, dy = bx - ax, by - ay; dist = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / dist, dx / dist
    curve = max(8.0, min(90.0, dist * 0.10)) * random.choice((-1, 1))
    cx, cy = (ax + bx) / 2 + nx * curve, (ay + by) / 2 + ny * curve
    pts = []
    for i in range(steps):
        t = i / (steps - 1); e = t * t * (3 - 2 * t)
        amp = tremor * (1 - t) ** 2
        pts.append(((1-e)**2*ax + 2*(1-e)*e*cx + e**2*bx + nx*random.uniform(-amp, amp),
                    (1-e)**2*ay + 2*(1-e)*e*cy + e**2*by + ny*random.uniform(-amp, amp)))
    pts.append(b)
    return pts
```

- **Cost the transport before choosing it.** The loopback bridge is not a fast path for movement: it
  shells `cua-driver call` per request, so a 24-point glide took 4.5 s (~180 ms a point) — visible
  crawling on camera. Compile `scripts/smooth_move.swift` on the target Mac and stream the whole path
  into that single process; the same glide then costs points x interval (~0.35 s at 12 ms). Build it
  from the console user's own session so it inherits that account's synthetic-input grant, and prove
  it with `get_cursor_position` before and after rather than by eye.
- **A measurement beats a look when verifying what happened.** `list_windows` → `is_on_screen`, a
  runner step that counts on-screen windows for the app, or `verify_state` are ground truth; a
  cluttered desktop invites a vision read to "see" a window that is already minimised. When one
  number settles it, sample the frame itself: `ffmpeg -ss T -i take.mp4 -frames:v 1 -vf
  crop=40:40:X:Y,scale=1:1 -f rawvideo -pix_fmt gray -` prints a single grey value that flips
  when the window leaves.
- **Extract exact frames by index, not by timestamp.** Input seeking (`-ss` before `-i`) on a
  variable-timestamp capture can hand back the previous keyframe; `-vf select=eq(n\,240) -vsync 0`
  gives frame 240 deterministically while you are checking what the video actually shows.
- Drive the click separately from the movement. A token click succeeds even with `bounds: null`, so
  the pointer can be nowhere near the control and the action still lands — fine for automation,
  wrong for a demo where the arrival of the pointer is part of what is being judged. When the
  pointer must be seen arriving, click by coordinate and keep the overshoot below the control's
  half-height.
- Park the pointer off-target after each click. A cursor that sits perfectly still on a
  control reads as machine-driven on video.

