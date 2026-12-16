---
name: dawn-task-flow
description: Step-by-step Mercor Dawn run index, from claim to Ready for Delivery. One path, 11 steps, every gate and skill named, with the dawn-golden checker per field. Use at the start of every Dawn run.
---

# Dawn Task Flow

Model: `johto-task-flow` (same shape: one path, gates named, proof per field). Field rules: `golden.md` (this folder). Checker: `dawn-golden-check <field> <file|->` (this folder `bin/`, linked in `~/.local/bin`).
Rules source of truth: Notion "Rules Dawn Mercor" (https://app.notion.com/p/425272b5679781e09f14c0e0fc09be8b). Notion is canonical, this folder is the mirror. Dawn Project: https://app.notion.com/p/425272b5679780caa790e50c8d2d1cb7 (Dawn Tasks, Dawn Rounds, Dawn Steps, Rules).

**HARD (Max 2026-12-06): same process as Johto.** Claude drafts each Studio field text in Notion (Dawn Steps value), Max approves it, then it is typed into Studio. Two allowed typists: (a) Claude through `human-typing` after Max approves, (b) Max types it himself. Both are fine. Max's own wording stays byte-exact (typos included); never rewrite Max's text.
**TYPE = APPROVE.** Max telling an agent to type a field is the approval for that exact text. Studio Submit stays a separate Max action.
**Never write Studio field text on a task where Max supplied the text.** Check, report, do not fix.
**Confidential.** Dawn, Mercor, Studio, the handbook and the Priority list are confidential. Never in recordings, narration, Goal, Metadata.rtf or Task Description.

## Gates and skills (every text field)
1. `unslop` (mandatory before any generated text), then at most one `humanizer` pass. One prose edit pass max.
2. `dawn-golden-check <field> <file>` must print `dawn-golden ✓`. A `✗` line is the Skill proof text, e.g. `dawn-golden ✗ G2 no for-whom`. Fix the span, rerun.
3. Max approval (chat: "type it" or "approved").
4. Typing: `human-typing` Author -> Enter -> Verify. Author = the exact approved text and its sha8; Enter = real keystrokes, no paste, one field at a time; Verify = Studio readback equals the approved text. A field is done only after the readback matches.
5. Notion Dawn Steps row: Status Draft -> Approved -> Typed in Studio, Skill proof column = the checker line.

## 11 Steps (claim to Ready for Delivery)

**0 storage gate (start of every run)** — `dawn-storage check` must print `dawn-storage ✓ PASS`. Rule (Max 2026-12-07): all Dawn data (handbook, downloads, golden and peer videos, transcripts, recordings, research docs) lives on the EVO drive (mini `/Volumes/EVO 990 4TB/mercor/dawn/...`) and in Notion, never on the mini internal disk or on uniclaw. A `✗ FIX <n> files` line blocks: `dawn-storage move` (copy to `.../dawn/inbox/<host>/<relpath>`, size + sha256 verified, then delete; uniclaw deletes run in a visible Terminal; manifest at `.../inbox/manifest.jsonl`), then rerun check. Exclusions (live task working files for recording, open recordings, pro `dawn-voicecue`) are in `bin/dawn-storage.json`. `dawn-storage notion` lists EVO video folders the golden-set page does not link (report only). Also gated at 8b and 11; a daily mini cron alerts on FIX.

**1 claim** — pick or claim a Dawn task in Studio (up to 3 open at once). Open the Dawn Tasks row in Notion. Read `golden.md` and the handbook Changelog and #project-dawn-announcement for new rules. Set the day's UI-diversity change (resolution, light/dark, wallpaper, dock side or size, accent, sidebar icon size).

**2 idea fields (16 versioned + 3 task-level)** — Domain, Main app and Supporting apps are task-level fields: they live as Dawn My Tasks properties (source of truth) and are NOT versioned unless the task details change; new versions get no Steps rows for them, V1..V8 rows stay as history, and their golden check runs against the task properties (result: a "Task fields check" line in the task's Agent notes). Versioned: Goal, Suggest an app, Why is this app relevant (optional), Chain, Starting input, Chain vision, Expertise 1/2/3, Anticipated judgment calls, Workflow 1-4, Input files, Final output files (Studio order, `golden.md`). Before drafting: phase0 reuse check; main app from the Priority list (`golden.md` MA); chain eligibility (not from scratch).

**3 AI pass** — Claude drafts into Notion Dawn Steps (one row per field, one version per draft). Gates: `unslop`, `humanizer` (one pass total), `dawn-golden-check` per field, then `dawn-golden-check all <labelled file>` for the whole idea (cross-field: main app carries most phases, input rows match the file tables, Goal 1-2 sentences). Max-supplied text is checked only.

**4 Max approval** — Max approves each field or says "type it". No typing before approval. Record Max's words in the Notion row.

**5 typing into Studio** — `human-typing` Author/Enter/Verify, or Max types. One typist at a time, one field at a time, readback before the next. Submit idea. Studio asks every question: a missed one is a send-back.

**6 idea check and review** — automatic Idea Check (about 1 min). Sent back -> read the reason, fix the span (`golden.md` has the known send-backs), "Revise idea" or "Fresh Start" on the same task, rerun the checker, resubmit. "Escalate to human" only after a real attempt. Limit: 3 idea reviews. Wait for approval before recording. Known send-back: qwypa99b V5 "not complex enough (Expertise 1 of 3)" (rule E1, `golden.md`).

**7 prep and recording** (gates 7a, 7b, then record)
- **7a script gate.** `dawn-gate pre <script.md>` (this folder `bin/dawn-gate`, linked in `~/.local/bin`; wraps `/Users/maxpetrusenko/dawn-voicecue/task/review/dawn_gate.py` + `golden_thresholds.yaml`). Proof = first output line `dawn-gate pre ✓ PASS (...)`. A `✗ FIX` line blocks: fix the script, rerun. No rehearsal before PASS.
- **7b rehearsal.** voicecue/Textream read-through: `dawn-rehearse run` (runs `rehearse.py` in `/Users/maxpetrusenko/dawn-voicecue/task/demo/voicecue/`, writes `rehearsal/timeline-<run>.jsonl`; for another task set `DAWN_VOICECUE_DIR`), then `dawn-rehearse sync rehearsal/timeline-<run>.jsonl` (= `sync_check.py`: cursor on target, 2.5 s lead, 1 s pause after click, no idle over 14 s, no circling over 3 s, quick clicks under 20%). Proof = first line `dawn-rehearse ✓ sync_check PASS <timeline>`. Live reading: `start.sh` (Textream + cues, see voicecue `README.md`).
- **Record.** Empty Desktop, Do Not Disturb, test recording, Accessibility Inspector running, dock side with clock seconds. Goal doc open behind TaskRecorder.prefill TaskRecorder with the exact approved Goal and app list. Opening <= 2 min with the Goal on screen, load files from an empty app, work in the main app, check the result on camera, epilogue <= 4:00. Never edit or trim. Narration is the number one send-back: What, Where, Why for every step.
- **Narration method (Loom a5871077, 2026-11-25).** Merges into the rules above; the stricter rules win.
  - 3W: what = the action; where = the exact app, control, file, value or location on screen; why = the reason.
  - Eyes-closed test: a listener who cannot see the screen must be able to follow every step.
  - Locate by neighbours plus a visual cue: "underneath the Firefox icon, white background", "to the right of the Reset button", "between View and Format".
  - Address precisely: sheet cell or range (D108, D2:D107), code line number, notebook cell number.
  - Say the cursor path, then the click and its purpose: "moving my cursor to X ... clicking it to Y".
  - A value comes with its reason: "drag to about 1.45x so that the dogs run at a realistic speed".
  - Code: name the block you type or read and the line you are on; do not dictate characters.
  - Fill waits (loading, generating, exporting) with reasoning, never silence.
  - Banned as object references: here, this, that, "this menu", "this toolbar".
- **Live rules (Writer Handbook, changelog Dec 7 2026; re-read the changelog each run).** Length 15:00-59:59 including opening and epilogue (Max's house target 15-25 min). AutoQC blocks: 10 or more actions without a spoken Where (undisputable); 1 missing Why (2 or more: undisputable); silence of 15 s or more; more than 20% of clicks followed by another action within 1 s; more than 10 keyboard shortcuts (Cmd+C / Cmd+V do not count); typing over 25% of the recording (35% for coding) or over 45 s in a row; narration under 70% of actions with spoken What and Where. Also checked: pointer size and color, circling, full screen. No pasting of solution code (`golden/PASTE-RULES.md` on the mini: Cmd+C/V are exempt only from the shortcut count, not from the typing rules).

**8 submission fields and take gate**
- **8a take gate.** Before any AutoQC: `dawn-gate post <video.mp4|recording_TIMESTAMP.zip> [--script narration.md]` (heavy work runs on the mini over ssh; `--local` runs here). Proof = first line `dawn-gate post ✓ PASS (...)`. Any `✗ FIX` (blocking finding) means re-record; do not run AutoQC on that take.
- Fields: Expertise and judgment summary (1-2 sentences) + judgment calls 1-3; Metadata.rtf (Request = exact Goal, Topology, numbered Task Description); Deliverables.zip rows match the idea tables; video.mp4; recording_TIMESTAMP.zip untouched; Final Notes. Same gates as step 3-5 (`dawn-golden-check <field>`; `--goal` and `--idea` flags for cross-checks). Gemini-made inputs: tick AI-generated, Final Notes exactly "AI-generated before recording".

- **8b storage gate.** After the take gate: `dawn-storage check` must print PASS (a fresh recording or download must be on EVO or excluded as a live working file). Rerun at step 11 before Submit.

**9 AutoQC** (only after 8a PASS) — click "Run full AutoQC" once (Files & Recording, Narration). Check: `dawn-golden-check autoqc-files|autoqc-narration <result text>`. Blocking findings, current rules: 10 or more actions without a spoken Where and 2 or more missing Whys cannot be disputed (re-record); a single missing Why blocks but can be disputed in writing with a timestamp; silence of 15 s or more, quick clicks over 20%, typing limits and TaskRecorder older than 2.5.0 also block. Narration needs >= 70% of actions with spoken What and Where.

**10 manual, PII, confirmation** — manual checks, PII checks, Final Confirmation: `dawn-golden-check manual-checks|pii-checks|final-confirmation`. Nothing Mercor/Studio/Dawn visible or audible; generic user (/Users/recorder); no real names or account numbers.

**11 submit** — `dawn-storage check` must print PASS first. Max presses Submit for Review (separate approval). Status Routing -> Ready for Review -> In Review. Needs Edits: 3 task reviews max, read the reason, fix, resubmit. Ready for Delivery = done. Log the run to Notion (`notion-publish log dawn <file>`).

## Proof column
Gate proofs (first output line): 0/8b/11 `dawn-storage ...`, 7a `dawn-gate pre ...`, 7b `dawn-rehearse sync ...`, 8a `dawn-gate post ...`. `dawn-sync` does not record these yet (manual): paste each line into the Dawn Steps Skill proof of the submission row and the task's Agent notes (`Gate 7a/7b/8a: <line>`). Johto gates in code; here the gate is a rule: no step 1 before the step 0 storage PASS, no step 8 before 7a/7b PASS, no step 9 before 8a PASS, no submit before a storage PASS.

Skill proof = the first line of `dawn-golden-check`. Examples: `dawn-golden ✓ goal`, `dawn-golden ✗ G1 Goal must be 1-2 sentences (found 3)`. Items printed as `REVIEW` need the model's judgment against `golden.md`, they never fail the checker.

## Do not
- Do not write or rewrite Max's field text. Do not paste into Studio. Do not run Insightful in onboarding. Do not show Studio, the handbook, Slack or Metadata.rtf on camera. No generative AI in the video.

## Sync triggers (Notion auto-update, Max approved 2026-12-06)
Writer: mini `~/.agent-fleet/bin/dawn_sync.py` (idempotent, clone of `johto_chat_sync.py`). Pro CLI: `dawn-sync` (this folder `bin/`, linked in `~/.local/bin`, ssh to the mini). **Never overwrites a Step Value, never touches Approved / Typed in Studio Steps, never writes a Step Status.** It creates missing rows (task + Idea version with 19 Steps + Submission version with Steps 20-34), moves task Status forward only, sets version State/Result/Approved n/m, review counts (max of stored and counted from version Results), dates, AI pass / AI findings / Skill proof (golden), and prefills only EMPTY submission Values with file facts.

CLI: `dawn-sync [task_id|all] [--dry-run] [--json]` (snapshot), `task <id>`, `status <id> <studio_status>`, `recording <id> <dir>`, `golden <id> <version>` (checker runs on pro, results go to the writer). Domain, Main app and Supporting apps are read from the task properties, not Steps; their result is the "Task fields check" line in the task's Agent notes. `--dry-run` prints the planned Notion writes and writes nothing.

| Trigger | When | Path |
|---|---|---|
| (a) new task claimed | Studio shows a new owned Dawn task | uniclaw `johto_dawn.py` (called from `mercor-johto-watch`, no extra fetch) -> outbox `dawn_claimed` -> mini `mercor-johto-pull` -> `mercor-johto-notion-update dawn` -> writer. **Off until a Dawn world id is set** (env `DAWN_WORLD_ID` or `config.json` key `DAWN_WORLD_ID` in `~/.agent-fleet/state/mercor-johto/`; optional `DAWN_STATUS_MAP` {Studio raw status: Dawn status}). Manual claim: `dawn-sync task <id>`. |
| (d) Studio status change | raw Studio status of a Dawn task changes | same path, kind `dawn_status` (needs the world id and a status map; unmapped raw names are only logged). |
| (b) project switch / session end | Stop (deduped 600 s) and SessionEnd hook `dawn_stop_sync.py`; first prompt in a new cwd after a Dawn session (`dawn_prompt.py`) | session touched Dawn (known task id in `~/.claude/state/dawn_task_ids.json`, Dawn Notion page id, or a dawn-sync / dawn-golden-check / johto-dawn-approve command) -> detached `dawn-sync <id>`. Log `~/.claude/logs/dawn_sync_hooks.log`. Fail-open. |
| (c) Max says so | whole message "dawn sync" or "update dawn" (optional task id or `all`; not a question) | `dawn_prompt.py` runs `dawn-sync` and injects one result line. |
| (d2) new recording | Write/Edit/Bash creates `recording_*.zip` or `Deliverables.zip` in an existing folder (`dawn_recording_hook.py`, PostToolUse) | detached `dawn-sync recording <id> <dir>`: lists zip entries into empty Steps "Deliverables.zip rows", "video.mp4", "recording zip", Metadata.rtf presence into Agent notes. |
Hooks live in `~/.claude/hooks/` (`dawn_hookutil.py` shared), registered in `~/.claude/settings.json` (UserPromptSubmit, Stop, SessionEnd, PostToolUse). Offline tests: mini `python3 ~/.agent-fleet/bin/test_dawn_sync.py`.

Not installed (Max decides): `dawn-recording-watch-macbook-only`, a launchd/loop job on the MacBook that polls the TaskRecorder output folder every few minutes and runs `dawn-sync recording <id> <dir>` for recordings made outside Claude (pro only, because the folder is on the MacBook; the mini cannot see it). No recurring job runs on pro otherwise.
