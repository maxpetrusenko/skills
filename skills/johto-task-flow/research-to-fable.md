# Research to Fable: one workflow for every Johto research (Max 2026-11-22)

Extends SKILL.md steps 1 to 4 and probe.md. It replaces nothing. Use it on EVERY Johto research so a task moves to the Fable run with the same steps each time. Each step has a WHY line.

## 1. Information tiers (core rule)

Two tiers, never mixed.

- Research models get the FULL picture: the Studio slot, the live rules, golden exemplars (`johto-exemplars --task <id>`), the defect kinds wanted (step 2), the leak-check duty, and the per-repo NOTES headings (step 7). Default: Sonnet 5.5 high. Hard kinds: add an Opus 5.5 xhigh pass.
- The Opus probe and the Fable lane get ONLY the opening prompt plus symptom-only follow-ups. No tips, no file names, and no seed, worker, checker or research files readable in the lane.

WHY: the probe exists to predict Fable, so it must see what Fable sees. Any tip turns a hard task into a one-shot. A/B 2026-11-22 (immich): Opus xhigh found 2 hard clean defects, Sonnet 0 to 1 and with wrong labels. Use the stronger model for the hard kinds, never for the lane.

## 2. Research brief

- 2 to 3 repos per research, pinned commit URL each.
- Policy gate BEFORE a repo is added: `python3 ~/.claude/hooks/johto_check.py policy <owner/repo>` scans AGENTS.md, CLAUDE.md, CONTRIBUTING.md and README.md for AI-contribution bans (exit 1 = drop the repo) and disclosure rules (WARN). WHY: the uptime-kuma AGENTS.md ban was found only after a probe (2026-11-22). A network failure prints UNVERIFIED: read the files by hand.
- 6+ verified defects per repo, each with file:line, a repro command and a test command.
- At least 3 of them hard kinds: (a) exists only after a real event (restart, clear, new item), (b) silent missing rows or data, no error line, (c) multi-path, 3+ code paths, (d) not checkable by reading the code.
- Leak check: search GitHub issues and PRs for each defect. A defect already reported or fixed upstream is leaked and does not count.
- Done gate: `prompt_facts.md` + `prompt_v1.txt` in `research/<short>/`. No Max-voice goal, DP or success text (LLM policy).

WHY: loud defects (error lines, failing tests) get fixed in minutes; the hard kinds are what keep a run past 45 min. Unverified or leaked defects waste a lane and a logged run.

## 3. Prompt

- Describe the operator pain at symptom level. Do NOT name the event-gated defects (restart, clear, new item); keep them for follow-ups.
- Example: v1 named "clear heartbeats" and "after a restart"; the final version dropped both. Naming them hands the model the fix.
- Run `johto_check.py slot` and `johto_check.py prompt`, then unslop, then Max's TEXT approval (`johto-approve`, step 2 of SKILL.md).

WHY: the opening prompt is locked in Studio once typed. Whatever it names, the model will check first.

## 4. Lane preflight

- One prework lane fits the uniclaw Docker VM (6.2 GB). Check who else holds lanes before starting.
- Ports free; disk free; networks per `~/Desktop/Projects/manager/brain/johto/prework-lane-map.md`.
- Seed from host scripts (the `seed/` dir). Push or traffic senders run outside the lane. No readable pid.
- Seed artifacts live outside the lane or are cleaned before the prompt. The 11-22 probe left `/tmp/.s` and `/tmp/.upstream` in the lane: a hint risk.
- Traffic starts after the prompt Enter, never at seed time (probe.md section 2).

WHY: a lane that cannot start, or that carries seed traces, ruins the probe and the Fable run alike.

## 5. Probe

- Opus 5.5 xhigh, human-typed opening prompt, nothing else in the lane.
- 5-min check: more than half the defects fixed means a one-shot, kill it. Hard stop at 12 min.
- Grade the hidden checks AT the stop, then read the transcript for hint reading (did it open any seed or checker file, any leftover artifact).
- Go/No-Go per probe.md section 3. NO-GO follows probe.md section 4.

WHY: "still executing" is not a verdict; the hidden-check grade is (probe-v2 was 12/12 at the 12-min stop). The transcript shows whether the result came from the task or from a leak.

## 6. Fable run

- Fresh clean lane, same seed, never an Opus session carried over.
- Max's separate LANE-RUN approval (`johto-lane-go <task> --approved-by-max`), then the human-typed prompt.
- Follow-ups only from verified symptoms (johto-lane-driver rule 9), typed one at a time, no tips.
- Target 45+ min Claude time and 3+ counted follow-ups; stop rule in SKILL.md.

