# Johto index (skills, tools, hooks)

One line each: what, when, path. Keep this current: `~/.claude/hooks/tests/test_johto_skill_index.py` fails when a johto-task-flow/*.md file is not listed here. Start at SKILL.md (10 steps); every research follows research-to-fable.md.

## Skill files (pro, ~/.claude/skills)
- johto-task-flow/SKILL.md: the 10-step run index, all gates. Start of every Johto run. `~/.claude/skills/johto-task-flow/SKILL.md`
- johto-task-flow/research-to-fable.md: one research-to-Fable pipeline with WHY lines; every research. `~/.claude/skills/johto-task-flow/research-to-fable.md`
- johto-task-flow/probe.md: probe flow, pre-probe checklist, Go/No-Go, after a NO-GO; before any probe or seed work. `~/.claude/skills/johto-task-flow/probe.md`
- johto-task-flow/golden.md: accepted golden exemplar (ZLC) shape per field; before drafting any Value. `~/.claude/skills/johto-task-flow/golden.md`
- johto-task-flow/actions.md: seeded actions (Understand/Assess, Operate, Modify, Create), must/must-not, accepted prompts; at pick and prompt. `~/.claude/skills/johto-task-flow/actions.md`
- johto-task-flow/proposals-20261122.md: changes awaiting Max (uniclaw tool fixes, always-on rules, parked-lane guard); read before touching those. `~/.claude/skills/johto-task-flow/proposals-20261122.md`
- johto-task-flow/prompt_rules.json: slot lint rules used by johto_check.py (data, not prose). `~/.claude/skills/johto-task-flow/prompt_rules.json`
- johto-run-driver/SKILL.md: thin entry point, pick through probe, then hands off to task-flow and lane-driver; start or resume a run. `~/.claude/skills/johto-run-driver/SKILL.md`
- johto-lane-driver/SKILL.md: take over a live lane, minutes, corrections, collect; while a lane runs. `~/.claude/skills/johto-lane-driver/SKILL.md`
- human-typing/SKILL.md: Author, Enter, Verify for Studio fields and lane text, human keystrokes only. `~/.claude/skills/human-typing/SKILL.md`
- sign-in/SKILL.md: agent-driven sign-in (Studio, Google, Okta) when a page needs Max signed in. `~/.claude/skills/sign-in/SKILL.md`
- No other johto-* skill exists in ~/.claude/skills (checked 2026-11-22).

## CLI tools
Pro: only `johto_check.py` (hooks dir, below). The rest live on uniclaw at `/Users/user/.agent-fleet/bin/` (ssh user@uniclaw). Descriptions marked (name) are inferred from the name and SKILL.md, not read.
- Research: johto-research-start (brief, Notion save, paste), johto-research-queue / -watch / -checkin / -paste / -session / -container / -host (queue, nudge, container; name), johto-exemplars (same-slot accepted exemplars), johto-bank-sync (follow-up bank and facts to Notion), johto-repo-bank-sync, johto-confidence.
- Lane: johto-lane-open (open lane, gates), johto-lane-bringup (login check, model, human-typed prompt), johto-lane-type and johto-lane-send (human-typed text into a lane), johto-lane-watch, johto-lane-minutes, johto-lane-supervisor, johto-typing-lock (one typist), johto-followup-check (rejects request-style text), johto-billing-check, johto-creds-sync.
- Studio and Notion: johto-notion-value (the only Steps Value writer), johto-notion-autosync, johto-type-fields, johto-span-edit (fix a wrong span), johto-studio-read, johto-studio-approved, johto-form (name), johto-capcheck (keepalive), johto-task (name).
- Precheck (uniclaw, 2026-11-23): `johto-precheck <task>` (items 0 to 8, item 8 warns only; `--fix`, exit codes 0/1/2, Next steps list; `johto-precheck-target` checks and records the Studio target window; receipt, source `~/Projects/mercor-johto/tools/v20261123/`, fixtures `precheck-fixtures/run_fixtures.py`); pro `~/.local/bin/johto-precheck-attest authorship|autoqc|override`. Enforced by prework.py setup, johto-lane-open, johto-pipeline stages 1 to 4.
- Pipeline: johto-pipeline, johto-pipeline-reap, johto-chain, johto-autodrive, johto-autowire, johto-run, johto-wait-event, johto-fast, johto-drop, johto-drop-remote, johto-ask-watch, johto-insightful-start (names). Approval gate on PRO, `~/.local/bin/` (checked 2026-11-22, they exist; tests `test_johto_approve.py` there): johto-approve (Max's text approval + Studio field flow), johto-prompt-approve (prompt text marker), johto-lane-go (separate lane-run approval), johto-draft-fields, johto-notion-value, johto-studio-verify, johto-skill-proof, johto-unslop-check, johto-bank-sync, johto-run. `johto-draft-log` (V<n> draft-log append) is named in SKILL.md step 7 and was not listed on pro or uniclaw; unverified. The research check-in tool is `johto-research-checkin`.

## Hooks (pro, ~/.claude/hooks)
- johto_rules_inject.py: UserPromptSubmit; injects the Johto rules on every prompt and flags Johto mode. A rule meant to be always-on goes here.
- johto_check.py: `slot-gate` (slot hard gate, step 1, Max 2026-11-23; code in manager `ops/johto-gates/`), `pick|prompt|slot|followup|fields|submit|policy|visible` gates (`visible`: refuses a RUNNING/SUBMITTED STATUS.md claim without pid, session, model, last-activity, evidence), writes `.ok` markers (policy: repo AI-ban scan, no marker); rejects a t-prefixed Studio id.
- johto_start_guard.py: hand made lane/probe/research start deny patterns and the Studio typing check, called from johto_lane_login_guard.py (pro) and human_typing_guard.py (uniclaw). Tests: test_johto_start_guard_20261123.py.
- johto_precheck_fields.py: pre submit field checks called by johto_check.py fields and submit (minutes vs turn times, Assess goal file and line, Codebase paths, item 0 task identity). Tests: test_johto_precheck_fields_20261123.py.
- johto_hookutil.py: shared helpers; `exec_text()` drops echo/git/earshot/notion-publish text and heredoc data so word-match guards see only executing commands.
- johto_liveness.py: tested decision logic (landed, failure alerts, all research windows, progress vs tmux, restart audit) plus the stage-manifest visible gate (`gate research/<folder>/stage.json --stage S`: window id, tmux, claude process, model, stall, readback, STATUS evidence) for the uniclaw research tools; install state in the Changelog.
- johto_ops_allow.py: allowlist of research and probe ops the parent may run directly (2026-11-22: plus the visible-research launch ops, johto-stale-stop, install-visible.sh; tests test_johto_research_launch_20261122.py).
- uniclaw_visible_guard.py: no state change over hidden ssh to uniclaw.
- delete_reason_guard.py: deletes need Max's OK and a DELETE-REASON.
- johto_lane_text_guard.py: lint for prose typed into a lane (no "just", "can you", "please").
- johto_lane_login_guard.py, johto_lane_login_stop_guard.py: lane login must be host creds; no asking Max to log in.
- johto_submit_guard.py: blocks the Studio final send unless `johto_check.py submit` passes.
- johto_collect_guard.py: blocks /exit into a lane before collect.
- johto_typing_lock_guard.py: one typist at a time.
- johto_raw_value_guard.py, johto_steps_values_guard.py, johto_studio_approve.py, johto_studio_readback_guard.py, johto_draft_log_guard.py: Steps Value write, lint, approval and read-back.
- johto_model_router.py: model and host routing (Fable live, Opus probes).
- johto_records.py + johto_check.py `fingerprint|qualify|probe-gate|grade-probe|records-index|prompt-sha` (2026-11-22, Max): candidate records (brain/johto/records), dedup, qualification gate, probe parity, auto-fallback, generated candidates.md. Tests: test_johto_records_20261122.py.
- johto_stale_stop.py (uniclaw: ~/.agent-fleet/bin/johto-stale-stop): archive-then-graceful-stop for idle johto probes; refuses protected names. Tests: test_johto_stale_stop_20261122.py.
- johto_model_router.py: also denies Mercor/Johto execution off uniclaw (`ssh mini` Johto work, pro subagents with a Johto repro/check brief); Haiku/Sonnet subagents need no approval. Tests: test_johto_host_rule_20261122.py, test_johto_router.py.
- johto_headless_research_guard.py, johto_research_visible_inject.py, johto_notion_place_guard.py, johto_studio_profile1_guard.py, johto_stop_sync.py: visible research, Notion placement, Studio profile, Stop-time task log.
- parent_work_shadow.py: thin-parent token budget; applies johto_ops_allow.
- Account check (uniclaw): `python3 ~/.agent-fleet/bin/johto_lane_account.py check <lane>`.

## Learnings loop
Every new lesson goes to three places: (a) the matching sub-skill file in this folder, (b) a dated one-liner in the Changelog below, (c) the hook or rule if it must be enforced. johto_rules_inject.py injects rules on each prompt, so a rule meant to be always-on must also be added there; a skill file alone is read only when loaded.

## Changelog
- 2026-11-28 opening prompt shapes (Max: "great findings, update that into our skill please (hooks too)"): data from the other-writer ticket dataset (400 accepted vs 400 rejected, 686 Casual prose prompts) in `actions.md` "Opening prompt shapes (data 2026-11-28)", pointer in SKILL.md step 2, WARN-only `warn [shape]` lint in johto_check.py via `~/.claude/hooks/johto_prompt_shape.py`, tests `test_johto_prompt_shape_20261128.py`. Variant names v1-direct, v1-need, v1-symptom, v1-question.
- 2026-11-23 johto-precheck fourth pass (Max: "it has to be autotriggered for every johto task"): one shared gate function `ensure()` called by every start (prework copies, run_container, lane-open, bring-up, pipeline, research sessions, pick, typing hook, submit), hand made start deny hook on pro and uniclaw, fail closed, self expiring grandfather list, `johto-precheck audit`, coverage test test_entry_points.py.
- 2026-11-23 johto-precheck third pass (Max: "make sure gate gives, next steps or fixes"): who clears it plus exact next step on every line, Next steps list, `--fix`, exit codes 0/1/2, probe scope receipt, item 8 rebased on reviewer acceptance (studio_tasks.json).
- 2026-11-23 johto-precheck second pass: item 4 full key names only, item 7 run length evidence, item 8 AI detection hints (warnings, ledger), item 0 live page check and `<task>.target.json` written by johto-studio-verify.
- 2026-11-23 johto-precheck (Max: "build a precheck on uniclaw and save it in notion and skills"): items 0 to 6 on uniclaw, receipt gate in prework.py setup, johto-lane-open and johto-pipeline stages 1 to 4, three pre submit field checks, attest CLI on pro. Notion "Johto rules (live)" has the section.
- 2026-11-22 UNICLAW ONLY (Max, permanent): all Mercor/Johto work executes on uniclaw in a visible, named, orchestrator-driven session; pro and mini only orchestrate, store, monitor. Replaces "mini research may stay headless" and the headless Haiku/Sonnet exemption. Enforced by johto_model_router.py (ssh mini Johto execution, pro subagents with Johto repro briefs), johto_liveness.py (host must be uniclaw and observed as uniclaw, visible_required, pid, prompt-landed proof, activity < 5 min) and johto_headless_research_guard.py (no manifest exemption).
- 2026-11-22 AUTONOMOUS LOOP (Max: "Johto moves from manual candidate picking to an autonomous research -> qualification -> probe -> fallback loop"): records, dedup, qualify, probe parity, grade-probe fallback in johto_check.py/johto_records.py; Max is asked only for prompt approval, live Fable approval, or unauthorized safety/billing/destructive decisions; report gates and evidence, not activity. Rules 12-14 in johto_rules_inject.py. Seeds: tandoor D1-D3 rejected, H1-H8 new, ghostfolio A/B verified, shlink/healthchecks/listmonk/uptime-kuma rejected (AI policy).
- 2026-11-22 johto-stale-stop installed on uniclaw (~/.agent-fleet/bin, backup .bak-20261122-qual): used on the idle johto-probe container.
- 2026-11-22 visible gate on uniclaw: STAGED, not installed (a tandoor probe was running). Files in research/ab-visible-gate-20261122/ (johto_liveness.py, lanetype-visible.txt, researchpaste-visible.txt, install-visible.sh). Install after the probe ends: `ssh user@uniclaw 'bash ~/Projects/mercor-johto/research/ab-visible-gate-20261122/install-visible.sh'` (refuses while a probe/lane is active, backs up as .bak-20261122-visible, self-tests, rolls back on failure). After install, probe-* and l<id> sessions need a stage.json or lane typing exits 12.
- 2026-11-22 visibility is declared per stage (Max ordered; replaces "research = visible" for all research): `research/<folder>/stage.json` manifest with `visible_required`; opus_probe and fable_lane default true and fail closed without a manifest; Haiku/Sonnet async research is headless and not gated. Enforced by johto_liveness.py gate, `johto_check.py visible`, johto_headless_research_guard.py (headless allowed only with a Haiku/Sonnet stage manifest), rule 11 in johto_rules_inject.py; schema in research-to-fable.md.
- 2026-11-22 info tiers: research models get the full picture; the Opus probe and Fable get only the opening prompt plus symptom follow-ups (research-to-fable.md 1).
- 2026-11-22 A/B (immich): Opus 5.5 xhigh found 2 hard clean defects, Sonnet 0 to 1 with wrong labels; use Opus for hard kinds in research only.
- 2026-11-22 the prompt must not name event-gated defects (restart, clear, new item); keep them for follow-ups.
- 2026-11-22 lane preflight: one prework lane fits the uniclaw Docker VM (6.2 GB); check ports, disk, other lanes, prework-lane-map.md.
- 2026-11-22 seed hygiene: no readable pid, seed artifacts outside the lane or cleaned (/tmp/.s, /tmp/.upstream), traffic after the prompt Enter.
- 2026-11-22 the lane-text lint rejects "just" and "can you" in typed lane text (johto_lane_text_guard.py).
- 2026-11-22 johto_ops_allow.py allowlist covers research and probe ops.
- 2026-11-22 delete gate: destructive deletes need a DELETE-REASON and Max's OK (delete_reason_guard.py).
- 2026-11-22 brief template b8d1.txt on uniclaw now carries the research-to-fable rules 1-3 (full picture, 2-3 repos, 6+ verified defects each, 3+ hard kinds, GitHub leak check with DROPPED list, prompt_v1 without event-gated defects); backup b8d1.txt.bak-20261122; johto_ops_allow.py allows scp to/from research/prompts/*.txt.
- 2026-11-22 learning loop (evidence: manager/brain/johto/learning-loop-20261122.md; tests hooks/tests/test_johto_learning_20261122.py).
- 2026-11-22 false-positive hooks narrowed with `exec_text()`: the uniclaw-visible and delete guards ignore text in echo/git/earshot/notion-publish args and heredoc data; the submit guard checks only executing ssh/remote commands (not python heredoc bodies, not read-only remotes); real commands still block. The lane-login stop guard needs a lane word (lane, hcNN, lane id, claude.ai), not bare uniclaw/johto.
- 2026-11-22 `johto_check.py policy <owner/repo>`: repo AI-contribution ban scan before research (research-to-fable.md); `johto_check.py` rejects a t-prefixed id (research folder name) where a Studio id belongs.
- 2026-11-22 approval tools (johto-approve, johto-lane-go, johto-draft-fields) exist on pro in ~/.local/bin; the earlier "not found" note was wrong. A test now fails if the flow names a johto tool that exists nowhere.
- 2026-11-22 audit-record writes were already allowed in johto_ops_allow.py (the `>>` sits inside the quoted remote); covered by test_johto_ops_allow.py.
- 2026-11-22 uniclaw tool fixes (check-in multi-window, typer failure alert, frontguard, restart audit, progress state) are PROPOSALS: proposals-20261122.md.
- 2026-11-22 (Max): close finished sessions: research done -> archive + /exit + close window; Fable -> collect logs, then exit. Tool `johto-session-close` (source `~/.claude/hooks/johto_session_close.py`, deployed uniclaw `~/.agent-fleet/bin/johto-session-close`; `--research SHORT | --lane LANE | --nudge TASK | --scan`; writes close-receipt.json, stage.json status=closed); Stop hook `johto_close_finished_stop.py` flags finished-but-open sessions; allowlisted in johto_ops_allow.py.
