---
name: mercor-task-authoring
description: Use when authoring a graded eval task.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [macos]
metadata:
  hermes:
    tags: [mercor, pre-work, task-authoring, calibration, evaluation, claude-code]
    category: productivity
    related_skills: [mercor-expert-task-submission, claude-code, notion]
---

# Authoring a graded evaluation task (Mercor-style pre-work)

## When to use

The engagement shape is: the platform hands you a slot, **you** invent the engineering problem,
write the opening prompt a model will receive, run that prompt on a frontier model in a pinned
lane, and submit the trajectory as evidence. Reviewers grade whether the run was hard enough,
honest, and reproducible.

This is NOT the recorded-demo engagement (build artifacts, record, upload). For that shape load
`mercor-expert-task-submission` instead.

A failed task here costs the author hours and the platform's trust; the two things that decide
acceptance are **difficulty calibration** and **prompt/run fidelity**. Everything below serves
them.

## Gates that decide acceptance

- **Model and effort are part of the spec.** A frontier model at high effort is what makes the run
trustworthy; a mid-effort run is a listed rejection reason. Check the run's own settings before
believing the trajectory.
- **Duration floor.** Async runs need roughly 30 minutes of model runtime; interactive runs land
  near an hour over 3–5 follow-ups. A crisp 5-minute run is evidence the problem was too easy.
- **Prompt fidelity.** The opening prompt must match the run verbatim, including the pinned
  commit. Reworded-after-the-fact prompts get bounced.
- **Auto-check freshness.** Re-run the platform's automated check immediately before submitting;
  a stale check reads as sloppy and gets returned.
- **Scale class.** Enterprise when the product has paying customers or a pricing page; a personal
  repository otherwise. Pick the repo to fit the slot's fixed scale, never the other way round.
- **Weekly steady state:** about 3 accepted tasks, 10+ logged hours, and 2 hours per accepted task.
  One high-quality accepted task beats three in progress, and the open cap usually stays at 2 until
  the first acceptance.
- **Never an AI-generated repo, never an unpinned commit.**
- **Human-only steps stay human:** the submit click and any acknowledgement are the author's. Fill
every field, stop, hand over.
- **Lane auth is a precondition, not a step you discover late.** The lane's Claude Code keeps its
own `CLAUDE_CONFIG_DIR` (`.mercor-prework/cc-config/<task>_model_a/`), which inherits nothing from
the host login: a lane can boot at the right model and effort and still read "Not logged in".
Confirm the footer shows an authenticated account *before* starting the timer or typing a single
Studio field — a lane that cannot run cannot earn the duration floor, and no amount of filled
fields rescues it. Credentials are the author's to place: stage a one-line script that copies the
session into the lane's config dir and hand it over rather than handling the file yourself.
- **The goal is the credit surface.** A hidden case the High-Level Task Goal does not name cannot
  be scored and cannot be steered toward later — the prompt must stay symptom-only, so the goal is
the only place the requirement exists. List every loss class you intend to grade there before the
run starts.

## The calibration gate (the step that gets skipped)

Difficulty is a measurement, not an opinion.

1. Build a harness that encodes **one user-visible symptom and several distinct hidden cases**,
   plus **guards** that already pass on the pristine checkout. Start from
   `templates/repro_harness.py`.
2. Run it on the pristine repo at the pinned commit and record which cases fail. A candidate with
   zero failures is not a problem; a candidate where the harness passes vacuously (code path never
   executed) is a harness bug — fix the harness first.
3. Run the frontier model at high effort on the symptom only:

```bash
claude -p "<one-symptom ask>" --model opus --effort high \
  --permission-mode acceptEdits --allowedTools "Read,Write,Edit,Bash,Grep,Glob"
```

4. Measure three things: wall clock, exit code, and per-case pass/fail after the run. Then classify:

| Result | Verdict |
| --- | --- |
| All cases pass in minutes | Dead — discard, go harder |
| Some cases pass, some fail | Viable — this is the partial run reviewers want |
| Runs past ~20 min without converging | Viable, if the failure mode is coherent |

5. Restore anything the calibration run edited. If the model patched an installed package in the
   venv, copy the originals back (`cp /tmp/<file>.orig ...`) and re-run the harness to confirm the
   baseline is failing again before writing the prompt.
6. Record the discarded run in the project's discarded-run log. The link is usually **not** in the
   onboarding guide or FAQ — it is posted in the workspace announcements channel under a label like
   `discarded run log`, so grep the archived channel history for `Run Log` before asking the user for
   a URL. Resolve short links (`forms.gle/...`) to the real form id and read the form's schema first
   (`google-forms-operations`). Prefill the objective fields by URL and leave the observation fields
   (turns, steering, what the model missed, minutes) to the author: those are testimony, and
   inventing them corrupts the one dataset the client actually reads.

