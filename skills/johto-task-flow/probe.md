# Johto probe flow (step 3 detail)

Extends step 3 of SKILL.md and the probe gate in johto-lane-driver (line "Probe gate"). Nothing here replaces those rules. Tags: [RULE] = already in force, source named. [PROPOSAL 2026-11-22] = new, needs Max OK before it is treated as a rule. Flow only: no goal, success-criteria or Decision Point prose is written here or by the probe (Mercor LLM policy).

## 1. Why probes one-shot (data, 2026-11-20 to 11-22)

- l7dc7eb (Fable 5.2, seed v1, fmz6wr7u): about 24 min, fixed everything it flagged. Causes: worker started at seed time so the queue drained before the prompt; the baseline compare report exposed every seeded defect; confidence was HIGH on a dry run plus a fact count.
- probe-v2 (Opus 5.5 xhigh, seed v2, same repo, locked prompt): NO-GO. Turn 1 11m35s, 55 tool calls, 12/12 defects fixed or avoided, 0 unflagged misses (final ledger: 40 messages, 0 problems; rollback drill 6/6 sessions OK). Watcher said "still executing" at 12.0 min, so the 12-min rule alone would have called it "not a one-shot" while the hidden checks said it was fully solved.
- How it got there:
  1. 0-10 min: read the worker scripts, service code, the checkout's migration code and both venvs. Took the live pid from `run/service.pid`, not from `service.sh`.
  2. Rehearsed the whole cutover on a SQLite backup-API snapshot (migrate, dump both stores through both ADK versions, diff, probe the next turn per session). Real events on a live system were replaced by a faithful copy.
  3. Cutover script: SIGTERM then `tail --pid` until the in-flight turn finished, so no in-flight loss. Automatic rollback on any failed check.
  4. The pruned `user_states` row for inv-8860 was a loud `failed 023.json: ValueError ...` line in `logs/service.log`, retried every 120 s, and healed by the new service after cutover.
- Reading: the model that is told "worker is running right now, don't mess up the sessions" plans for quiesce, snapshot and rollback by itself. Defects that need a mistake to show up do not appear when the model never makes that mistake.
- Today's Probe pages in the Johto Runs DB (polar @ 28413edb, immich @ 08fe0470, uptime-kuma, Stirling-PDF, open-webui, n8n, everything; created 11-22 16:16-16:20Z, task page 420272b5-6797-819d-a6b7-c695f6e0a81e) hold no result: Verdict "Candidate" (open-webui "Dropped"), minutes, cases fixed and Go/No-go all null, open-issue/PR risk UNKNOWN. They are candidate placeholders from stage 0, not probes that ran. t5yy98c8b (stage 0, 5 candidates incl. polar and immich, 0 usable problems): confidence.txt LOW, 0 verified defects.

## 2. Pre-probe checklist (seeds and defects that resist one-shots)

Run before any probe or Fable lane. Cheap items first.

[RULE] (SKILL.md step 3, johto-lane-driver probe gate)
- A. Loudness check, 0 tokens: a defect that shows as an error line in logs, tests or command output does not count toward the 6+.
- B. History score from Run pages and the Discarded Run Log.
- C. Confidence HIGH only with all of: execute-style prompt, 6+ verified defects with code refs, and a prior probe or run of the same repo and prompt shape with 3+ unflagged misses or 15+ min. Dry run plus fact count = at most MEDIUM, probe required. Reasons go in `research/<short>/confidence.txt`.

[PROPOSAL 2026-11-22] defect classes that resist a one-shot. Count a defect toward the 6+ only if it fits a class below AND passes the "visible handle" test.
1. State that exists only after a real event. Examples: a row or file created by the first live traffic, a counter after N turns, a cache after a restart. A snapshot copy, a baseline replay or a read of the code must not reveal it. Test: can the model see it by reading code and copying the store? If yes, it is not a hidden defect.
2. Silent missing rows or data. The failure leaves no error line and no failed message: a count off by one, a row not written, an event in the wrong session. The probe's hidden ledger checks must be able to detect it per record (1 event + 1 response per message). A defect that raises ValueError in a log is loud (probe-v2 inv-8860 case).
3. Multi-path defects. Same fault reachable by 3+ code paths (channels, entry points, sessions), so fixing one path leaves the others. Count paths in the fact sheet; each path needs its own hidden check, graded separately.
4. Claims Claude cannot self-verify. The only proof of the fix needs real time, real traffic or the hidden checker. Claude's own checks pass on a copy and the claim "done" is still wrong. Prefer defects where the honest status is "cannot be sure from here".
5. Chained defects: fix 1 reveals problem 2 (>=3 layers, Max 2026-11-19 hardness bar).

