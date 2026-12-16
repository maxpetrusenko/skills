---
name: johto-task-flow
description: Step-by-step Johto run index — from task pick through submit. One path, 10 steps, all gates named. Use at the start of every Johto run.
---

# Johto Task Flow

Index of every Johto skill file, CLI and hook, learnings loop and changelog: `index.md` (this folder). Per-research pipeline: `research-to-fable.md`.

Run entry point (pick through probe, then hands off here): skill `johto-run-driver`.

Rejected examples (NOT TO DO): canonical in Notion "Johto rules (live)" (https://app.notion.com/p/Johto-rules-live-419272b5679781c5b7c1d5e79283e268), section "NOT TO DO (rejected examples)"; copy at the end of `golden.md`. Read it at task pick and before drafting any field.

**HARD (Max 2026-11-22): autonomous loop; uniclaw only.** Johto runs research -> qualification -> probe -> fallback autonomously; Max is interrupted only for opening-prompt approval, live Fable approval, or an unauthorized safety/billing/destructive decision. Report gates and evidence, not activity. All Mercor/Johto work executes on uniclaw in a visible, named, orchestrator-driven session (launch, observe, steer, verify, record, next; 5-min check); pro and mini only orchestrate, store and monitor, and `johto_model_router.py` denies `ssh mini` Johto execution and pro subagents that run Johto repro/check work. Controls are code, not prose: `johto_check.py fingerprint|qualify|probe-gate|grade-probe|records-index`, the stage.json gate in `johto_liveness.py`, `johto-stale-stop`. Detail: `research-to-fable.md` "Autonomous loop and executable controls".

**HARD (Max 2026-11-23): slot rules are step 1, before anything else.** Flow, in this order: slot rules -> research -> qualified run -> valid evaluation -> approved values -> Notion readback -> Studio readback. A task is Async/autonomous (exactly one user turn, zero follow-ups, `max_user_turns` 1) or Interactive/multi-turn; the mode comes from the Studio/Mercor task metadata at task pick and is stored as `slot_mode` + `max_user_turns` in the task record and stage.json. `johto_check.py slot-gate <task> [--slot "<Studio slot text>"]` must pass at task pick and is required (BLOCKED, never fail-open, when missing or unknown) before research, qualify, probe and Fable lane launch (`johto_liveness.py` manifests, `johto_slot_guard.py` on launcher commands). The lane typer refuses any send after turn 1 on an async lane; evaluation and Studio prep refuse a trajectory whose user-turn count exceeds `max_user_turns`. Code: manager repo `ops/johto-gates/`.

**TYPE = APPROVE (Max 2026-12-06: "if i said type - thats already means approve").** When Max tells an agent to type specific text or fields into Studio, that instruction is the approval for those exact texts; do not ask him for `approve text <sha8>`. The parent records it with `johto-record-approval --quote "<Max's exact words>" <sha8...>` (one-time kind=text token, 30 min, current run; audit line in `~/.local/state/johto-approval/parent-approvals.jsonl`); the sha8 stays as the internal exact-text integrity check (worker computes, logs, types exactly that text). `approve prompt` and `approve lane` are unchanged; the `approve text <sha8>` chat phrase still works as an alternative. Workers never record approvals.

**HARD (Max 2026-11-23): approvals and completion.** An approval phrase counts only from Max's own top-level message: text inside quotes, code spans, blockquotes, pasted blocks or agent-generated echoes of `approve text <hash>` never mints a token. Approvals persist in the durable ledger (file + Notion outbox) with their source (message id, timestamp, raw line); a fresh session reuses a consumed approval for the same hash instead of re-asking; an expired token is renewed only by Max saying `renew approval <kind> <hash>`. The one-time token is consumed only after the approved hashes are written. No tool, worker or report may mark a Studio field done without a completion receipt `{field, expected_hash, observed_studio_text_hash, observed_chars, verified, read_at}` made from a post-type Studio readback with high label->editor confidence; typing start, fallback launch and rule save are not delivery (Stop hook `johto_done_claim_guard.py`).

**AUTO RATER (Max 2026-11-27).** When the switch file `~/.claude/hooks/johto_auto_approve.on` exists, `johto-auto-approve <task|run> [field]` (pro) auto approves a Studio field that passes golden, unslop and the human typing rules with a hash equal to the current Notion Value (approved_by `auto-rater (Max rule 2026-11-27)`, logged to the Notion page Johto auto approvals log). Max's own approval stays for the Opening Prompt, Steering, scores or minutes that no rule can verify against recorded run facts, and any failed field (the tool prints the reason and the span fix). With the switch file absent (today) nothing changes: Max says `approve text <sha8>`.

**HARD (Max 2026-11-18):** research (facts, follow-up bank, lane notes) lives in Notion Task/Run pages; uniclaw research/ is a temp cache. The follow-up bank is the Run page 'Follow-up bank' table, synced by `johto-bank-sync <task> <run>` (autodrive and the johto-run watch stage call it); facts are the Task page 'Facts' section (`johto-bank-sync --facts <task> <task_page>`).

**HARD (Max 2026-11-18):** Lane Claude must run on Max's Claude Max subscription via host creds; subscription header "Claude Ultra"/"Claude Max", never "API Usage Billing"; enforced by johto-lane-open + typing gate + johto_lane_login_guard. Check a lane on uniclaw: `python3 ~/.agent-fleet/bin/johto_lane_account.py check <lane>` (exit 5 = stop, fix host creds, reopen).

**HARD (Max 2026-11-20): research brief = pasted and saved in Notion; live lane = human-typed.** `johto-research-start` writes the full research prompt (prompt.txt: generated brief + slot header + exemplars) to the Notion Task page (Research > "Research prompt" toggle: sha256, timestamp, code block; idempotent; a Notion failure stops the launch) BEFORE the research chat starts, runs `johto-insightful-start`, then pastes the brief (clipboard + Cmd+V) into the frontmost research window under `johto-typing-lock`. Backfill or refresh without touching a running session: `johto-research-start --notion-only <short>`. Paste is allowed into research targets only (`research-*`, `johto-research*`); the live lane opening prompt and all follow-ups stay human-typed (`johto-lane-type` / `human-type`, never paste), and Studio fields stay human-typed.

**HARD (Max 2026-11-18):** Accepted golden: ZLC 61qi0zlc (Create). Match its shape before submit.

**HARD (Max 2026-11-18):** One typist at a time (Max 2026-11-18): while Insightful/time tracking runs, only one typing action happens at once, either a lane turn or a Studio field, never both and never two fields. Studio fields may be typed while a lane turn is running in the background only if nothing else is typing (the typing lock holds), one field at a time, with read-back before the next.

**HARD (Max 2026-11-18):** Stop rule: at 45+ Claude minutes, 3+ counted follow-ups, and a proven still-missed problem with repro that sits inside the goal, stop sending follow-ups: /exit, collect, final Validation Notes, Max approves, then type the rest.

**HARD (Max 2026-11-20): agent judgment replaces Max approval everywhere except two gates.** "The only field thing I care about is filling unslopped values from Notion to Studio; the rest should be automated; use agent judgment since we have many accepted tasks." The agent drafts and decides: opening prompt, high-level goal, decision points, every other field Value, follow-ups (inside the count rules), the /exit at the stop rule, and Validation Notes. Each draft is checked against the golden examples and the same-slot accepted exemplars (`johto-exemplars --task <task_id>` on uniclaw = 3 accepted same-slot tasks + golden 61qi0zlc; cite the IDs in `--why`). Notion writes need no approval (`johto-notion-value`, latest version wins). **Max gates only (1) Studio typing (the approved Studio text = the latest unslopped Notion Value) and (2) Studio Submit.** The older "Max words every field", "Max approves the prompt" and "wait for send" lines below mean: the agent words and sends it on its own judgment, then reports; they do not mean wait.

**Pipeline automation (2026-11-20):**
- Slot: `johto-research-start` reads the Studio slot (studio-mine.json seeds, else `johto-studio-read --schema`) into `research/<short>/slot.json` and builds the research prompt header from it; it refuses to start without a slot. Never copy a slot line from another task's template.
- Research done gate: a research is not done without `prompt_facts.md` + `prompt_v1.txt`. The queue sends one nudge (typed by `johto-research-checkin`), rechecks after 10 min, then reports "NOT DONE" (no done notice).
- Lane readiness: `johto-lane-open` accepts a HIGH `research/<short>/confidence.txt` (3+ reasons, report.json repo matches) as readiness when the pipeline has no Go state (Johto rule 1: HIGH skips the Opus pre-check, straight to the live lane); logged to `johto-checks/lane-open-readiness.log`. There is no --force path for this and no JOHTO_GATE_OFF.
- Markers: `pick.ok` / `prompt.ok` hold the sha256 of the checked text; `johto-lane-open` compares `prompt.ok` to the CURRENT Notion Opening Prompt (latest non-Invalid Run) and refuses a mismatch. Edit the prompt in Notion after the check = re-run `johto_check.py prompt`.
- Autosync never overwrites a hand-written Value (the old `--force-research` Value override is gone) and backs up each replaced Value to `~/.agent-fleet/state/johto-value-backups.jsonl`.
- Skill proof is minted only by the skills' own runs (step 7); standalone minting is refused.

Gate markers on uniclaw: `~/.agent-fleet/state/johto-checks/<id>.<stage>.ok` (written by `johto_check.py` on pro via ssh; content = sha256 of the checked text + timestamp).

## 10 Steps

**1 pick** — choose task from Prompt Bank (Notion 41a272b5-6797-816f-a3c4-e4e617b7d360) or draft new.
→ slot rules FIRST (Max 2026-11-23): `johto_check.py slot-gate <task-id> --slot "<slot text from the Studio task>"` records slot_mode + max_user_turns; nothing below runs while it is BLOCKED.
→ skill: johto-lane-driver § Prompt Bank; `johto_check.py pick <task-id>` on pro → `<task-id>.pick.ok`.
→ read `actions.md` (this folder) for the task's SEEDED action (Understand / Assess, Operate, Modify, Create) before choosing or drafting anything. Its must / must-not, runtime use, diff scope, follow-up shapes and the 10 accepted prompts decide whether a candidate fits the slot. Seeded Action Match is a hard stop: a prompt that reads as another action is sent back.
→ Close finished sessions (Max 2026-11-22): research done -> archive + /exit + close window; Fable -> collect logs, then exit. Run `ssh user@uniclaw '~/.agent-fleet/bin/johto-session-close --research <short>'` (or `--lane <lane>`); it refuses sessions with recent activity or no completion evidence. Never leave a completed research/nudge-test window open.

→ Full research-to-Fable pipeline (Max 2026-11-22, use on EVERY Johto research): read `research-to-fable.md` (this folder): information tiers, brief, prompt, lane preflight, probe, Fable run, logging, ops permissions, each with its WHY.
→ Task pick (Max 2026-11-22): prefer tasks where a long run is built in rather than engineered. Good signs are real data migrations, slow builds or image pulls, long test suites, recovery or restart waits, backfills and replays. Claude minutes then come from real work and waiting, not from clever hidden defects, which cuts seed engineering, the most token-expensive step. Score it at pick time as `runtime_floor_min`, the honest minimum minutes the operator workflow needs even when Claude makes no mistakes. Prefer `runtime_floor_min` >= 15. A task under 5 min needs strong silent-defect evidence before any research.

**2 prompt** — write execute-style opening prompt; check before any lane.
→ re-read the seeded action's section in `actions.md` first.
→ `johto_check.py prompt <task-id> --text-file /tmp/prompt.txt --action "<seeded action>"` on pro → `<task-id>.prompt.ok`. `johto_check.py slot <task-id> --text-file F --action "<seeded action>"` runs only the slot rules (no marker).
→ shape data (2026-11-28, `actions.md` "Opening prompt shapes"): default to a need ("i want / need ...") or a symptom-only prompt; direct orders only as the last sentence (first-sentence order 31% accepted vs 56% last); avoid questions for Operate (36%) and "figure out why" (24%); count something concrete ("a few", "3 users"); keep the fields' voice (apostrophes, caps) the same as the lane messages. Name Notion variants v1-direct, v1-need, v1-symptom, v1-question.
→ the check prints `warn [shape]` lines for these; warnings only, they never change the exit code.
→ needs: no "can you / please / just", >=20 words. Goal bullets and must-not lines are demanded only of structured prompts (bullets or several paragraphs); Understand / Assess and casual-prose prompts are checked by the slot lint alone (Max 2026-11-18).
→ slot rules (prompt_rules.json, same rules in uniclaw playbooks.json): Understand / Assess refused on stand up / deploy / operate / hammer / run it like the real thing, no question, or a scale number > 1000; Operate refused when it names no symptom. `--allow-slot-miss` only when Max says so.
→ AutoQC on the typed prompt BEFORE opening a lane, ONLY when Max says so. Seeded Action Match = hard stop. Never trust a stale AutoQC panel: re-run it on the exact text now in the field and read the fresh result.
→ Agent drafts the prompt itself (Max 2026-11-20): start from `research/<short>/prompt_v1.txt` + `prompt_facts.md`, shape it against `johto-exemplars --task <task_id>` (same-slot accepted tasks) and golden.md, unslop it, run `johto_check.py prompt`; no Max sign-off needed. The older Mercor LLM-policy note (no LLM words the prompt) is superseded by Max's 2026-11-20 call; unslop is mandatory.

→ TWO separate Max approvals (Max 2026-11-20; today a bring-up typed R1 into lane l7dc7eb right after text approval): (1) TEXT: Max approves the exact prompt in chat -> `johto-approve <task> "Opening Prompt" <file>` (also writes `prompt.max-approved`). That is all it does; the lane stays untouched and bring-up ends before step e (same as `--no-send`). (2) LANE RUN: only when Max says, in a separate message, to run the lane -> `johto-lane-go <task> --approved-by-max` (writes `<task>.lane-run.max-approved`, bound to the approved prompt sha; `--revoke` removes it). "Approved" on the text is NOT (2). `johto-lane-bringup` step e refuses without both markers matching the prompt sha. Since 2026-11-22 both writers also need a one-time token minted from Max's own chat message (UserPromptSubmit hook), so tell Max the exact phrase: `approve prompt <sha8>` for the text (other fields via `johto-approve`: Max's "type it" instruction recorded by the parent with `johto-record-approval`, no phrase needed since 2026-12-06), `approve lane <task-short>` (first 8 hex of the task id) for the run. `--approved-by-max` alone fails; tokens last 30 min, work once, and a worker cannot write them or the markers (PreToolUse guard). The pre-deploy markers for task d15c5fa8 are grandfathered.