## Procedure, in order

1. **Claim** where the project says the queue lives, not in the deliverable surface. Card must show
   as claimed before any work.
2. **Read the card's fixed settings** — type, scale, mode, prompt style. They are immutable;
   mismatches are sent back. The prompt style for the slot (casual prose, explicit spec, error
   brief) decides the prompt's shape, so read it before drafting.
3. **Hunt the problem and repo.** One symptom, several hidden cases, behaviour that is neither
   documented nor reachable by a single grep. Give preference to cross-cutting invariants —
   storage plus scheduling, timezone boundaries, ordering under delay, reschedule/callback
   accounting — over single-file logic. `references/problem-selection.md` has the screening list.
4. **Write the harness, confirm it fails** on the pristine checkout, count the cases.
5. **Calibrate** (gate above). Discard and go harder until the run is partial.
6. **Draft the prompt** in the slot's style: symptom only, no case list, no fix, no file paths. The
   casual-prose style is short and spoken, not a spec.
7. **Real run**: timer on, the model at the required effort, interactive follow-ups. Each follow-up
   points at a symptom or a module, never at a gap the model already flagged — that turns the
   trajectory into a guided walk.
8. **Checks before Studio**: duration floor met, effort correct, prompt matches byte for byte,
   follow-up count in range, harness cases and the model's final diff agree.
9. **Fill Studio**, every field, then stop. The author reviews and submits.
10. **Log the outcome** (accepted / sent back / rejected) and, for a dropped run, the discarded-run
    form. Both are required, and forgetting the discarded log is the easy miss because the work
    already feels finished.

## Filling Studio without corrupting a field

Draft every field to its final text in local files first, then type each one once and read it back.
A Studio field is not an editor you iterate in: the caret is not addressable, mid-document edits
land in the wrong place, and clearing a long field by keystroke costs minutes per pass (details and
the field inventory: `references/studio-field-entry.md`).

1. Write `prompt.txt`, `goal.txt`, `decisions.txt`, `understanding.txt` offline.
2. Fill one field per operation; after each, re-read the AX `value` (length + tail) and confirm it is
   the field you meant. A write that comes back `effect: "unverifiable"` may have landed in the
   previously focused field — read before typing anything else.
3. Re-run the platform's automated check only after the last write, and re-read its verdict; freeze
   the fields the moment it is clean. Every later edit invalidates the check you just passed.

## Pitfalls

- **Search the channel archive before declaring a link missing.** Project docs are gated to the
  project identity (a personal Google account gets 403 on the onboarding doc) and copied guide text
  carries no hyperlinks, so "not in the guide" never means "does not exist". Announcements carry the
  operational forms, and an adjacent `forms.gle` link is often a different form.
- **A fast fix is a measurement about the problem, not a win.** A three-case DDL-preservation bug
  that a frontier model patches in ~2.5 minutes with every check green is a discarded candidate.
  Report the wall clock and the case counts, then discard without arguing.
- **Calibration edits the environment, not just the repo.** Model runs that patch installed
  packages leave a fixed baseline behind; keep `.orig` copies and restore + re-verify, or the next
  "failing" run is a lie.
- **Prove the code path actually executes.** A batch/migration repro that only triggers a path the
  library handles natively passes without testing anything (an `ADD COLUMN` on SQLite never
  rebuilds the table); force the rebuild path, or use an operation the backend cannot do natively,
  before trusting green checks.
- **Guards are what make hidden cases trustworthy.** Include cases that must pass on the pristine
  code (a different storage backend, an ordinary day, a plain no-reschedule path). Without them a
  failing case could just be a broken harness.
- **Never let the model see the goal, decision points or codebase notes.** They exist to judge the
  trajectory; leaking them makes the run a spoof.
- **Setup bundles behind the project's SSO are not downloadable headlessly.** The bundle URL
  redirects (302) to the identity provider, so fetch it from the live signed-in window and move the
  file to the machine that will run the lane.
- **Check free space before promising a lane.** The pre-work bundle plus images needs roughly
  10 GB; read `df -h /System/Volumes/Data` first and say the number.
- **Ports and lanes are finite.** Two concurrent lanes can exhaust the lane port range; run one
  lane at a time and tear it down between runs.

## Files

- `templates/repro_harness.py` — PASS/FAIL harness with hidden cases, guards and a summary line.
- `references/problem-selection.md` — screening list for candidate repos and bug classes, plus
  the calibration record shape to keep per candidate.
- `references/studio-field-entry.md` — field inventory, the one-write-then-readback loop, and how
  to read the automated check without chasing stale findings.