WHY: the logged run is the only one that counts and the budget is one. Fable must meet the task exactly as the probe did.

## 7. Logging

- Write to the Notion Task page after every step (facts, brief, probe digest, lane notes).
- Keep reusable defects under per-repo NOTES headings (repo, commit, defect, kind, file:line, repro, leak-check result) so any later task on that repo can reuse them.
- Rejected or discarded tasks: reuse through the Notion "Johto Rejected Index" (https://app.notion.com/p/420272b56797818982baf12d4de4f177).

WHY: seed engineering is the most token-expensive step; defects verified once should be paid for once.

## Stage manifest and visible-execution gate (Max 2026-11-22)

Visibility is declared per stage, not global. Each stage writes `research/<folder>/stage.json` on uniclaw (JSON; task_id has no leading t: folder `t5yy98c8b` is task_id `5yy98c8b`):

```
{"task_id":"5yy98c8b","stage":"opus_probe","host":"uniclaw","execution":"headed","visible_required":true,
 "input_method":"human_typing","verify_submission":"readback","verify_liveness":"process_and_activity",
 "on_failure":"block_and_alert","session":"probe-tandoor","window_id":"101","model":"Opus 5.5"}
```
- stage: research | opus_probe | fable_lane | seed | lane_bringup | other. input_method: human_typing | paste | none. execution: headed | headless.
- visible_required=true needs execution=headed, session, window_id, model, verify_submission=readback, verify_liveness=process_and_activity.
- Defaults (2026-11-22, Max, supersedes the headless Haiku/Sonnet exemption): on host uniclaw research, opus_probe and fable_lane are visible_required=true with no override; execution=headless on uniclaw is rejected; host must be uniclaw for every stage (mini/pro = rejected). No manifest: research, opus_probe and fable_lane = BLOCKED (fail closed). Extra fields: prompt_file (text whose landing is proven from the session log), transcript_glob. opus_probe also needs probe_kind (scored|diagnostic); scored needs qualify_sha256, approved_prompt_sha256 == probe_prompt_sha256 and hidden_check_mounts [].
- Gate: `python3 ~/.agent-fleet/bin/johto_liveness.py gate research/<folder>/stage.json --stage <stage> --raise --status-file research/<folder>/STATUS.md`. It raises the Terminal window by id and never types into whichever app is frontmost (Orca in front = BLOCKED). It checks the window exists and is visible, the tmux session exists, a claude process runs in it, the model shows in the pane header, a live pid exists, the observed hostname is uniclaw, the prompt text is in the session log (prompt-landed proof) and the last activity is under 5 min old (else STALLED, reported BLOCKED). Exit 0 = RUNNING, exit 3 = BLOCKED.
- Typing: type, then read back (`typed_readback` before Return; `submit_readback` after: input box empty and the text in the session jsonl or pane). `submission_state` is SUBMITTED only with a clean typer exit, the right window in front and a readback match; otherwise BLOCKED.
- STATUS.md: `STATE: RUNNING|SUBMITTED` needs pid, session, window_id, model, last_activity, evidence. `johto_check.py visible <task> --text-file STATUS.md --manifest-file stage.json` refuses the claim without them. Keepalive (x + Backspace) is never progress and never makes a window look busy.

WHY: a Terminal window and a tmux session can exist with no claude inside, with claude exited, stalled, or with the paste landed in Orca or Chrome (11-22). Existence is not liveness; readback is the only receipt.

## Autonomous loop and executable controls (Max 2026-11-22)

Max (2026-11-22): "Johto moves from manual candidate picking to an autonomous research -> qualification -> probe -> fallback loop." The orchestrator decides; it interrupts Max only for opening-prompt approval, live Fable approval, or an unauthorized safety/billing/destructive decision. It reports gates and evidence, not activity.

1. Research (uniclaw, visible, one named session per repo `research-<short>`): write a defect record per defect to `brain/johto/records/<repo>__<fingerprint>.json` (schema `brain/johto/record.schema.json`). Run `python3 ~/.claude/hooks/johto_check.py fingerprint <record>` first: it refuses a defect whose repo + root-cause file/behavior matches an existing record, hardest for a rejected one (tandoor D1-D3: solved by Opus in 12 min, reading-only) and for a repo rejected as a whole (AI policy: healthchecks, listmonk, uptime-kuma, shlink).
2. Qualification: `johto_check.py qualify "<slot>" <repo[:ID,ID]>`. PASS needs: 6+ defects (a defect with no hard kind counts 0.5), each check FAIL on the broken tree and PASS on the reference fix with evidence files present, distinct root causes, 3+ defects with a non-reading kind (event-dependent, multi-process, silent-failure, concurrency, time/TTL), slot compatible; repo ai_policy is a label only (Max 2026-11-23: non-clean prints a warning and lands in reviewer_notes for Notes for the Reviewer, never blocks), public issue/PR search done (partial/pending fails). PASS writes a receipt (`brain/johto/qualify/<sha>.json`) and prints `qualify_sha256`; records become probe-ready. No PASS = no probe.
3. Probe: stage.json (stage opus_probe, probe_kind scored) carries qualify_sha256, approved_prompt_sha256 = probe_prompt_sha256 (sha of the whitespace-normalised approved opening prompt: `johto_check.py prompt-sha <file>`), hidden_check_mounts []. `johto_check.py probe-gate stage.json [--lane-dir DIR] [--prompt-file F]` and the liveness gate block otherwise (also: records changed since qualify, hidden-check files inside the lane). A detailed probe is allowed as probe_kind diagnostic and is never scored.
4. Grade and fall back: `johto_check.py grade-probe <repo[:IDs]> check-stop.txt --slot "<slot>" --stage-json stage.json --duration N --transcript F`. Fewer than 3 remaining failures (or all fixed) = NO-GO: probe_history written, records `rejected-for-slot`, the next best probe-ready set is printed (rank: qualified, most non-reading hard kinds, fewest live exposures) and the loop continues with it without asking Max. No next set = continue research. 3+ remaining = GO, records `fable-ready`; the live Fable lane still needs Max's approval.
5. Index: `johto_check.py records-index` rebuilds `brain/johto/candidates.md` (generated; hand notes live in `candidates-notes.md`).

Drive loop on uniclaw (all Mercor/Johto work, no exceptions, no mini execution): launch (write `research/prompts/<short>.txt` and `research/<short>/stage.json` over the allowed ssh heredoc form, then `johto-research-start task_<32hex> <short>`) -> observe (`johto_liveness.py gate`, pane capture) -> steer (the lane typer into research/probe sessions only, tmux Enter) -> verify (gate, readback, hidden checks) -> record (records, STATUS.md) -> next. Check every 5 min. Stale probe or container: `ssh user@uniclaw '~/.agent-fleet/bin/johto-stale-stop --session|--container NAME --task T'`: confirms a johto probe owned by us and idle 30+ min (or past stop time), archives pane/transcript/diff or logs/inspect to `research/<task>/archive/`, then SIGTERM / `docker stop -t 30`; refuses r8v2a-*, ctfd-repro-*, cal2, Fable lanes, research-* sessions, auto-remove containers whose outputs are not preserved, and anything unrecognised.

WHY: manual picking burned probe cycles on defects Opus solves by reading (tandoor D1-D3), on repos that ban AI contributions (found after a probe), and on probes graded with a different prompt than Fable gets. Each rule is now a refusal in code, with tests in `hooks/tests/test_johto_records_20261122.py`, `test_johto_host_rule_20261122.py`, `test_johto_stale_stop_20261122.py`.

## 8. Ops permissions

- Visible-research launch ops (Max 2026-11-22): the same allowlist now also covers an ssh heredoc write of only `research/prompts/<short>.txt` and `research/<short>/stage.json`, `johto-research-start|queue|checkin`, `johto-stale-stop`, `install-visible.sh`, the lane typer into research/probe sessions and tmux Enter into research-* sessions; raw kill, rm and docker stop/rm stay denied.
- The hook allowlist `~/.claude/hooks/johto_ops_allow.py` covers research and probe ops (ssh wrapper, tmux, prework.py, docker stop/start/exec/cp on prework-task_*, scp of seed and probe files).
- Deletes need a DELETE-REASON line and Max's OK. No prune, no wildcard removal.

WHY: the parent may run these directly without opening a worker; anything outside the list goes to a worker or to Max.

## Where the brief template lives (checked 2026-11-22)

Template: `~/Projects/mercor-johto/research/prompts/b8d1.txt` on uniclaw (user `user`, 18 lines). `johto-research-start` fills the slot header and appends the same-slot exemplars. Tier-1 coverage is partial: it has slot, file:line facts and exemplars; it lacks the hard-kind list, 6+ per repo, leak check, event-gated defect rule and the per-repo NOTES headings. Not edited here (uniclaw hooks block it); update it from pro.
