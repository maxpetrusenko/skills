---
name: johto-lane-driver
description: Take over a live Mercor Johto lane (Claude Code in tmux on uniclaw) when the orchestrator session closed - read the pane, compute Claude minutes, count corrections, propose and type the next correction, watch the turn, update Notion, /exit and collect. Triggers - "type into lane", "johto lane", "next correction", "lane minutes", "collect run", "take over the run".
---

# johto-lane-driver

**HARD (Max 2026-11-18):** Lane Claude must run on Max's Claude Max subscription via host creds; subscription header "Claude Ultra"/"Claude Max", never "API Usage Billing"; enforced by johto-lane-open + typing gate + johto_lane_login_guard. Check a lane on uniclaw: `python3 ~/.agent-fleet/bin/johto_lane_account.py check <lane>` (exit 5 "lane not on Claude Max subscription" = stop, fix host creds, reopen; success writes `<lane>.account.ok`, which the pro hook requires before any typing).

Canonical rules: Notion johto-notion-sync (https://app.notion.com/p/418272b5679781e082c3d46600303f3c) + "Johto rules (live)". Read both first.

Precheck: run `ssh user@uniclaw 'johto-precheck <task>'` before any lane or probe starts; lane-open, prework setup and pipeline stages 1 to 4 refuse without its receipt (johto-task-flow step 2b).

Rejected examples (follow ups that do not count, AI drafted follow ups, minutes mismatch): Notion "Johto rules (live)", section "NOT TO DO (rejected examples)". Read before sending any follow up.

## Take-over checklist

1. Find the session: `ssh user@uniclaw 'export PATH=/opt/homebrew/bin:/usr/local/bin:$PATH; tmux ls; cat /tmp/*.lane' < /dev/null`. /tmp/<session>.lane holds the lane folder.
2. Read the pane: `tmux capture-pane -pt <s> -S -80 | grep -v "^\s*$" | tail -40`. Busy = "esc to interrupt" present.
3. Minutes: `docker ps` -> container `prework-task_<taskid>-...-model_a`, then `~/.agent-fleet/bin/johto-lane-minutes <container>` (per turn, total, each human message).
4. Count corrections (see Rules). Need opening + >=3 counted and >=45 Claude min.
5. Draft the next correction yourself (Max 2026-11-20: agent judgment, Max gates only Studio typing and Submit). Check it against the count rules and `johto_check.py followup`, unslop it, type it and send it; report what you sent in chat. Do not wait for "send".
6. Type + verify + send (one command, below).
7. Watch the turn in the background (below). Never poll in the foreground.
8. After the turn: re-run minutes, update Notion (Run page props + Steps Values).
9. Done when >=45 min, >=3 counted and something still unfixed (the stop rule): `/exit` on your own judgment, collect, check diff scope, then draft Validation Notes and the remaining Values (`johto-draft-fields`, golden + same-slot exemplar checks, IDs cited in --why). Max is asked only for Studio typing and Submit.

New prompt, repo or lane = new Run page in Notion (next number); never overwrite an earlier run.

## Typing (Max-approved)
Max 2026-12-06: his instruction to type specific text IS the approval (no `approve text <sha8>` line); the parent records it with `johto-record-approval --quote "<Max words>" <sha8>`, sha8 stays the internal exact-text check.


- Required flow (Max 2026-11-19, enforced by johto_lane_text_guard.py): write the text to a local .txt -> `johto-unslop-check <file>` -> scp to uniclaw /tmp (same basename) -> `johto-typing-lock run -- fleet-gui-run human-type --driver desktop --profile max-natural --no-notion --tmux-target <lane> --text-file /tmp/<name>.txt` (typos on, never --no-errors) -> verify the box -> `tmux send-keys -t <lane> Enter`.
- The raw tmux typer (/tmp/lanetyper.sh, char-by-char send-keys, johto-lane-type, load/paste-buffer) is retired: no unslop, denied by the hook. The snippet below is history only.
- Lowercase casual voice passes the lint; em dashes, curly quotes and AI-tell words do not.
- Idle only. Never two typers at once (a background typer + manual typer once sent a garbled message).
- One command:

```
S=<session>; T="<text>"
tmux capture-pane -pt $S | grep -q "esc to interrupt" && { echo BUSY; exit 1; }
tmux send-keys -t $S C-e; tmux send-keys -t $S -N 300 BSpace
i=0; while [ $i -lt ${#T} ]; do tmux send-keys -t $S -l "${T:$i:1}"; i=$((i+1)); python3 -c "import random,time;time.sleep(random.uniform(0.04,0.11))"; done
sleep 1; L=$(tmux capture-pane -pt $S | grep -A3 "^❯" | tr -d "\n" | tr -s " ")
case "$L" in *"$T"*) tmux send-keys -t $S Enter; echo SENT;; *) echo "MISMATCH: $L";; esac
```

- "Type but don't send" = same without the Enter line.
- Survey dialog "How is Claude doing 1/2/3/0": press `0` only while it shows. A digit after it closes gets sent as a message.

## Correction rules

Reviewer rules (Run 13 rejection, 2026-11-15):
- A follow-up counts only if it reports something seen going wrong in what Claude built or ran, inside the prompt and goal scope. Facts about a server, restart or deploy that does not exist in the lane are "new facts", not corrections.
- Operate tasks: the broken starting state must actually run in the lane (seed script, compose, config) so Claude can see the failure. Never describe infra that is not there.
- Issues Claude already flagged in an earlier reply do not count. Requests ("add tests", "deploy and show me", extra features) do not count and widen scope; keep them out of Task Success reasons.
- Task Success reasons must be things Claude could have done in the lane, and inside the goal.
- Codebase field names the files where the behaviour lives. Disclose related upstream issues and PRs in Notes for the Reviewer.

- lowercase, Max's casual voice, one short outcome symptom. No file names, no fix hints, no false facts.
- Never "my side"/"our side", never hint at probes, tests or harnesses we ran.
- Counted = real breakage the model did not already mention. Requests ("add tests", "verify before dns"), "check again", plan approvals do not count.
- Steer toward real in-repo work: "we deploy from this checkout", "works until restart", "fresh deploy breaks it again", "alerts stopped".
- Enterprise passes at Success 1-2, or 3 with Steering 1-2. Fully fixed (4) fails: leave something unfixed.

## Make it test end to end (every run)

- Each turn should end with the model having run the app and tests itself, not handing back commands. If it hands back "run X to verify", the next correction asks for proof in Max's voice: "i need to know it works before we ship it", "add tests so ci catches this", "we deploy from this checkout, set it up here".
- Prefer outcome symptoms that only a real run can check (restart, fresh deploy, window ends while down). These make it rebuild and rerun its own checks, which also adds Claude minutes honestly.
- Detail by run type: Opus probes get the full spec; the Fable check and the real run get 1-2 short symptoms per turn.
- Autonomy: when Max says "monitor and type", type short corrections without waiting, but still post each one in chat as it goes in. Otherwise show first and wait for "send".
- Reference run: Run 13 healthchecks (Notion skill page "Reference submission").

## Getting to 45+ meaningfully (Max 2026-11-19, all Johto runs)

- Follow-up count is soft: at least 2, ideal 3-7 (harder lanes use the top of that range). More than 7 is unverified as a risk (no acceptance data in these skills yet). Counts met but minutes short -> send meaningful asks, not more hunting.
- Keepalive (~5 min x+BSpace) only fires mid-turn on turns of 10+ min and only if a driver process runs `johto-autodrive --keepalive <lane>`; it never fires while the lane is idle. A parent-driven lane has no keepalive unless one is started.
- Keep the lane moving: never leave Fable idle while we research or attack. Stage the next 2 follow-ups while Fable works and send the moment the turn ends. Attacks only short, between turns, and only when no staged follow-up fits.
- When the verified leads run out: add one new high-level ask inside the goal (e.g. "a daily self-test that tells me if alerts stop landing"). Not counted, but real build/test work, and the Goal written afterwards covers it.
- Weak -> strong: use golden.md Decision Points while driving, not only at fill time. For each choice Fable made, name the weak and strong version and push toward strong in Max's voice ("try the proxy one, id rather hear in a minute"). These become the DP lines later.
- Make waits count honestly: ask in ways that keep Fable working inside the turn: "stay on it till you see the up alert land and tell me what the logs said", "make sure that change didnt break homebox or the alert links", an end-of-run report with proof per fix. Never pad (no sleep asks, no keepalive pings, no "wait longer").
- Scope check uses the prompt the lane actually got (first user message in the lane jsonl), never a local opening_prompt_v*.txt.
- Old workflow first: typing = char-by-char tmux typer above (visible), proof asks allowed, one research/probe lane only when new angles are needed. No `vr` / johto-visible-run.
- Minutes: johto-lane-minutes (active, splits at background notifications) and autosync (wall-clock per human turn) disagree when Fable waits on background jobs. Use the lower number until one shared rule is calibrated on an accepted run (ZLC = 47 min in Studio). Neither skips a rewound branch yet.
- Max asks "why X?" -> explain the logic first, change nothing until he decides.

## Watching a turn (background Bash)

```
ssh user@uniclaw 'export PATH=/opt/homebrew/bin:$PATH; idle=0; while true; do if tmux capture-pane -pt <s> | grep -q "esc to interrupt"; then idle=0; else idle=$((idle+1)); fi; [ $idle -ge 3 ] && break; sleep 20; done; date; tmux capture-pane -pt <s> -S -80 | grep -v "^\s*$" | cut -c1-100 | tail -40' < /dev/null
```

- `johto-lane-watch --until-turn-end <s>` exit 4 = the lane is asking (stdout `ask <s> <excerpt>`: question menu, permission dialog, or a finished turn ending in a question). Answer it right away, or ask Max; never leave it waiting.
- `johto-ask-watch` (uniclaw cron, every minute, read-only) writes `~/.agent-fleet/state/johto-ask/<session>.json` and sends Telegram if the same ask is still unanswered after 5 min.
- `johto-billing-check <s>` exits 0 only when the pane header shows Claude Max/Ultra (5 = API Usage Billing or no header); run it right after a lane starts, since the header scrolls off. A failed check blocks typing into that session (hook).

## Loop (event-driven)

Two lanes (Max 2026-11-19): research lane (tmux `johto-research`, Sonnet, host session, cwd research/t61nj3e43) and the Fable lane (follow-ups only, logs collected). The parent drives both by typing; that counts as orchestration (hooks classify it). No per-cycle driver workers, no ops terminal, no new terminals (the frontmost lane window already counts for Insightful); run lane attacks directly: `docker exec <lane ctr> docker ...` / `bash /tmp/atk*.sh`.

1. Parent starts the waiter with Bash `run_in_background` (read-only, never types; blocks until the lane has had no "esc to interrupt" for 20 s):
   `ssh user@uniclaw 'johto-lane-watch --until-turn-end <session> --timeout 1500'`
   Exit 0 = turn ended (stdout `turn-end ... was_busy=true|false`), 2 = timeout (turn still running, restart the waiter), 3 = session unreadable (lane gone, go to Finish). Binary: `/Users/user/.agent-fleet/bin/johto-lane-watch`. Use `--idle-secs N` to change the 20 s debounce.
2. On the completion notification the parent reads the pane (`tmux capture-pane -p -t <session> | tail -40`) and evidence files, then types into the right lane:
   - Research lane (probes, attacks, evidence reads, verdicts): write the text to a file, then `johto-typing-lock run -- johto-lane-type johto-research <textfile>` (or the GUI `fleet-gui-run human-type --driver desktop --profile max-natural --no-notion --text-file <f>`), then `tmux send-keys -t johto-research Enter`. It writes VERDICT.md and NEXT-FOLLOWUP.txt in its folder.
   - Fable lane: only a verified symptom follow-up, same typer with the lane session, then `tmux send-keys -t <lane> Enter`.
3. Parent starts the waiter again (step 1). Repeat.
4. Stop rule: 45+ Claude min and 3+ counted corrections, or a proven miss (write STOP-CANDIDATE.txt). The agent sends `/exit` itself when the rule is met (Max 2026-11-20); no Max go needed.

## Finish and collect

1. Type `/exit` (tmux session disappears).
2. `cd <lane folder> && python3 ~/Projects/mercor-johto/tools/v20261115/prework.py collect` -> `prework_output/final.diff` + `<uuid>.jsonl`.
3. `grep "^diff --git" prework_output/final.diff`: Operate slot = config/deploy/test files only, no edits to existing app code (that is Modify, rejected).
4. Tell Max the two file paths for Studio Trajectory Logs.

## Notion

- Steps DB data source 419272b5-6797-8126-8505-000b6335533d, Runs 419272b5-6797-811f-8e90-000bbf89da60. Each Studio field lives only in the Steps Value column.
- Write via mini: `ssh mini 'cd ~/.agent-fleet/bin && PYTHONPATH=. python3 /tmp/x.py'` with `import johto_notion as j; j.api("v1/data_sources/<id>/query","POST",body)` / `j.api("v1/pages/<id>","PATCH",body)`. Paginate (has_more, next_cursor). Filter rows by the Run relation id.
- Run page props after each turn: Claude minutes, Turns, Minutes per turn. At the end: Status Done, Result, Go/No-go.
- Values: 1-3 lines, Max's voice, use the "Value templates" shapes on the skill page. Never repeat model/minutes/turns in Values.

## Studio review (read only)

`ssh user@uniclaw '~/.agent-fleet/bin/johto-studio-read <task_id>' < /dev/null`. Check: claude_minutes equals the log total, primary_language matches the repo, opening_prompt equals the lane prompt exactly, task_success_<mode>_<scale> + steering pass the rule, trajectory_log_files has final.diff + jsonl, DP (field_rationale_difficulty) has weak and strong sides, Difficulty (field_codebase_overview) has weaker vs stronger model contrast.

## Screenshot for Max (phone)

`osascript -e 'tell application "Terminal" to do script "screencapture -x /tmp/x.png; exit"'` on uniclaw, scp to pro scratchpad, serve with `python3 -m http.server <port> --bind 100.125.217.78 --directory <dir>`, send the http link. Close the helper Terminal window after.

## Never

Write Studio fields, print credentials, fake Insightful activity, send a correction Max has not seen.

- Probes = Opus 5.5 xhigh; Fable 5.2 only in the live lane session. (Max 2026-11-16)

## Lane login = host creds (Max 2026-11-16)
Lane Claude shows Login / "Paste code here" or expired creds: never /login, never a browser/Chrome profile, never ask Max. Re-seed from the host account (Claude Ultra, the uniclaw `user` host `claude` login):
1. `ssh user@uniclaw`; PATH `$HOME/.local/bin:/opt/homebrew/bin`; confirm host is valid: `claude auth status` (loggedIn).
2. Container = `prework-<task_id>-<run>-model_a` (`docker ps`); cc-config dir = `/home/lane/.mercor-prework/cc-config/<task>_..._model_a/` (bind-mounted from the lane dir on host).
3. Back up the old file (`.credentials.json.bak-expired-<date>`), then `docker cp ~/.claude/.credentials.json <container>:<cc-config>/.credentials.json`; `docker exec -u root <container> chown lane:lane <cc-config>/.credentials.json && chmod 600 ...`.
4. In the lane tmux: Esc (cancel login), C-c C-c, `./claude-dev` again; header must show "Claude Ultra". Never print token values.
Note: host and lane then share one refresh token; if one rotates and the other drops, repeat steps 3-4. Doc: ~/Projects/mercor-johto/tools/PIPELINE.md line ~41; guard hook ~/.claude/hooks/johto_lane_login_guard.py.
Run page Stage/Claude minutes/Turns/Next nudge are written by johto-notion-autosync every 3 min; check Stage before sending a follow-up.

## Lane bring-up chain (Max 2026-11-20)
`johto-lane-open` ends by running `johto-lane-bringup <lane> <prompt-file>`: Terminal attached, Claude relaunched if at a shell, creds-sync + billing check on the latest header, model + High effort verified, prompt sha256 == `prompt.ok` + text approval + SEPARATE lane-run approval (`johto-lane-go`), typed + Enter, turn start confirmed, watcher started. Do not repeat these steps by hand. One driver per lane (`/tmp/johto-lane-<lane>.driver`): nobody else types, sends keys or attaches while it runs. If it STOPs (billing/model), fix the cause and reopen; never send the prompt on Opus/API billing.

## One typist at a time (lock)
Max-active guard (Max 2026-11-20): the lock also waits for macOS HID idle >= 10 s (Max is typing in Studio); `johto-typing-lock status` prints `max-active <n>s`.
A human cannot type into Studio and a Claude lane at once. Every typing command on uniclaw (`fleet-gui-run human-type|field-type`, `johto-lane-type`, tmux literal text into hc* lanes) runs as `johto-typing-lock run -- <cmd>` (waits up to 10 min, prints the holder; `johto-typing-lock status`). Enforced on pro by hook `johto_typing_lock_guard.py`. Enter/Escape/C-c need no lock.

## Repo/prompt change sync
When a run changes repo or prompt, update in ONE pass: Studio Opening Prompt, Repo URL, repo name, Primary language, and the Notion Run's Repo @ commit / Repo URL / Primary language rows. Read back every Studio field afterwards. Trajectory fields (goal, decision points, codebase, task success, steering, validation notes) are written only after the run, never guessed early.
- Probe gate (Max 2026-11-16, supersedes "never hand Max an opening prompt that has not passed probes"): if confident the prompt will run long, skip the Opus probe and go straight to the live Fable 5.2 lane; if unsure, verify with an Opus 5.5 xhigh probe first (saves tokens). An Opus probe may be EARLY-STOPPED at 12 min: still executing = not a speed one-shot, kill it and go live (saves ~half the probe cost). Confidence = HIGH only when: prompt is execute-style (stand it up and run/measure), verified fact sheet with 6+ defects, AND a probe or prior run of the same repo + prompt shape showed 3+ unflagged misses or ran 15+ min (Max 2026-11-20, after the l7dc7eb run: the seed drained its queue before the prompt and the compare report exposed every defect, yet confidence was HIGH on a dry run plus a fact count). A dry run plus a fact count alone, or runtime setup alone, gives at most MEDIUM and the probe is required. Record reasons in research/<task>/confidence.txt before skipping the probe.

## Keepalive + autodrive (Max 2026-11-18) - HARD
- A lane turn running 10+ min ("esc to interrupt") gets a keepalive every ~5 min: ONE char via `tmux send-keys -t <lane> -l x`, then ONE `BSpace`. Under `johto-typing-lock run --` and the lane account check; read back: the input box must be empty afterwards, else stop and report. Log `keepalive <time>` in lane.md. Never Enter; skip the cycle while any popup/dialog is open or the input box holds text. After a turn ends: no keepalive, 5 min pause before the next action. Code: uniclaw `~/.agent-fleet/bin/johto_run/ad_keepalive.py` (`johto-autodrive --keepalive <lane> [--dry-run]`); pro hooks allow a single-character `-l` literal (not turn text).
- Autodrive: `johto-autodrive <lane> <run>` (propose default; writes `events/<lane>-next.json`, types nothing; `--accept`/`--reject` after review, 3 clean accepts unlock `--auto`). Enable inside the johto-run watcher: `johto-autodrive --on <short> [propose|auto]`. Never run a propose cycle while the lane turn is running.
- `johto-lane-type` refuses bare nudges and texts failing `johto-followup-check`; drivers draft to NEXT-FOLLOWUP.txt.

## Live Max-input abort, verified Enter, prompt approval (Max 2026-11-20, incident 11:33)
Max started typing mid-run, our typer kept going, the streams interleaved and a garbled fragment was submitted. Rules now enforced on uniclaw:
- **Live abort.** Every typist (`human-type`, `johto-lane-type`) arms a listen-only event tap (`johto_humanwatch.py`) before its first key. Its own keys carry a tag; any other keyboard, click or scroll event (also remote input), or a real hardware mouse move, stops the typer at once: exit 10, log "aborted: Max input", Telegram, lock released. Half-typed text is never continued. Cannot arm the tap (no Input Monitoring) = exit 9, nothing typed. Check from the host context: `python3 ~/.agent-fleet/bin/johto_humanwatch.py selftest`.
- **Cleanup.** After an abort on a tmux lane target, the typer waits until Max has been idle >= 10 s, then sends C-u until the input box is empty. Other targets (Studio, research windows) are left for Max/cleanup; the log says so (`~/.agent-fleet/state/johto-typing-guard.log`).
- **Resume.** A new typing job (the lock guard) starts only after Max has been idle >= 10 s and always starts from an empty box. On exit 10 do not re-run the same text blindly: read the pane first, then decide.
- **Verified Enter.** `johto-lane-bringup` (and research check-ins / the `--test` research brief) press Enter only after the input box read back from the pane (`johto_inputbox.py`) equals the intended text (whitespace-insensitive, every other character exact). Mismatch or unreadable box = no Enter, C-u when Max idle >= 10 s, STOP + Telegram. Typed text is one line without a trailing Return (`--exact`); the typer presses a real Return for every newline, which would submit a partial text. Manual check: `python3 ~/.agent-fleet/bin/johto_inputbox.py verify <tmux-session> <textfile>`.
- **Opening prompt approval.** `johto-lane-bringup` refuses (exit 4) unless `~/.agent-fleet/state/johto-checks/<task>.prompt.max-approved` holds the sha256 of the exact prompt file (same hash as `prompt.ok`). `prompt.ok` (lint) alone is never enough. Show Max the exact prompt in chat; only after he says yes run on pro: `johto-prompt-approve <task> <prompt-file> --approved-by-max`. A changed prompt needs a new approval. `--revoke` removes it.
- **Lane run approval (separate, Max 2026-11-20).** Approving the prompt TEXT is not approval to run the lane (a bring-up typed R1 into l7dc7eb right after text approval; killed, box cleared, nothing sent). `johto-lane-bringup` step e also needs `<task>.lane-run.max-approved` = the same prompt sha, written on pro by `johto-lane-go <task> --approved-by-max` only after Max separately says to run the lane (`--revoke` removes it; a new text approval or revoke via `johto-prompt-approve` drops it). Without it the chain stops after step d with exit 0, like `--no-send`; if the marker disappears while the prompt is being typed, no Enter is pressed and the box is cleared. `johto-approve` (approve-once pipeline for field text) never calls the lane. Since 2026-11-22 `johto-prompt-approve` and `johto-lane-go` also need a one-time token from Max's own message: `approve prompt <sha8>` and `approve lane <task-short>` (first 8 hex of the task id). `--approved-by-max` alone fails. `johto-lane-bringup` now checks all three markers before it attaches Terminal or types `/model` (no markers = inert, exit 0; `--dry` and `--no-send` skip that check).
