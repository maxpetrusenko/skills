---
name: desktop-demo-automation
description: |
  Click through native Mac apps (FileMaker, Numbers, Finder…) by named actions from an
  action map, and record narrated demo videos (glide + dwell + click, Max voice).
  Use for "open filemaker", "click X", "open schema", "make a demo video", "record a
  walkthrough". Canonical content lives in Notion; this file only loads it.
  Never for Mercor/Odin recordings.
version: 1.0.0
platforms: [macos]
metadata:
  hermes:
    tags: [computer-use, macos, demo, action-map, filemaker, recording]
    category: desktop
    related_skills: [macos-computer-use, computer-use]
---

# Desktop demo automation (loader)

Source of truth is Notion (Max edits it). Load fresh before acting:

```bash
P() { HTTPS_PROXY= HTTP_PROXY= https_proxy= http_proxy= ntn pages get "$1" </dev/null; }
P 40b272b5679780d9a44ef2a75e89cc72   # FileMaker Computer use skills (Max's entry page)
P 40b272b5679781cf8574f24c4dd56566   # 🗂 Skills index (START HERE): every category page + symptom -> page lookup
# Then ONLY the category pages the task needs (each = one JSON code block, source of truth):
P 40b272b5679781c2b821ed7ab5874592   # Actions · Open & navigate
P 40b272b5679781f7b8f1ff2341666a34   # Actions · Modes & menus
P 40b272b5679781788fb6c7a4bb96e666   # Actions · Dialogs
P 40b272b56797810582c7fc43af74fb7f   # Actions · Layout buttons & search (NOT implemented)
P 40b272b567978105a67dd53bdfbeda40   # Actions · Write (blocked)
P 40b272b5679781f184b5dd35aa022311   # Blockers · macOS (L0-L2)
P 40b272b5679781aea3d2d6de85eaf585   # Blockers · FileMaker built-in (L4-L8)
P 40b272b56797817bb9c3ff21802af00d   # Blockers · File scripts & plug-ins
P 40b272b5679781ee8406cfef21976f21   # Blockers · Other apps
P 40b272b567978196ae8edf7cb094b38a   # Blockers · Generic fallbacks & never-auto
# Run log database b3b0651fd7ac4b48b6320eb688dc2380 (one row per run / escalation)
P 40b272b5679781138ecfddc0111a7bd4   # Desktop Automation · Hermes (start here)
P 40b272b5679781ddb304d89d7de29543   # Safety & incidents (read first)
P 40b272b5679781b3a323ddb20776e3b3   # Blockers · prechecks & fallbacks (read before any click)
P 40b272b5679781b8bc4cf2962e662822   # Action maps (how Hermes clicks)
P 40b272b5679781bf9420f74763e4695d   # FileMaker Pro · Action map
P 40b272b56797813bbfc2dc6b53673d57   # FileMaker Pro · Menu catalog (what each command does)
P 40b272b5679781d5b9a9cf8a16b2c30d   # Navigation
P 40b272b5679781778a1aef4ed43f2a3d   # Clicking
P 40b272b567978178aeb5d7c2773fd9eb   # Tools
P 40b272b5679781faa5fada69540e37ed   # Scripts (run.py + plan.json)
```

## Hard rules (also in Notion; these win if Notion is unreachable)
1. Clicks go through the action map: `python3 ~/Movies/work-demo/act.py <app> "<phrase>"`.
   No match → add the action (dump AX once), don't screenshot-hunt.
2. One driver at a time: `act.py filemaker lock hermes` + `export DEMO_OWNER=hermes` before clicking; `act.py filemaker unlock hermes` after. BUSY = wait.
2b. Before any menu click, check the Menu catalog class; write/outward/danger need Max.
3. Live/hosted databases are read-only: leave dialogs with `dialog_cancel`; never `--allow-write` unless Max says so for that action.
4. Unexpected alert (Save changes?, Delete?) → stop. Live file: Don't Save → Cancel → tell Max.
5. Demo videos: plan.json → show Max the step table → dry run → `run.py --record` → check audio + frames.
6. Not for Mercor/Odin takes.
7. Stuck, menu item greyed out, or something covers the window → `python3 ~/Movies/work-demo/blockers.py scan`, then `blockers.py clear` (needs your lock). It loops until clear. Exit 5 = unknown/destructive → stop and ask Max. Never use vision to hunt around a blocker.
8. EVERY action is a visible mouse move + click (glide, hold 1 s, click) — menus, buttons, popups, Cancel, closing windows. No keyboard shortcuts, no Esc, no invisible AX clicks. act.py enforces this (keyboard steps are blocked). Every action and popup fix is narrated aloud (Max's voice) while the mouse moves.
9. Narration → actions: `python3 ~/Movies/work-demo/listen.py <audio or .txt>` shows the plan; add `--run` to perform it. Unmatched sentence = stop and ask.
10. Don't edit act.py, blockers.py, scan.js or the action map steps during a task. If an action fails, stop and report the exact output; propose the change. (2026-11-01: a run swapped dialog_cancel to an Esc key step and spent 41 model calls patching scripts instead of running them.)
11. Actions and blocker rules live in Notion category pages (one JSON block each, see Skills index). act.py / blockers.py run `notion_sync.py pull` at start (60 s cache) and merge into actions/filemaker.json and maps/blockers.json (caches only). To change one, edit the page's JSON block (or edit locally and run `notion_sync.py push`). Broken JSON on a page is ignored (that page's last good copy is used). The old "FileMaker · actions (JSON) (archived, generated)" page is a frozen snapshot: never read it.
12. On any blocker: find the matching rule on the Blockers pages (by text/source, via the Skills index lookup) and apply it immediately; only escalate if no rule matches. Every run/escalation is logged to the Run log DB by the scripts (no record data).
13. Narration voice is Max's clone only (F5 clone, mini :8881); never Kokoro/Michael. If the voice service is down, run silent and report.
14. A run is proof-of-artifacts, not proof-of-intent. A finished prerender, a warm TTS cache and
    "OK" lines prove only that prep succeeded. The run's proof is its own entry-script log plus its
    completion marker / timeline / muxed video. If the entry script's log is absent, it never got
    past its first guard or never started: report "never ran", never "probably ran".
15. Never disturb the demo box mid-run. No deploy/rsync, reboot, `killall -HUP WindowServer` or
    service restart while a demo, narration or recorder take is in flight; a killed run also
    destroys the evidence that would have explained it. Deploy before or after, never during.
16. Guards must leave a trace. A recorder guard that exits before opening its log makes a blocked
    run indistinguishable from one that never started. Append the verdict and reason to the log
    before exiting non-zero, and re-check the guard during the run, not only at start.

Run-proof chain, deploy hash comparison, and how to validate a TaskRecorder take with ffprobe:
`references/run-proof-and-recording-verification.md`.