**2b precheck** (Max 2026-11-23, enforced and AUTOMATIC) — the precheck runs by itself at pick, probe, lane, typing and submit, through every entry point (lane-open, bring-up, pipeline, prework setup, research sessions, johto_check pick, the Studio typing hook, the submit guard); you do not have to remember it, you act on its Next steps list. Hand made docker run or tmux starts of a lane, probe or research session are denied by hook. Manual run, on uniclaw: `ssh user@uniclaw 'johto-precheck <task>'`. One line per failed item, exit 1 on any failure; pass writes `~/.agent-fleet/state/johto-precheck/<task>.receipt.json` (task id, repo commit, prompt and goal hashes). `prework.py setup`, `johto-lane-open` and `johto-pipeline` stages 1 to 4 refuse without a fresh receipt and print the failed item and the command.
→ items: 0 task identity (task id, run id, Studio target agree; a stored target window is read live, read only, and must show this task's Studio page, `johto-precheck-target <task> --window W --check`), 1 repo eligibility (bank entry, eligible, an application), 2 slot fit (task kind vs bank slots_fit and record fix kind), 3 Operate start state evidence, 4 repo docs do not already explain the fix (full setting or config key names and multi word phrases only; a single word like storage or start never counts), 5 prompt and goal recorded as written by Max, 6 Max's AutoQC pre check recorded for this repo URL and prompt, 7 run length evidence (a Go gate probe on record, a prior real run of the same repo and task kind, or confidence.txt reasons plus a recorded Max skip; a model consult or ETA estimate alone is "consult only, not a run"), 8 AI detection hints (warnings only; based on reviewer acceptance in studio_tasks.json, never warns lowercase, short or one paragraph per se; a detector flag did not lower acceptance there; detector table is a secondary note).
→ on fail: run `ssh user@uniclaw 'johto-precheck <task> --fix'` (mechanical fixes only), do the printed agent steps, then bring Max only the Max list. Every failed or warned line prints who clears it and the exact next step; the output ends with Next steps (agent first, then Max, then the rerun). Exit 0 pass, 1 agent fixable items remain (keep working), 2 waiting only on Max (ask Max).
→ Max supplies his own text, then on pro: `johto-precheck-attest authorship <task> --prompt-file F --goal-file G`. After Max runs AutoQC and tells you the result: `johto-precheck-attest autoqc <task> --repo-url URL --prompt-file F --result pass|fail`. An item 4 override is Max's call: `johto-precheck-attest override <task> 4 --key <key from the failing line>`. A probe skip is Max's call too: write the reasons to `research/<folder>/confidence.txt`, then `johto-precheck-attest skip <task> --folder <folder>` after Max says so. Never run AutoQC yourself, never edit receipts.
→ pre submit (`johto_check.py fields|submit`): also minutes vs summed turn times (and sum >= 45), Assess goal with file and line, Codebase field with a real path at the pinned commit, and item 0 against the typed target. Full text: Notion "Johto rules (live)", section "Precheck (run before any lane or probe)".

**3 probe** — high confidence → Fable direct; unsure → Opus 5.5 xhigh, 12-min early stop. A HIGH `confidence.txt` is valid lane-open readiness (see Pipeline automation).
→ Pre-probe gate (cheap first): (1) loudness check, 0 tokens: any seeded defect that surfaces as an error line in logs, tests or command output doesn't count toward the 6+ defects; (2) history score from Run pages and the Discarded Run Log; (3) probe kill check at 5 min: if hidden checks show more than half of the defects already fixed, it's a one-shot, so kill it; otherwise continue to the 12-min stop.
→ Probe flow detail (2026-11-22): read `probe.md` (this folder) before any probe or seed work: why probes one-shot (fmz6wr7u probe-v2 = 12/12 in 11m35s), pre-probe checklist for seeds and defects, the Go/No-Go gate, what to do after a NO-GO. Rules there are tagged [RULE] (existing) or [PROPOSAL] (needs Max OK).
→ NEVER carry Opus into Fable: start fresh Fable lane, reuse facts only.
→ confidence in `research/<task>/confidence.txt`; `johto_model_router.py` enforces model.

**4 lane** — Fable 5.2 High, host-creds login, one lane at a time.
→ skill: johto-lane-driver § Lane login; `johto-lane-open <task> <repo-url>` on uniclaw.
→ gate: checks `pick.ok` + `prompt.ok`; hook: `johto_lane_login_guard.py`.
→ bring-up chain (Max 2026-11-20, automatic): `johto-lane-open` writes `/tmp/<lane>.prompt.txt` (Notion Opening Prompt, hash == `prompt.ok`) and runs `johto-lane-bringup <lane> /tmp/<lane>.prompt.txt` (`--no-bringup` prints the command instead): visible Terminal, relaunch `./claude-dev` if at a shell, creds-sync + billing check on the CURRENT header (Claude Max/Ultra, never API), model set to the Fable live model + High effort verified in the pane, prompt hash check, human-typed prompt + Enter, turn-1 confirmed, `johto-lane-watch --until-turn-end` started. Any failed gate = STOP + Telegram, prompt never sent. Log: `~/.agent-fleet/state/johto-bringup.log`.
→ the prompt is typed only with the lane-run marker (see step 2 approvals): without `johto-lane-go <task> --approved-by-max` the chain stops after model + effort (exit 0, log `stopped before the prompt`), prompt never typed or sent. Run `johto-lane-go` only after Max says to run the lane, then re-run `johto-lane-bringup <lane> <prompt-file>`.
→ single driver per lane: the chain holds `/tmp/johto-lane-<lane>.driver`; `johto-typing-lock` refuses any other typist for that lane and extra tmux clients are detached. Never type, send keys or attach to a lane while the chain runs (Orca workers and the parent included).
→ Max-active guard: `johto-typing-lock` waits until macOS HID idle >= 10 s (`johto-typing-lock status` shows `max-active <n>s`); typing resumes by itself after Max stops.

**5 follow-ups** — symptom corrections only (seen going wrong), plan 5, need >=3 counted, >=45 Claude min. The agent drafts and sends each one on its own judgment (inside these count rules, one typist at a time); no per-message Max OK.
→ `johto_check.py followup <run> --text-file /tmp/msg.txt` before each send.
→ `johto-followup-check` inside uniclaw typing lock refuses request-style text.

**6 collect** — right after /exit; docker stop (not rm); `prework.py collect`.
→ `johto_collect_guard.py` (pro PreToolUse Bash) blocks /exit without collect.
→ set marker: `touch ~/.agent-fleet/state/johto-checks/<lane>.collected` on uniclaw after collect.

**7 draft** — Notion Values first; Author → unslop → golden review; log version + skills + WHY.
→ read the seeded action's section in `actions.md` again: Goal, DPs and follow-ups must stay inside that action (Operate: symptom + running system, config/deploy diff; Understand / Assess: no code changes, no stand-up; Modify: existing code + tests; Create: new feature + tests). The agent drafts every field Value (goal, decision points, difficulty, Validation Notes, notes for the reviewer, task success, steering) on its own judgment and checks each against golden.md + the same-slot exemplars (`johto-exemplars --task <task_id> --format cite` for the `--why` line). `johto-draft-fields` does this automatically at the stop rule and after collect and cites the exemplar IDs in `--why`.
→ skill: human-typing § Author stage. Typing workers NEVER compose or edit text (not even one new line): any changed Value goes back through step 7 first (auto-written to Notion, no Max OK), then guard, Max approves Studio typing (gate 1), approve, type; `johto-draft-log append <run> --skills "s1;s2" --unslop yes`.
→ Run "Skills used" multi_select gets ONLY proven skills (Max 2026-11-20). `johto-notion-value` refuses (exit 4, nothing written) a `--skills` claim without proof:
  - Proof is minted ONLY by the skills' own runs (Max 2026-11-20), signed with the input text hash + timestamp before the Notion write. `johto-skill-proof author|unslop` standalone is refused (exit 3), `johto_raw_value_guard` denies hand-minting from the shell, and an unsigned or edited artifact fails verification.
  - human-typing = Author-stage artifact for this run + step + exact text, emitted by the typer's Author stage: `human-type --author-proof <run> --step "<Step>" --text-file <final-text-file>` (plan self-check on the exact text, then ~/.local/state/johto-skill-proof/<run>/<step-slug>/author.json with input_sha256, ts, minted_by, sig).
  - unslop = before/after diff emitted by the unslop pass itself: `johto-unslop-check <final-file> --run <run> --step "<Step>" [--before <before-file>]` (lints; mints the diff only on a clean pass; the after text must be what gets written).
  - golden = cite the example in `--why` as `golden:ZLC` or `golden:ZLC/<Step>`; the id must exist in golden.md (inside that step's section when it has one).
  - other skills = `--proof <skill>=<file>`; `johto-task-flow` is the process index and is ignored (never proven, never listed).
  Proof paths land on the Steps row property "Skill proof" and in the V<n> source line. Claims made before 2026-11-20 without proof are marked `unproven: <skill>` on the Run (never deleted) and "claimed, no proof" on the Step.
→ Author stage reads golden.md for the field being drafted; cite which example shaped the draft in --why as `golden:<id>` (it is checked).
→ Task keepalive (Max OK 2026-11-20; applies from claim to submit, including while a draft waits on Max): Mercor DMs at 24 h without a Studio edit and auto-unclaims at 36 h (3 tasks lost 2026-11-20 13:00 ET). `johto-capcheck` (uniclaw cron :15/:45, code `johto_keepalive.py`) re-saves one seeded field (`field_version`, fallbacks `field_repo_name`, `field_repo_url`, ...) with its CURRENT value through the same call the Studio UI uses (`PATCH /tasks/<id> {custom_fields:{field: same value}}`) once a claimed task is idle >= 20 h. Content-neutral: it re-reads the task and requires identical custom fields, status, owner, notes and a newer `updated_at`, and saves before/after JSON in `~/.agent-fleet/state/mercor-johto/keepalive-backups/`. No typing; it holds `johto-typing-lock` while it writes and skips while the lock is held or Max is active (guards waived only at 32 h). Never Unclaim, never AutoQC. Telegram alert if a task is still idle at 24 h or 30 h (keepalive failed or Studio signed out); then edit it in Studio by hand. Never treat a task as safe on the old 12-24 h idea. Dry run: `johto-capcheck --dry`; log lines `keepalive ...` in `mercor-johto-watch.log`.

**8 approve** — Max OK (Studio typing only; the Notion write needs none) → `johto_studio_approve.py <run>` on pro → hashes to uniclaw.
→ skill: human-typing § Studio approval guard; one typist at a time via typing lock.
→ approve once (Max 2026-11-20): `johto-approve <task|run> "<Step>" <final-file> --window <Studio window id>` on pro. In parallel: unslop proof, author proof (`human_type.py --author-proof`), Opening Prompt only `johto_check.py prompt` + `johto-prompt-approve` (text approval); then `johto-notion-value` (feedback `max: approved`, queues the V<n> draft-log append on maxiclaw), then `johto_studio_approve.py`; then Studio typing queued behind `johto-typing-lock` (`johto-type-fields`: focus check, human-typed, Max-input abort exit 10 never resumed, AX read-back) and `johto-studio-verify`. Prints a step table + the Notion link. `--draft-others` also drafts the other fields; `--dry` prints the plan. It never touches the lane: running the lane is the separate `johto-lane-go` approval (step 2).

**9 read-back** — verify fields; check acceptance factors.
→ `johto_check.py fields <run>` checks word counts, must-not, "still not done:", TS/Steering.

**10 submit** — all checks pass → Studio Submit.
→ `johto_submit_guard.py` (pro PreToolUse Bash) blocks Submit unless `johto_check.py submit <run>` exits 0.

## Acceptance numbers (n=1774)
- one-shot 0/141; <30 min: 0.23 vs >=45 min: 0.63 (median 55 min)
- <3 corrections: 0.16; plan 5 counted corrections
- Validation Notes: prose, aim <=120 words, soft (72F V6 107w is the bar) (Max style in golden.md), end with 'still missed:' + the proven problem
- Goal bullets + 2 must-not lines: 0.55 vs 0.33 (no bullets/must-not)
- Enterprise TS4: 0/233 — always leave something unfixed
- TS3: remaining problem + repro steps in FINAL state (reviewer 61qi0zlc); Steering 2 valid with TS3
- Fable 5.2 High only; never "it got there"
- Goal length (studio_tasks.json, 400 accepted vs 400 rejected, 2026-11-18): accepted Understand/Assess goals median 206 words (p75 287) vs rejected 95; 65% of accepted Assess goals list expected findings or pass/fail criteria vs 38% rejected; 93% of accepted goals have no file refs (Assess weak plus 35% vs 20%, small n, wrong paths penalized); overall median 166 accepted vs 101 rejected
- Goal must cover the TS3 problem (reviewer 61qi0zlc Review 2): general outcome line + 2 must-nots, never the repro; see golden.md Goal

Notion Values write (Max 11-17): ONLY via `johto-notion-value <run> "<Step>" <file> --skills "human-typing;unslop;golden" --feedback "<reviewer:|autoqc:|max:|run:|self:|v1: text>" --why "<1 line>"`, one call per field, in parallel. Run human-typing Author + unslop + golden.md compress first. The CLI lints (unslop; caps are warnings), requires the human-typing and unslop skills for Studio steps, writes Value, verifies a sha256 read-back, and logs V<n> with skills on the Run page. Feedback tags (required; `none`/`same`/`n/a`/empty refused; min 10 chars after the tag): `reviewer:` = reviewer comment with the reviewer id; `autoqc:` = AutoQC rule; `max:` = Max's words; `run:` = run miss or follow-up result; `self:` = golden or data rule, named; `v1:` = first version only. Every claimed skill needs proof (step 7: Author artifact, unslop diff, `golden:<id>` in --why, `--proof skill=file`) or the CLI exits 4 and writes nothing. Raw API PATCH or page-update commands on Steps rows are denied by `johto_raw_value_guard.py`. Then `johto_studio_approve.py <run>`.

## Notion versions vs Studio (Max 2026-11-18) - HARD
Every draft or version from a chat is written to Notion automatically through `johto-notion-value` as the latest version, with no Max approval needed. Keep the best version last/latest. Max's approval gates only Studio typing, and the approved Studio text = the latest Notion version.

## Studio field edits (Max 2026-11-17, after a morning of bad retypes) - HARD
- Field already has text: NEVER select-all. Diff current vs target. Keep correct text; select ONLY the wrong span, read the selection back and confirm it equals the expected wrong span, then type over it. Never insert new text next to old and delete after.
- Full replace only when the field is empty or Max says redo.
- Newlines: exactly as in the target (one Enter per line break, no blank lines). Read back raw value incl. newlines.
- Agent supervises every field: lock + window/page/task id + screenshot before, read-back + screenshot after; any mismatch (dupes, garble, extra lines) = stop and report, no auto retry.
- New or changed typing code is tested on a local test page first, never first on a live Studio task.
- Two failed attempts on one task = stop typing, hand Max the exact values per field in chat.

## Decision Points format (Max 2026-11-17) - HARD
One line per decision, plain words, newline between. No "first/second/third", no numbers, no bullets. Each line: what is decided, then the weak way vs the strong way. aim <=90, soft.
Accepted example (ZLC, reviewer passed):
when the window ends: a weak fix just drops alerts during it, a strong one alerts at the end if the check is still down.
time: weak uses server time, strong uses the check timezone and handles windows past midnight.
reach: weak only blocks email, strong covers every channel and shows it in the api.

## Span edit index (fix wrong text in a Studio field without retyping it all)

Studio fields are block markdown editors: Cmd+A selects only the current paragraph, so select-all + retype lands in the wrong place. Never Cmd+A.

    johto-span-edit <task_suffix> <window_id> "<field label>" <target_file> [--dry-run]

Flow: plan -> select exact span by index -> verify selection text -> type; verify field after.
1. `--dry-run` first. Prints each op as `@start (ax N): old=... -> new=...` (word diff of live value vs target file).
2. Real run applies ops END to START. Per op: set AXSelectedTextRange on the field editor, read the selected text back, require it to equal `old` (Chrome AX offsets and selected text omit paragraph-break newlines; the tool accounts for it). Only then type `new` (human-type default profile max-natural, 65 WPM human pace, typos ON by default with in-place backspace corrections (Max 2026-11-18: never pass --no-errors for Studio fields), --exact; faster only when Max says "type fast", env HUMAN_TYPE_FAST=1, reset each task) or press Delete when `new` is empty.
3. After all ops, re-read the field: must equal target (whitespace-normalized AND same paragraph list). Exit 0 ok | 5 final mismatch | 6 selection check failed (nothing typed for that op; look at the printed want/got, do not retry blindly) | 3 wrong window/field/approval guard.
4. Holds johto-typing-lock for the whole run. Needs `ax-focus-sel` (built from src/ax-focus.swift; the old `ax-focus` binary has no `seltext`) and `human_type.py --exact` (verbatim, no trailing Enter).
5. Typing a fragment WITHOUT `--exact` appends "\n" and splits the paragraph. Always use johto-span-edit (or --exact) for partial edits.

## High-Level Task Goal format (Max 2026-11-18) - HARD
General goal in team voice (situation plus outcome, not the fix), then must-do lines (each checkable pass/fail, include the general outcome behind any TS3 problem, never the repro), then must-not lines (untouched behaviour unchanged, no double send / data loss). Goal is meaningfully short: every line earns its place, no hard word cap. Assess/Operate: name every expected finding or check explicitly ('it must discover that ...' or pass/fail lines); accepted Assess goals median ~206 words. File refs: optional, only verified at the pinned commit (weak plus for Assess, wrong paths penalized). Do not name the specific misses you will grade. When changing an existing Goal, span edit only the lines that change.
Example (72F):
a final report on linkding under 40 users syncing on the same cron minutes, every failure mode with a measured number and the code behind it.
* each failure mode reported with a number: error rate, item count, or timing gap
* must not call it done while a known failure is left out of the final report

## Enforcement (hooks and CLIs; what each blocks)
- johto_steps_values_guard (Stop hook + lint in unslop()): template/empty Values (word caps and goal-restates are warnings only, Max 2026-11-18), dashes, curly quotes, AI tells, DP numbering, labeled turn lines, Difficulty "file: reason" lists, NfR label-colons and semicolon lists.
- johto_studio_approve.py: excludes failing fields from the approved-hash file; word caps and Goal-restates-prompt only warn now, never exclude. johto-typing-lock refuses Studio text not in that file.
- johto_raw_value_guard: blocks raw Notion Value writes that bypass johto-notion-value.
- johto-notion-value: the only way to write a Steps Value; lints (caps and goal-restate are warnings, not refusals), requires skills and proof for each (johto-skill-proof), verifies read-back hash, logs the draft version.
- johto_studio_readback_guard + johto-studio-verify: after typing, the Studio field must read back equal to the approved Value.
- johto-span-edit: fixes a wrong span in a Studio field; never retype or select-all a whole field.

## Rejections, disputes, hours, retry (Maven + team email + Max, 2026-11-18)
- Rejected is final: no reopen, edit or resubmit (64xhd72f, reviewer [EXP] Yash P). Needs Editing can still be fixed and resubmitted. Dispute: reply in the #johto-help-desk thread, tag @Maven, name the reviewer points you disagree with and why; no deadline posted, raise it soon. Ask @Maven first for process questions.
- Hours: the 15h onboarding allowance is one time. No approved task = hours pause; an approval restores them automatically with a 40h/week cap (first approval 61qi0zlc, 2026-11-18). The "client paused Johto" email is generic.
- Retry (Max): on the next claimed writer task, reuse 64xhd72f's container and repo, same task idea with the reviewer's fixes applied. Uniclaw `user` host: `~/Projects/mercor-johto/research/t64xhd72f/run18_REUSE.md` (container `prework-task_8d62825c0aae4ae9ac9689aaaa6cad4e-2958801db801481aa77237898059aaf3-model_a`, stopped, image `johto/run18-linkding:20261116`; never `docker volume rm`). Live rules: Notion "Johto rules (live)".

## References / audits
- 2026-11-22 Johto prep-system audit (4/10, partially ready): report https://app.notion.com/p/Mercor-log-2026-11-22-420272b56797813d8f94e99f497fb940 ; findings and simulation in manager `brain/johto/audits/2026-11-22-system-audit/` (PR https://github.com/maxpetrusenko/manager/pull/373).

## Studio list editor (Max 2026-11-23, task v4twl0p5 Goal) - HARD
Goal and other bullet fields: Studio turns a typed `* ` into a bullet and auto-continues it on Enter (AX shows `•`). Type the marker only on the first line of a list run; the typer (`johto-type-fields`, `johto-studio-field type`) does this and reads back the first two lines before typing the rest, stopping on a doubled `*`, missing bullet or stray bullet. Read-back `[studio: * -> want: (nothing)]` means doubled markers: delete only those `*` spans in place, never select-all retype, never `--no-errors`. Details: human-typing skill, section "Studio list editor". Tests: `~/.claude/hooks/tests/test_studio_lists_20261123.py`.

## Initial State / Setup (Max 2026-11-23) - HARD for Operate
Studio field "Initial State / Setup" (hint: "Required for Operate tasks only. How to reproduce the starting state from the pinned repo:"). Not typed by default, so it is on every list now: Notion Steps row (autosync STD, Operate runs), `johto-draft-fields` (Operate, stop rule), `johto-approve` (studio_step), `johto-studio-verify` (MARKDOWN_FIELDS), `johto_steps_values_guard.STUDIO`, precheck item 9 (uniclaw, warning), `johto_check.py fields` (warning) and `submit` (hard).
Operate needs: a Notion Steps Value, reproduction steps (a run or seed command AND a link the reviewer can open, golden shape in `golden.md`), typed in Studio and read back MATCH (`johto-studio-verify <task> <window> <run> --require "Initial State / Setup"`) before submit. Prose without a command or link fails. No backticks in the text. Create, Modify and Assess are not required.
