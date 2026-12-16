---
name: johto-run-driver
description: Thin entry point for driving one Mercor Johto run end to end from the orchestrator seat. Use for "drive a johto run", "run driver", "claim and run", "start the johto flow", "continue johto".
---

# johto-run-driver

For the orchestrator session that drives one Johto run. It sequences the early phases (pick through probe) and names the owner of each. It restates no rules. Rules and gates live in `johto-task-flow` (10 steps, `index.md`, `research-to-fable.md`, `probe.md`, `actions.md`, `golden.md`). After the probe it hands off to `johto-task-flow` step 4 onward and `johto-lane-driver` (live lane). Clicks go through `mercor-gui-driving`; Studio text goes through `human-typing`. All Johto execution is on uniclaw, visible.

## Phases
1. **Pick.** Slot rules first: `python3 ~/.claude/hooks/johto_check.py slot-gate <task>` (pro). Prefer a long built-in runtime (task-flow step 1). Done when slot-gate passes and `slot_mode` and `max_user_turns` are recorded.
2. **Claim.** Start Insightful first (`johto-insightful-start`, uniclaw). Claim through the Studio UI (see Gotchas). Read back with the studio-mine.json grep under Resume. Save one Studio edit right away, in place. Done when the task id appears in studio-mine.json and an edit is saved.
3. **Clock.** 36 h without a saved edit means release. `johto-capcheck` is the keepalive. Run `johto-research-checkin` and `johto-lane-keep-run` every phase. Detail: task-flow "Task keepalive".
4. **Bank.** Starts the moment the claim reads back (see Headed first, no gaps). Look for a reusable repo or fault set in uniclaw `~/Projects/mercor-johto/research/<short>` and `~/Projects/mercor-johto-bank`. If none fits, queue headed research with `johto-research-queue` and follow `research-to-fable.md`. Done when the repo, fault set and `confidence.txt` are recorded.
5. **Prompt.** One approved opening prompt, the same text for the probe and Fable (task-flow step 2, `actions.md`). Max approves with `approve prompt <sha8>`; `johto-prompt-approve` records it. Done when the approval is in the ledger for that hash.
6. **Precheck.** Automatic (`johto-precheck <task>`, uniclaw). Act on its Next steps list; do not skip an item. Done when it exits 0.
7. **Probe.** Opus 5.5 xhigh, headed. Go means 3 or more unflagged misses; never a one-shot. Skip only when `confidence.txt` is HIGH. Rules: `probe.md`. Done when the grade is recorded as Go, or the run is on the HIGH path.
8. **Hand off.** `johto-task-flow` step 4 onward. `johto-lane-driver` owns the lane, follow-ups, minutes and collect. Fields: `golden.md`, `johto-approve`, `johto-auto-approve`. Max submits.

## Headed first, no gaps
From claim to submit, one headed Johto session is always on the uniclaw screen. A research window, a probe, the Fable lane or a collect all count. Chrome open on Studio does not count. On 11-27 the claim read back at 07:24 and the first headed research window opened at 07:29, five minutes of hidden shortlist work with nothing on screen.

- Queue bank research right after the claim reads back. If a claimed task already exists, queue it before anything else. Start the `johto-research-queue` command first, then do the rest.
- Do hidden prep in parallel workers while a headed stage runs. That means shortlists, Notion Values, gates, skill edits and audits. Never run them ahead of the headed stage.
- Prepare the next headed stage while the current one runs, so it starts the moment the current one ends. The next probe, lane or collect command is ready and the precheck has passed. The queue already starts the next item about 10 s after the previous session closes.
- Waits that guard typing, focus, the Max-active idle check, the typing lock and the 10-minute idle before a session closes stay. Everything else is a condition check with a timeout, not a fixed sleep.
- If nothing headed can run, tell Max at once and give the reason, for example the typing lock is held or the credentials are expiring.
- A research window shows the neutral title "Terminal" on purpose. That is normal. The keeper now confirms the window by the container named on its tty.

## Max is asked only for
- Opening-prompt approval.
- Live Fable lane approval (`johto-lane-go`).
- Studio typing, unless the auto rater covers the field.
- Submit.
- Any safety, billing or destructive decision.

## Gotchas
- Filter watcher output by a start marker. Old log lines and old `report.json` files fool watchers.
- Edit Studio fields in place. Never select all.
- Do not mix cua and click in one ssh command.
- Okta is FastPass only. Never use a password.
- Johto execution is uniclaw only, and visible.
- `claim_enabled: false` in the uniclaw `config.json` is a deliberate kill switch on the API claim chain. Claim through the UI.
- Non-interactive ssh on uniclaw needs `PATH=/opt/homebrew/bin:$HOME/.agent-fleet/bin:$PATH`.

## Nudges
Two nudges run on uniclaw, and both must be armed before you walk away from a headed session. Check at session start, then again after the first 5-minute mark. All commands are plain reads.
- Keeper. Run `ssh user@uniclaw 'tail -n 6 ~/.agent-fleet/logs/lane-keep-<short>.log'`. Expect `start research=<short> identity=OK` and, after the first 5 minutes, `KEEPALIVE OK typed x (readback ok)`. A `KEEPALIVE SKIP` for lock held or Max active is normal. `identity=UNCONFIRMED`, `NUDGE_AT_RISK` or `NUDGE_BLOCKED` means the keeper cannot confirm its window and nothing is reaching the session. Fix that first.
- Keeper is current. Run `ssh user@uniclaw 'tmux ls'` and find the `svc-` session. If its created time is older than the last edit of `johto-lane-keep` or `johto_keep.py` (`ls -l` them) and the log has no `CODE_CHANGED` line, the keeper runs old code. A current keeper exits by itself with rc 75 when its source changes and the restart loop relaunches it.
- Check-in. Run `ssh user@uniclaw 'tail -n 5 ~/.agent-fleet/logs/johto-research-checkin.log'`. Expect an `armed:` line from the current start, then per due tick either `<short> checkin SENT ... readback ok` or a `SKIPPED (<reason>)` line naming the lock holder, Max active, or the unconfirmed window. A log that is silent since the start line means the check-in is off or running old code.
- Proof a nudge landed. The session transcript gains a user turn: `ssh user@uniclaw 'tail -n 3 ~/.agent-fleet/logs/lane-keep-<short>.log'` shows `user=` going up on the tick line after a `SENT` or `STEERED` line.
- A Fable lane never gets a bare "continue". Mid-turn it only gets the keepalive.

## Resume
In a fresh session run `ssh user@uniclaw 'grep -o "task_[0-9a-f]\{32\}" ~/.agent-fleet/state/mercor-johto/studio-mine.json | sort -u'`, then read `~/.claude/handoffs/johto-handoff.md`.
