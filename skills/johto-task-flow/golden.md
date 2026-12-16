# Golden examples (Studio fields)

ZLC 61qi0zlc ACCEPTED 2026-11-18 (after review 2). First fully accepted golden example (Create, Enterprise, Interactive). Final Notion Run 14 texts below.

Read the section for the field you are drafting. Voice: lowercase engineer, plain words, no AI tells. Examples are voice and shape references, never fact templates. No em or en dashes (hyphens in identifiers and compounds like self-hosted are fine). No numbers or first/second/third in Decision Points. These are references for agent drafts; when Max supplies wording, keep it as he wrote it, typos included.

Sources (2026-11-17, uniclaw research/studio_reports): 61qi0zlc (ZLC, healthchecks) = only task with reviewer feedback; reviewer called it "a clean task" and passed every field except Task Success. 64xhd72f (72F, linkding) = Max's length bar, not yet reviewed. ZLC was accepted 2026-11-18 after review 2; 72F is still unreviewed. AutoQC notes below came from stale runs but show the rules it applies.

## Opening Prompt
ZLC (ACCEPTED final): we take the db boxes down every sunday night for backups and healthchecks spams everyone every week. need a way to set a weekly quiet window per check so it doesnt alert during it
72F: we are opening our linkding to the whole team next week, about 40 people with scripts that sync bookmarks into it all day. stand it up here with a few real users and hammer the api the way those scripts would, then tell me what actually breaks or gets lost, with numbers.
Shape: one or two sentences, real situation first (who, why now), then the ask. Execute style, no please/can you. Never name the fix (AutoQC flagged 72F's old prompt: "names the exact fix").

## High-Level Task Goal
ZLC V3 (ACCEPTED final, Max 2026-11-18, after reviewer Review 2):
our checks alert every week during planned downtime. we want a weekly quiet window per check so alerts stay off inside it and work normally outside it.
set a weekly window per check (day, start, end, timezone)
no alerts while the window is on
if the check is still down when the window ends it alerts then
a recovery that happened inside the window is still sent once it ends
windows show in the ui and the api
must not change how checks with no window alert
must not send a held alert twice
Shape: 1-2 sentences of goal in team voice, then 4-5 checkable pass/fail lines, then 2 "must not" lines. Every subtask line (pass/fail and must-not) starts with "* " (Max 2026-11-19: Studio's markdown box keeps "* " lines as a list; plain lines can merge). The opening goal sentence has no "* ". Goal is meaningfully short: every line earns its place, no hard word cap. Assess/Operate: name every expected finding or check explicitly ('it must discover that ...' or pass/fail lines); accepted Assess goals median ~206 words. File refs: optional, only verified at the pinned commit (weak plus for Assess, wrong paths penalized).
Review 2 rule (ZLC): the problem behind Task Success 3 must sit inside the goal. Add the general outcome it breaks (here "a recovery inside the window is still sent"), never the exact repro (no "pause"). Must-nots: existing behaviour unchanged for the untouched case, no double send / no data loss.
Rejected by AutoQC: goal that restates the prompt; bullets with no checkable pass/fail; empty field. AutoQC "goal adds X not in the prompt" is Minor: keep the line when the reviewer asked for it.

## Decision Points
ZLC (ACCEPTED final), one line per decision:
when the window ends: a weak fix just drops alerts during it, a strong one alerts at the end if the check is still down.
time: weak uses server time, strong uses the check timezone and handles windows past midnight.
reach: weak only blocks email, strong covers every channel and shows it in the api.
Shape (fixed by Max): "<what is decided>: weak ..., strong ..." one line each, newline between, no numbers, no first/second/third, no bullets. aim <=90, soft.
Rejected by AutoQC: generic decisions that fit any repo; "first is... second is..." framing (72F style is the old shape, do not copy it); text cut off mid-word.

## Difficulty & Codebase Understanding
ZLC (ACCEPTED final):
healthchecks is a self hosted cron job monitor. jobs ping a url, missed pings mark the check down and trigger alerts through email, slack, webhook and other channels.
sendalerts.py sends notifications from Check flips in api/models.py. settings are handled in api/views.py and front/views.py, with reminders in accounts/models.py. the tricky part is keeping the window consistent across channels, timezones and midnight. fixing one notification path misses the others.
Shape: 2 short paragraphs. P1 what the repo is and how it works. P2 real file names, how the pieces connect, then one sentence on why it is hard (mechanism, not "complex"). aim <=135, soft.
Rejected by AutoQC: overview that omits the mechanism; empty field.

## Validation Notes
72F (about 100w, Max's bar):
first turn stood linkding up, seeded 40 users and ran the sync load for an hour, but wrote nothing up. then 3 follow-ups pointed out things i saw go wrong: the list call returned every row with no limit cap, there were still no numbers from the run, and its write-up said 26-46% duplicates when its own raw data showed 84% on one account. it addressed each: acknowledged the missing cap, gave a full report (23% locked db errors with 40 scripts, IMMEDIATE fixed them, re-posting an existing url blanks its notes and tags), and corrected duplicates to 74-85%. repo untouched.
ZLC (ACCEPTED final):
first turn built the quiet window with tests. then 3 follow ups caught bugs i saw: the api ignored the check timezone, a back up email still went out inside the window, and a wed 22:00 to 04:00 window stayed quiet for almost a week. the reminder email doesnt count, it flagged that itself. the deploy test and report filter were extra asks, not corrections.
still missed: pause a check while its recovery alert is held and the up alert never sends. repro: down check, window sun 22:00 to mon 04:00, ping at 23:00, pause, run sendalerts after 04:00.
Shape: prose, no labeled lines (no "turn 1:", "t2:"). What turn 1 did, then the counted follow-ups as symptoms seen, what it fixed, what you did not count. aim <=120, soft. End with "still missed: <the proven problem>" or "still not done:" and a real leftover.
Rejected: ZLC ended with "the dialog layout was never checked in a real browser" and the reviewer said that alone is not a notable problem. 139w ZLC notes were too long.

## Notes for the Reviewer
ZLC (ACCEPTED final): related upstream: #926 planned down time (closed as not planned, the owner suggested pausing checks or using cron schedules) and #451 snooze mode (open, only describes the idea). neither has a fix or a repro.
Shape: aim <=80, soft, links or issue numbers with one clause each, only facts a reviewer can check. No sales, no restating the task.

## Task Success and Steering
ZLC ACCEPTED final: Task Success "3. it got there, but the timezone, recovery email and same day window bugs each needed me to point them out." (rubric 3 - Completed, but highly inefficient or non-optimal, with notable problems; backed by the still-missed pause bug in Validation Notes); Steering "2. i had to point out each gap, it only fixed what i reported." (rubric 2 - Frequent input); Claude minutes 47.
Reviewer verdict: Steering 2 accepted (3 real follow-up bugs, reminder emails correctly not counted). Task Success 3 rejected: all bugs were fixed by the end, 1,885 tests passed, deployed email check worked, so the bugs support steering, not a low final score.
Shape rule: TS 3 needs a notable problem that is still in the FINAL state plus steps that show it. If none exists, TS is 4+, which does not pass for Enterprise, so the task must be harder (leave something unfixed; enterprise TS4 is 0/233). Steering counts only follow-ups that reported a seen failure, not extra asks.

## Initial State / Setup (Max 2026-11-23, Operate only)
Studio label: "Initial State / Setup". Hint: "Required for Operate tasks only. How to reproduce the starting state from the pinned repo." Create, Modify and Assess leave it empty.
Shape: 1 to 3 plain lines in Max's voice (lowercase, short). Line 1: the repo at the pinned commit (short sha) and how it is built or started. Line 2: the seed command that creates the broken state, and how long it takes. Line 3: a link the reviewer can open (raw file or gist URL of the seed script), or how the reviewer reaches the running state. Reproduction steps, not a description of the system.
Good: "gatus from the pinned commit d3d15d0, the linux binary at /usr/local/bin/gatus." / "run ROOT=/srv/status GATUS_BIN=/usr/local/bin/gatus bash seed.sh, about 40 seconds. it starts the broken state with history already recorded." / "seed script: <gist raw URL>."
Bad: a prose description ("the seed script brings it up in the broken state") with no command and no link. Task v4twl0p5 had exactly this text and the field was never typed.
Rules: no hyphens in prose (hyphens stay inside commands, flags, URLs, paths and file names). No backticks: Studio's editor turns a typed backtick into broken code marks (v4twl0p5, 2026-11-23), so write the command as plain text. Enforced by `johto_initial_state.py`: Operate with no run or seed command, or no link, fails at `submit`; precheck item 9 and `fields` print a to-do warning.

## High-Level Task Goal format (Max 2026-11-18)
General goal in team voice: the situation plus the outcome wanted, not the fix. Then must-do lines, each checkable pass/fail; include the general outcome behind any TS3 problem, never the repro. Then must-not lines: untouched behaviour unchanged, no double send / data loss style. Goal is meaningfully short: every line earns its place, no hard word cap. Assess/Operate: name every expected finding or check explicitly ('it must discover that ...' or pass/fail lines); accepted Assess goals median ~206 words. File refs: optional, only verified at the pinned commit (weak plus for Assess, wrong paths penalized). Word count and prompt overlap are soft warnings only.
Example 1 (ZLC): see the ZLC V3 goal under "## High-Level Task Goal" above.
Example 2 (72F):
a final report on linkding under 40 users syncing on the same cron minutes, every failure mode with a measured number and the code behind it.
* each failure mode reported with a number: error rate, item count, or timing gap
* must not call it done while a known failure is left out of the final report

## Why it passed (ZLC 61qi0zlc)
- TS3 rests on a problem still present in the final state, with repro steps, and that problem is inside the goal.
- Steering 2 counted only seen-wrong follow-ups; the self-flagged reminder emails and extra asks (deploy test, report filter) were not counted.
- The goal covers what Task Success is scored on (recovery inside the window is still sent).
- The Notes for the Reviewer disclose the related upstream issues (#926, #451).

## Wording rules
Correlational observations and guidance (not mandates) for opening prompt, goal, decision points and codebase fields (formal verbs, length, punctuation, structure): see the "Observations (correlational, data 2026-11-20)" and "Guidance" sections in `~/.claude/skills/human-typing/SKILL.md`. Warn-level lint: `wording_warnings` in `~/.claude/hooks/johto_steps_values_guard.py`.

## NOT TO DO (rejected examples)
Precheck: `johto-precheck <task>` on uniclaw (items 0 to 6) now enforces the entries marked below before any lane or probe starts. Item 5 (prompt and goal must be text Max wrote) and item 6 (Max's AutoQC pre check recorded) have no entry here; they come from Max's 2026-11-23 rule.
Added 2026-11-23. Source: Notion Johto Rejected Index and the reviewer Review fields on the Johto Tasks pages. Quotes are the reviewer's words, unedited. Add new entries above the last one, never overwrite.

Ineligible repo
- Did: ran alembic (a library, task 1f607a8e) and kustomize (a build and CLI tool, Run 12) as task repos.
- Reviewer: no quote on record for the repo choice. The Rejected Index calls the alembic reading "Inference, not stated by the reviewer". The kustomize verdict (AutoQC discard, Run 12) is a note in Max's 2026-11-15 state file, not a quote.
- Instead: eligible = an application people deploy and log into. A code fix on a library or tool is Modify, never Operate.
- Now enforced by johto-precheck item 1 (bank entry, eligible, app_type) and item 2 (slot fit). alembic and kustomize are ineligible bank entries.

Wrong model
- Did: ran the lane on Opus 5.5 (alembic runs reached 47 and 67.5 minutes on it).
- Reviewer: "Opus 5.5 instead of Fable 5.2, only 2 real steers"
- Instead: the live lane is Fable 5.2 at High effort. Read the model and effort in the pane before the prompt goes in.

Follow ups that do not count
- Did: sent a nudge while Claude's turn was still running (linkding), described infra that never existed in the lane (healthchecks), and ended with fewer than three counting follow ups. Things Claude already flagged do not count either (Johto rules, live).
- Reviewer: "Only two of your three follow-ups count." and "The message saying you still saw no numbers just asked for results Claude was already running" and "describe a server that was never there, so they are new facts handed over one at a time" and "A run needs at least three counting follow-ups, so this needs a new run."
- Instead: send a follow up only after the turn ends, only for a failure you saw in Claude's own work, inside the prompt scope. Count three before submit.

Operate with no broken state in the lane
- Did: wrote an Operate task whose Initial State was a TLS nginx proxy that did not exist in the lane (healthchecks).
- Reviewer: "Claude's first reply says 'there's no nginx config, .env, or running deployment on this machine, only the Healthchecks source', and there is no seed or script to create it." and "A task like this would need the broken setup actually running in the lane, and the codebase field would need to say where in the repo these settings are read."
- Instead: seed script or compose that starts the broken state. Check it from inside the lane before any Claude spend.
- Now enforced by johto-precheck item 3 (a qualify or check_start receipt is required). The lane side check is still manual.

Scope beyond the prompt, and Task Success that cannot be scored
- Did: follow ups about alerts and CI tests when the prompt was about login. Task Success blamed a missing box (healthchecks). Task Success 3 leaned on a finding that never came up in the run (linkding asset collision).
- Reviewer: "Alerts and the CI tests are extra scope, since the prompt only talks about login." and "'Never tested on the real box' cannot be held against Claude when no box exists, and cert renewal and pinning gunicorn are not in your goal." and "Task Success 3 also partly rests on the cross-user asset collision, which never came up with Claude, so raise it in the next run if you want to score on it."
- Instead: score only what happened in the lane and sits inside the goal. Raise a finding with Claude in the run before it counts toward Task Success.

Repo docs already explain the fix
- Did: chose SITE_ROOT and the proxy header as the defect on healthchecks.
- Reviewer: "SITE_ROOT and the proxy header do break login behind HTTPS, but the repo's own docs already explain that setting."
- Instead: search the repo docs and README for the symptom before research starts. If the docs explain the fix, pick another defect.
- Now enforced by johto-precheck item 4 (fix terms searched in README and docs at the pinned commit, a hit shows file:line, only a recorded Max override passes).

Follow ups drafted by another AI agent, and stray lane text
- Did: a research lane drafted follow ups into NEXT-FOLLOWUP.txt and they were fed in. Research lane text and a tmux send keys line landed in the Fable lane (beszel).
- Reviewer: "That shows the follow-ups were drafted by a separate AI agent probing the lane and fed in from a file, which isn't allowed. Follow-ups have to be your own, from what you see yourself." and "A new run needs your own follow-ups in a fresh lane with nothing else driving it."
- Instead: Max types every follow up himself. Nothing else is attached to the Fable lane: no research lane text, no send keys.

Minutes field higher than the turn times
- Did: wrote 47 in the Claude minutes field (beszel). The turns summed to about 43.
- Reviewer: "The turn times also add up to about 43 minutes, under the 45 minimum, while the field says 47."
- Instead: sum the turn times with johto-lane-minutes, write that number, and it must be 45 or more.
- Now enforced by the pre submit minutes check in `johto_check.py fields` and `submit` (a field above the summed turn times fails, a sum under 45 fails).

Assess goal without failures, Codebase field without files
- Did: the linkding Assess goal said "every failure mode" and the real list sat in the codebase field. The healthchecks codebase field did not say where the settings are read.
- Reviewer: "on an assess task the goal needs the failures themselves with their file and line. Right now it only says 'every failure mode', and the real list sits in the codebase field, so move those findings into the goal as criteria." and "the codebase field would need to say where in the repo these settings are read."
- Instead: the goal lists each failure with file and line, verified at the pinned commit. The codebase field names the files where the behavior lives.
- Now enforced by the pre submit checks in `johto_check.py fields` and `submit`: an Assess goal needs file and line per criterion, and the Codebase field needs at least one path that exists at the pinned commit.

Ineligible or burned repos known so far (add new ones here)
- alembic (sqlalchemy/alembic): library. Task 1f607a8e rejected. Dead as a repo.
- kustomize (kubernetes-sigs/kustomize): build and CLI tool. Run 12 discarded.
- healthchecks Operate on login behind an nginx proxy: the repo is eligible, but its docs explain the fix. Burned for that defect only.
- Repo bank rejects on 2026-11-15 (repo-bank.md on uniclaw): navidrome (tests not green in this env, media server), gotify/server (about 15k lines, not enterprise size), BookStack (tests need MySQL). The AI policy rejects there are now a label only (Max 2026-11-23).
