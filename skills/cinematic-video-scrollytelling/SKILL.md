---
name: cinematic-video-scrollytelling
description: Use when building cinematic video-background scrollytelling prototypes, especially Max Petrusenko / Markspiter / Flow / Veo pages. Enforces real asset quality, parent-as-controller orchestration, subagent lane separation, and cleanup discipline.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [design, scrollytelling, video, veo, flow, prototype, maxpetrusenko, orchestration]
    related_skills: [claude-design, gstack-design-html, video-understanding, multi-host-hermes-orchestration]
---

# Cinematic Video Scrollytelling

## Use this when

Use this skill when the user asks for:

- cinematic scrollytelling pages
- video-background prototypes
- Google Flow / Veo generated clips for a website
- Runway-style full-bleed visual chapters
- Max Petrusenko / Markspiter / warehouse / pastry storytelling pages
- fixing a static, fake, or weak video-placeholder design

## Non-negotiables

1. **No half-baked video artifacts.** Do not ship fake 2D placeholders as if they are final video work. If real clips are unavailable, label the page as a polished video-slot prototype and provide exact prompts/assets still needed.
2. **Parent is controller, not factory floor.** For non-trivial work, the parent Telegram/CLI lane stays steerable. Spawn subagents/background workers for research, prompt drafting, implementation, verification, and cleanup.
3. **Clean lane after yourself.** Every server, tunnel, browser, tmux session, and spawned worker must be tracked, reported, and cleaned or intentionally left running with a reason.
4. **Verification before confidence.** Verify file existence, browser rendering, console state, public URL, and video/media assets before saying done.
5. **Design taste beats motion theater.** Motion must support the story. Avoid generic gradients, fake cards, status badges, SaaS sludge, and decorative looping junk.

## Default architecture

Use a three-lane setup:

### Lane A: Research + prompts

Subagent owns:

- recover prior context with `session_search` / LCM
- inspect relevant existing skills and references
- draft Flow/Veo prompts per chapter
- identify required aspect ratios, clip duration, continuity, and negative prompts

Return a compact report, not a giant transcript.

### Lane B: Build implementation

Subagent or worker owns:

- implement self-contained prototype or repo change
- use real video slots, not pretend assets
- create config array for video URLs/files
- write copy and scroll states
- preserve a clean fallback for `prefers-reduced-motion`

### Lane C: Verification + cleanup

Subagent or parent owns:

- start local server/tunnel only when needed
- verify public URL with `curl -I -L`
- open browser and inspect visible rendering
- check console errors
- inspect video metadata with `ffprobe` if clips exist
- kill/close servers, tunnels, browsers, tmux sessions unless intentionally left running
- write a report path with process IDs and cleanup result

## Video quality gate

A clip is acceptable only if all are true:

- actual `.mp4`, `.webm`, or stable hosted video URL exists
- duration is usually 5-8 seconds for background chapters
- resolution and aspect ratio fit the layout target, commonly 16:9 or 9:16 depending on page section
- no embedded copy, captions, watermarks, UI chrome, logos, packaging, or accidental text unless explicitly intended
- visual continuity matches the previous and next shot
- loop start/end is not jarring for background use
- file size is reasonable enough for web preview, or the prototype clearly marks it as unoptimized
- reduced-motion fallback exists

If any item fails, do **not** present it as final. Say what failed and what is needed.

## Flow/Veo prompt pattern

Keep web copy out of the video prompt. Generate images/videos as scenes, not as webpage compositions.

Per-scene prompt shape:

```text
5-8 second cinematic video, [aspect ratio], [camera movement], [subject], [setting], [lighting], [texture], [motion], continuing from the previous shot with the same subject. No text, no captions, no logos, no UI, no packaging, no watermark.
```

For continuity, write separate scene prompts and one combined storyboard. Flow often works better one clip at a time.

## Prototype structure

For a standalone prototype:

- put files under `docs/prototypes/` for repo work, or `/tmp/<project>/` for throwaway previews
- include a top-level `chapters` config array:

```js
const chapters = [
  { id: 'origin', title: '...', copy: '...', video: './videos/origin.mp4', poster: './posters/origin.jpg' },
]
```

- use `<video muted autoplay loop playsinline preload="metadata">`
- include poster/fallback images
- support keyboard/readability and mobile layout
- avoid heavy dependencies unless the repo already uses them

## Verification checklist

Before final response:

- [ ] source context recovered or explicitly unavailable
- [ ] task split into lanes if non-trivial
- [ ] real video clips inspected, or prototype clearly labels video slots as pending
- [ ] file exists at the stated path
- [ ] browser render checked
- [ ] console errors checked when browser tooling is available
- [ ] public URL checked if provided
- [ ] all local servers/tunnels/browsers/workers cleaned or intentionally listed
- [ ] report says what is done, what is not done, and exact next action

## Cleanup commands

Use exact audits, not vibes:

```bash
ps -axo pid,ppid,etime,stat,command | egrep -i '[s]sh .*localhost.run|[p]ython3 -m http.server|[l]ocaltunnel|[g]stack|[b]rowse|[h]ermes chat|[t]mux'
tmux ls 2>/dev/null || true
```

For gstack browser:

```bash
~/.hermes/skills/gstack/browse/dist/browse disconnect || true
```

For finite background tasks, prefer `notify_on_complete=true` over noisy `watch_patterns`. Do not watch for broad strings like `https://` on a process that may emit multiple tunnel URLs.

## Final report shape

```text
DONE_WITH_CONCERNS | DONE | BLOCKED

Built:
- path/url: ...
- assets: real video | video slots pending

Verified:
- browser: ...
- console: ...
- public URL: ...

Not done:
- ...

Cleanup:
- killed/closed: ...
- still running: ... because ...

Next:
- one concrete action
```