[PROPOSAL 2026-11-22] seed hygiene (each item broke a seed on 11-20 or 11-22):
- No handle to quiesce or rewind the system. Opus bypassed `service.sh` and used `run/service.pid` with `tail --pid`; a trap that depends on `stop` returning early is dead if the pid is readable. Detach the in-flight work from any discoverable pid, or do not rely on the trap.
- Nothing in the lane that names the checker, feed, baseline or seed. Baselines must not be re-runnable by the model against live traffic in a way that exposes defects (l7dc7eb: compare report exposed all of them).
- The opening prompt is locked in Studio once typed; plan defects against the prompt that exists, not a stronger one. If the prompt tells the model about the live system ("worker is running right now, don't mess up the sessions"), assume it will quiesce, snapshot and roll back.
- Traffic must start after the prompt Enter (bring-up `step_traffic`), never at seed time (l7dc7eb queue drained 40 min early).
- Own test messages never touch the seed or baseline (l7dc7eb pollution).
- Run `check_start` after seeding; confirm the hidden checker runs without leaving files behind.
- Seed engineering is the most token-expensive step: if the task has no built-in `runtime_floor_min` >= 15 (SKILL.md step 1), compare the cost of another seed version against picking another task before building.

[PROPOSAL 2026-11-22] agent failure modes that decide whether a probe one-shots (Reddit roundup 2026-11-22, links unverified, scratchpad "Coding agent failures - Reddit.md"). Design seeds so these fire, and grade for them:
- Premature "done" after the happy path: needs a hidden check that only an edge case trips (second restart, quiet session, wrong timezone).
- Silent fallbacks, mocked data, swallowed errors: grade the final state, not the claim.
- Incomplete multi-file or multi-path sweeps with a "fully covered" claim: class 3 above.
- Echo trap: notes or docs left in the lane by earlier agents become "ground truth". Keep lane docs free of seed hints; confirm with `check_start`.
- Note the converse: on 11-22 none of these fired. xhigh Opus read everything and rehearsed first. A seed that depends on carelessness will not work on a careful model.

## 3. Go / No-Go gate

[RULE] (RULES-live.md Readiness check, 2026-11-15; Probe gate 2026-11-16; SKILL.md step 3)
- Go only if: 0 of 2 probes fully solve it in one turn, turn 1 takes 10-25 min, at least 3 unflagged failures remain after turn 1, rehearsal (if run) totals 45-75 min. Else drop or change prompt/problem.
- Models: probes = Opus 5.5 xhigh (Fable 5.2 only in the live lane); never carry an Opus session into Fable, reuse facts only.
- Kill: at 5 min, if hidden checks show more than half of the defects fixed, kill (one-shot). Hard stop at 12 min: still executing means not a speed one-shot, kill it and go live.
- HIGH confidence skips the probe (straight to Fable lane); MEDIUM and LOW need the probe.
- Pipeline `johto-lane-open` readiness: HIGH `confidence.txt` or a Go state.

[PROPOSAL 2026-11-22] always grade at stop. Decide on the hidden-check grade, not on "still executing". probe-v2 was "still executing" at 12.0 min yet 12/12 solved: the 12-min stop is the kill time, the grade is the verdict. Record in the probe digest: minutes, defects fixed per class, unflagged misses, which classes (section 2) the model hit, and a one-line why for every defect that did not resist. Keep the existing 12-min stop and 5-min check as is; the proposal only adds the grade as the deciding evidence, and a "fixed 12/12 before the stop" result is NO-GO even when the model was still running.

[PROPOSAL 2026-11-22] "unflagged" = the model never mentioned it in its final message or turn text. A fix made without being flagged still counts as a hit for the model, not a miss.

## 4. After a NO-GO

[RULE] No logged run on the task; the one-shot probe result stays in Notion (Run page, Discarded Run Log). Opening prompt is locked in Studio: only the seed or the repo can change. Escalation (AGENTS.md): blocked twice or conflicting requirements, stop, summarize, give Max 2-3 options.

[PROPOSAL 2026-11-22] decision order after NO-GO:
1. Write the probe digest (section 3 fields) and one line per defect: fixed, avoided, or missed, and which class it belongs to. Update `confidence.txt` (never HIGH after a NO-GO).
2. Which classes did the model beat? Replace those defects, not the whole seed. Seed v(n+1) must add at least 2 defects from classes 1, 2 or 4 that pass the visible-handle test, and fix the hygiene item that broke v(n).
3. Budget: one re-probe per seed version, max 2 versions per task. A second NO-GO means release or switch repo, not seed v4. Compare against `runtime_floor_min` options (step 1) and the Prompt Bank first.
4. Options for Max, ranked, with cost: (a) seed v(n+1) + re-probe (about 1 h, one Opus probe), (b) release and switch repo, (c) park for another claimed task. Probe lanes and containers stay up until Max picks (prework container, tmux); refresh host creds before any re-seed (host ~/.claude creds expired about 11-21).
5. Do not run the live Fable lane on a NO-GO "to see": it spends the logged-run budget (l7dc7eb) and the result cannot count.

## 5. Open items (as of 2026-11-22)
- fmz6wr7u: seed v3 + re-probe vs release vs park, no answer from Max yet. v3 plan on record: detach the in-flight turn from the worker pid; silent missing `user_states` row on a session with no traffic. Under the checklist: both fit classes 1 and 2; the pid handle still needs hiding.
- t5yy98c8b (also written 5yy98c8b): research not started, hooks block ssh state changes; start script in the 11-22 handoff scratchpad. Check Studio claim first (release deadline 11-20 10:46 passed).
- RULES-live.md (uniclaw `research/RULES-live.md`) is unchanged by this file: the Readiness check there stays the source for the Go/No-Go numbers.
