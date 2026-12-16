---
name: subagent-fanout-operations
description: Dispatch and debug parallel subagent fan-outs.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [delegation, orchestration, subagents, triage, verification, hermes]
    related_skills: [multi-lane-research-orchestration, hermes-agent-operations, hermes-agent-ecosystem]
---

# Subagent Fan-Out Operations

Operating and debugging parallel `delegate_task` fan-outs. This is the lane mechanics layer: how to
brief a lane, how to read a failure, and how to verify a result. For lane *design* (what to delegate,
source policy, observer sidecars) see the user-owned `multi-lane-research-orchestration`.

Templates: `templates/lane-brief.md` is the copy-and-fill brief skeleton that carries the dispatch rules
below into every lane — start from it rather than writing a brief from scratch.

## When to Use

- About to dispatch 2+ independent lanes and want them to land first try.
- A fan-out returned nothing useful, or a lane failed and you are about to retry it.
- A child claimed success on an external side effect and you need to decide whether to believe it.
- Deciding whether to keep dispatching or switch to doing the work inline.

## Max's thin asynchronous orchestration preference

Max's preference is a value-first, subscription-first multi-model team, not a fixed Sol-to-Luna hierarchy. Choose Claude or Sol as the accountable lead for task contracts, routing, integration, and end-to-end completion. For consequential or ambiguous work, ask a strong model from the other family for an independent evidence-backed critique covering user value, implementation risks, and verification gaps. Keep one lead responsible for deciding; use a bounded review round rather than endless model agreement.

Choose asynchronous workers by task fit, verified access, remaining quota, latency, and expected rework. Workers may be Sonnet through a verified Claude subscription-backed route, Luna through a verified Codex subscription-backed route, or DeepSeek through API/token-billed calls within the approved spending budget. Do not confuse subscription-backed CLI/OAuth usage with ordinary API-key billing, silently spend through a paid fallback, or spawn workers merely because tokens remain. Select and verify model/effort pairs for the current task rather than freezing a temporary pairing into global policy. Verify live routing and keep runtime changes separate from drafting the policy. Max explicitly prefers async delegation over the parent doing all substantial work inline.

Dispatch complete briefs once, with scope, proof gates, budget, and stop condition. Continue genuinely independent parent work, then end the turn so background results can be delivered. Never poll a live child or repeat its investigation to fill time. Review completed evidence before accepting results; keep dependent tasks serial, use separate worktrees for independent writers, and do trivial or tightly coupled steps inline. Do not invent extra projects merely to keep workers busy.

## Execution budgets and acceptance

1. **Choose and verify the enforcement mechanism before dispatch.** A time limit in a brief is advisory. Distinguish hard elapsed deadline, inactivity timeout, cooperative wrap-up budget, iteration count, reasoning effort, output-token limit and monetary cap; none substitutes for another. Inspect the installed runtime rather than treating a setting's name as proof.
2. **Use existing controls and task-scoped limits first.** For one-shot Hermes workers, use the supported `--run-budget` and `--max-turns` flags; the run budget supplies wrap-up pressure and bounds some waits, not universal preemption. If a hard stop is required, use a verified process-group envelope with finite TERM/KILL cleanup, partial-output retention and an explicit timeout outcome. The outer bound must cover all attempts, not reset on retries. Detailed CLI procedure: `references/external-cli-agent-lanes.md`.
3. **Keep native ownership authoritative.** Inspect the existing task ledger, owner/claim generation, acknowledgement and recovery tests before adding retry or fencing machinery. A local execution receipt is evidence, not a second task database. Let the parent alone accept completion; reconcile ambiguous external effects and contain the old attempt before any replacement. Never retry merely because a summary is absent.
4. **Verify propagation, not just configuration.** Confirm the child actually receives the intended route, effort and budget. Do not assume a supported constructor parameter is forwarded by the delegation adapter, or pass internal arguments absent from the exposed tool schema. Check a fresh child; already-running children retain their starting contract.
5. **Make review verdicts operational.** Treat BLOCK as a gate: revise the missing contract and obtain re-review before implementation. Keep approval for implementation, activation, external writes and fleet rollout distinct. Do not turn a scoped approval into permission for a blanket migration.
6. **Accept artifacts, not process status.** Inspect actual output, tests and every provider call for the exact session. Exit zero can contain an incomplete audit, a capped run or fallback output. Classify claims as verified, inferred or unresolved, preserve failed lanes in the consolidated report, and never encode untested builder output as a reliable procedure.

## Accepting a worker result

Worker exit code is not task success. A child can exit 0 having done nothing useful (it stopped on a missing input) or exit non-zero after producing good partial work. Judge the artifact, then the process: read the receipt/status, read the actual output file, and re-derive its key values with your own tools rather than trusting copied numbers.

Verify the route from the session id in logs, not the requested flags. Match every `API call #N: model=… provider=…` line for that session and assert one allowed route with no fallback notice; a requested model name or a null fallback config proves nothing.

Foreground containment only: a process-group wrapper with TERM→bounded KILL contains the foreground subtree it spawned. Verify the invocation actually runs in-process (no gateway-owned execution) before claiming a wall-clock deadline. Escaped daemons are out of scope and must be stated as such.

## Cache and snapshot identity

Hash page content, never response envelopes. APIs stamp per-request metadata (Notion's `request_id` changes on every call) so hashing the whole response silently defeats idempotence while every fixture test still passes. Strip volatile keys, test with a fixture that *changes* them between pulls, and assert the second pull is `unchanged` with one generation retained.

Guard publication with an ordering + lock contract: per-page lock across verify→commit, refuse a snapshot older than the published revision, refuse symlinked cache paths, create dirs 0700 and files 0600 with O_EXCL|O_NOFOLLOW temp names. Atomic rename prevents torn files; it does not prevent lost updates.

## Dispatch discipline

1. **Children know nothing of the parent conversation.** Every fact the lane needs goes in `context`,
   including output format, tone, and language. A lane that has to guess will guess wrong.
2. **Read-only lanes need no approval; write lanes need exact paths.** Give a worker the absolute file
   paths it may create, and state explicitly that it must not modify or delete anything else. Vague
   scope is how a worker reformats the one file you had already verified.

   **Scope MACHINE-GLOBAL state, not only files in the repo.** A lane's blast radius is everything on the
   host it can write: global CLI config and credential files (`~/.config/<tool>/`, `~/.aws`, `~/.docker`),
   shell profiles, global git config, cron/launchd, and any file that LATER commands in OTHER sessions read
   as their default. A brief that forbids only "files outside these paths" leaves all of it open, and a lane
   will use a global tool's own login/default-select flow to make its command work: measured, a lane ran
   `stripe login` to reach the account it needed, which rewrote the machine-wide CLI config, added a second
   account profile and switched the DEFAULT project to a different customer's account — so every later bare
   `stripe` command, in every session, pointed at the wrong account, and the lane's own report said nothing
   about it. So: name the forbidden global state by PATH and by COMMAND (`do NOT run <tool> login`,
   `do NOT modify ~/.config/<tool>/`), and tell lanes to pass identity explicitly per invocation
   (`stripe --api-key "$KEY" …`, `aws --profile …`, `gh --hostname …`) rather than selecting a global
   default. Then treat global state as a verification target like any other: record it before dispatch
   (`config.toml` contents, the tool's own `config --list`), re-read it after the batch, restore from the
   tool's timestamped backup if a lane rewrote it, and report which account/tenant/profile the lanes'
   writes actually landed on — that is the evidence the user asks for when they say "use X, not Y".
3. **Never let a lane invent an interface you have already built.** When the code exists, paste the
   real signatures into `context` and freeze that directory: "do NOT read-modify anything in `app/`".
4. **Require a verifiable handle, not a summary.** A lane's final answer is a self-report. Ask for the
   absolute path, the exact command run, and the observed output — then check the path yourself.
5. **Prefer parallel lanes over serial ones, but batch the round trips.** Each lane's work should be
   one self-contained brief; splitting a lane into a conversation is what the parent loop is for.
6. **Budget verification explicitly and reserve a handoff.** Name the required targeted gates, excluded heavyweight suites, and who owns any deferred end-to-end check. Do not omit a necessary safety gate merely because CI omits it. Require artifacts and observed results before optional proof prose. A prompt-only budget is not enforcement, and `delegation.child_timeout_seconds` is an inactivity setting, not a fixed wall-clock kill. Allow commits/pushes only when the publication contract authorizes them; otherwise preserve the green files and report their exact state.
7. **A brief's premise is a claim, not a fact — measure the live state BEFORE dispatching, and
   re-scope any lane whose premise turns out to be dead.** Task briefs arrive asserting current state
   ("that page ranks for the money query", "301 the old URL into the new domain", "nobody is on the
   registry"), and the search snippets or dashboards they quote are frequently stale. One
   `curl -sS -o /dev/null -L -w '%{http_code}'` per asserted URL, plus a served-HTML grep for the
   claim's own subject, usually settles it in seconds. When the premise is dead, the lane that would
   have "fixed" it must be dropped or re-scoped rather than dispatched, and the user gets the status
   codes instead of an executed instruction — executing it anyway creates the change the user cares
   most about avoiding, and reviewing work built on a dead premise costs more than the measurement.

   A second and worse premise class: **a premise about WHAT THE SUBJECT IS**, not what state it is in.
   A brief that mischaracterizes the entity ("a consent-led massage practice" for a business that is
   actually education + content + referral) produces lanes that all SUCCEED — well-sourced, correctly
   executed, confidently cited work about the wrong thing, with nothing in the output to flag it. The
   failure is silent and it lands last: the user corrects the premise only after the recommendations
   are already built on it, and every lane's output has to be re-read against the real subject.
   Measure identity against the subject's OWN self-description before writing the brief — the site's
   `llms.txt`, its meta description, the about page, the README, the product's own copy:
   `sed -n '1,45p' <repo>/site/llms.txt` settles what a business actually does. That beats inferring
   the subject from its domain name, its keyword list, or a previous session's summary — and it
   matters most when the lanes' output is positioning or category advice the user will act on.

8. **Name the publication gate, or the lane will pick one — usually `main`.** A brief that says "add
   the workflow" and stops there licenses a direct push: a lane committed a CI workflow on its own
   branch and pushed it straight to `main` with no PR, leaving the branch and a worktree behind. Say
   which it is — commit to a named branch and stop, or open a PR — and for anything touching CI,
   deploys, or shared config, require the PR. A lane inherits the local git identity, so its commits
   look like the user's; "I did not see that commit land" is what happens when you forget who was
   running.

9. **One lane, one worktree, one branch. A lane sharing a tree with a sibling CANNOT produce
   evidence.** Two lanes briefed into the same worktree on the same branch makes every gate result
   unassigned: the second lane ran the project suite against a tree containing the sibling's
   UNCOMMITTED files, so its "459 passing" was not evidence for its own commit, and a bare
   `git add -A` in either lane would have swept the other's files into it. Cut each lane its own
   `git worktree add <path> origin/main -b <branch>` even when the lanes are meant to end up on one
   branch. If they must share a tree, plan to re-run every gate on a clean checkout at integration,
   and verify each commit's own contents rather than its report:

   ```bash
   git show --name-only --format= <sha>   # must be exactly the paths that lane was allowed to touch
   git ls-remote origin <branch>         # the sha the lane claims is really pushed
   ```

   Treat a lane's gate output as suspect the moment you learn its tree was shared — a self-report
   about a shared tree is a claim about the tree, not about the commit.

   **Cut each tree from the CURRENT remote tip, not from wherever the checkout happens to sit.**
   `git fetch origin` first, then `git worktree add <path> origin/main -b <branch>`. A live checkout is
   routinely parked on a dirty feature branch and BEHIND `origin/main` by commits that touch the very
   files the lanes were briefed to edit (measured: the checkout sat two commits back, one of which had
   just added the component a lane needed) — a worktree inherits that staleness silently, and the lane
   then "creates" a file that already exists upstream. Then make the fresh tree runnable WITHOUT a
   reinstall by symlinking the checkout's dependencies, at the repo root AND at each package subdir:

   ```bash
   git worktree add /path/Projects/.worktrees/<name> origin/main -b feat/<lane>
   ln -sfn <main-checkout>/node_modules <worktree>/node_modules
   ln -sfn <main-checkout>/<pkg>/node_modules <worktree>/<pkg>/node_modules
   ```

   This is also the cheap fix for the worktree disk blowup below (N trees × `node_modules` × `.next`),
   and it holds only if lanes never install: forbid `npm install` / `pip install` in the brief and tell
   the lane to STOP and report when it thinks it needs a package. **Prove the environment yourself
   before dispatching** — run the repo's fastest existing spec for that area inside one fresh worktree
   (`PLAYWRIGHT_SKIP_WEBSERVER=1 npx playwright test tests/api/<existing>.spec.ts`) and put the observed
   pass count in the batch. An environment you have not run once is one every lane pays to discover.

10. **Compute the expected answer YOURSELF before briefing a counting, classification or audit lane.**
    Run the same measurement on the same input in the parent, then hand the lane the number you got:
    "I measured 140; report what you get and reconcile any difference rather than silently choosing."
    On a classification task the two numbers WILL differ when the lane uses a looser pattern, and that
    difference is the whole value — it surfaces the rule disagreement instead of hiding it inside a
    plausible-looking total. Measured here: the parent's precise rule said 140 excluded, the lane's
    reported 142; reconciling it recovered a third, legitimate rule the parent had missed. Two more
    habits that belong in the same brief: **name the near-miss that must NOT match** (state the known
    false-positive case and require a test asserting it survives — a directory whose NAME contains the
    match term while holding real content is the classic trap), and **require the count to be reported
    with its input** (which file, which revision) so a disagreement is diagnosable rather than
    arguable.

11. **Brief a REMOVAL as a reversible, reviewable filter — never as a delete.** When the ask is
    "remove these N items", do not let the lane destroy the source: require a generated exclusion file
    (item -> reason) consumed by the existing build, so the change is one file edit from being undone,
    and forbid the destructive primitive by name in the brief. Then require the lane to PROVE it did
    not destroy anything — grep its scripts for the write calls (`DeleteObject`, `PutObject`,
    `CopyObject`, `rm -rf`) rather than accepting "nothing was deleted" as a claim. A removal that
    edits a derived artefact also drags its siblings: when a generator emits several files, an
    exclusion that changes the count leaves the generated facet/summary files stale and contradicting
    the catalogue, so scope those as part of the deliverable instead of being surprised by them in the
    diff.

12. **For a VISUAL requirement, brief the forbidden IMPRESSION — then look at the render yourself.** A lane
   can satisfy the letter of a brief and miss the intent: told to remove a control that read as a tab
   switcher, a lane deleted the tablist component outright and replaced it with anchor links whose active
   item still carried a highlight — the mechanism was gone, the property was still set, and the render
   still read as "one of these is selected". So write the constraint as the appearance the user must not
   see ("nothing may look selected or highlighted relative to its siblings"), and require a test that
   asserts the candidates are **INDISTINGUISHABLE** rather than merely different — equal computed paint
   between siblings is testable; "there is no active style" is a promise, not a test. Then inspect the
   produced render yourself: a lane's "I looked at the screenshots" is a self-report about an image it may
   only have measured geometrically. Ask for the crop it inspected by name, read it, and when the change
   is one line read the primary file too — the removed concept can survive as a single surviving prop.

13. **Enumerate every path in a brief as a LITERAL — angle-bracket metavariables are refused at
    dispatch.** `delegate_task` rejects a brief containing an unexpanded template marker
    (`<one file per template>`, `<path>`, `<branch>`) with `Task N goal contains an unexpanded template
    marker ... Substitute the real value before calling delegate_task`, and NOTHING in the batch
    dispatches. Spell each file out in full, and repeat the same literal list in every lane's `context`;
    where a lane's file set is genuinely open-ended, name the DIRECTORY plus the naming rule instead of
    a placeholder. Patching the rejection by softening the list re-introduces exactly the ambiguity the
    guard exists to catch.

14. **For 3+ lanes that share the same background, write that background ONCE to a file and point every
   lane at it.** Repeating a 2-4k-token blob of constraints, tooling and output contract inside each
   child's `context` multiplies cost, and hand-copied variants drift so two lanes answer to two slightly
   different contracts — including two different definitions of the deliverable. Write
   `<workspace>/RESEARCH_BRIEF.md`, open each lane's goal with `Read <abs-path> FIRST`, and keep the lane's
   own goal to the one question it owns. Two clauses make it hold: number each lane's deliverable by the
   item it answers (`research/NN-<part>.md`) so results map back to the task's job list instead of becoming
   orphan documents, and require the lane to write that FILE before its summary, so a context cap or a
   failed final call loses the summary rather than the work. Scope this to READ-ONLY research fan-outs: a
   write lane's forbidden paths, allowed commands and publication gate still go in its own `context`
   verbatim, and no lane may edit the shared contract that governs its siblings.

   Two integration costs land on the parent, and both are cheap to prevent and expensive to fix.
   **Numbering is a dispatch-time allocation, not a cleanup.** `research/NN-<part>.md` is only unambiguous
   if the parent assigns each lane its number IN the brief; three lanes writing into one directory
   unprompted each claimed `NN-29`, and the fix is a renumber plus a sweep of every cross-reference inside
   the moved docs, in the index/README, and in the caller's own commit messages and notes. Put the exact
   file path including its number in every brief, and give each lane a namespace (its own subdirectory)
   when the names cannot be pre-allocated. **And put the media ignore rules in place BEFORE dispatching
   capture lanes.** Frame dumps, screenshots, OCR crops and downloaded clips are gigabytes, and a later
   parent-side `git add -A` commits all of it: measured, one bulk add put 1.7 GB of extracted frames into
   history and took `.git` to 4.5 GB. Untracking does NOT undo that - the blobs stay reachable in history
   and only a deliberate rewrite removes them - so keep capture output in a directory that is ignored by
   construction, add any missing ignore rule before the batch, and after the batch commit only the TEXT
   the lanes produced.

15. **Pass the CAPABILITY, not the secret: a child can fetch its own credentials from the host store.**
    `context` is copied into every child, into each child's summary, and into its transcript, so a key
    pasted into a brief leaks into three places a key never needs to be. Give the lane the exact
    retrieval command instead, plus the rule that no value may be printed or written to a file:

    ```bash
    cd /tmp && export KEY=$(doppler secrets get <NAME> -p <project> -c dev --plain)
    ```

    Children run on the same host as the orchestrator, so this works by construction - and it is the
    only shape that survives a lane summary being quoted back into a later session. Name the specific
    secret names the lane may read rather than "the secrets", and re-read its transcript afterwards for
    the value's prefix if you have any doubt it honoured the rule.

16. **A lane that can SPEND needs a numeric cap, a per-call log, and a no-accounts clause.** Provider
    APIs are the one resource a lane can exhaust irreversibly - a generation charge has no rollback, and
    a batch of four lanes pointed at the same paid endpoint is a bill nobody approved. Write the cap as
    a number in the brief ("hard cap 12 USD across ALL generations"), require one line per paid call in
    the report (model, seconds or images, estimated cost, running total), and close the obvious
    workaround by name: "do not create any accounts; if a route needs one we do not hold, say so and
    move on". Add the free-first instruction too - exhaust what the held keys already reach before
    spending anything - and read the running totals as they land so the batch can be stopped early.

17. **Cut lanes against a scope you MEASURED this session, never one you remember.** Lane count is
   downstream of the target set, and the set is almost always larger than the version in your head —
   a fan-out sized for the four targets you can name ships against the eight that are installed.
   Enumerate on the box with one command and paste the output into the batch plan before briefing
   anything (`for c in claude codex hermes opencode gemini; do command -v $c; done`, `ls -d ~/.<tool>`
   per config home, the hosts in the fleet file, the repos in the workspace). Then state which targets
   are OUT and why — no hook surface, no access, out of scope by decision. A target omitted silently is
   a hole no lane's green result will surface, and the user finds it after the work is built.

18. **A review lane is a bounded lane with a real verdict.** Honor the requested reviewer; prefer another model family when it adds independent judgment and fits verified access/budget. Send the artifact and its grounding evidence, not the entire repository. Run substantial reviews asynchronously with a finite envelope and collect the output after completion; never relaunch a live reviewer to see whether it finishes. Preserve the verdict, apply its findings, and obtain re-review after a BLOCK. Record exactly which implementation, activation or write scope was approved.

19. **"Thin orchestrator" is a contract about the PARENT's behaviour, not the children's.** When the user
   says to stay thin, they mean: one complete brief, one dispatch, one report per completion — not a
   parent that keeps reading the repo, diffing prompts, and steering. Every extra steer re-pays the
   child's recon in the parent's context, which is the exact cost the instruction was trying to avoid.
   So put ALL requirements in the first brief. If a requirement genuinely changes after dispatch, send
   ONE steer, or dispatch a finisher lane against the child's branch — never a running commentary. And
   do not open the files yourself "just to verify" the child's premise: if the premise is worth checking
   before dispatch, check it BEFORE dispatch (item 7); after dispatch, the verification is reading the
   child's evidence when it lands. The tell that you have broken the contract is a transcript where the
   parent's tool calls outnumber the children's reports.

20. **A child that can pause or disable scheduled work must restore it, and the parent must verify the
   ESTATE's flags after every batch.** A lane briefed to "pause conflicting jobs while you test" will,
   if it is killed or times out, leave those jobs disabled — the test passes and the estate is silently
   half-off. Two habits fix it: brief the pause as a recorded diff (dump the enabled flag of every job
   before touching it and write that snapshot to a named backup), and after the batch, diff the live
   scheduler state against that snapshot yourself:

   ```bash
   # the child's own backup names the file; otherwise use the newest pre-batch copy
   python3 - <<'PY'
   import json, os
   old = json.load(open(os.path.expanduser("~/.hermes/cron/jobs.json.bak-<pre-batch>")))
   new = json.load(open(os.path.expanduser("~/.hermes/cron/jobs.json")))
   f = lambda d: {j["name"]: j.get("enabled") for j in (d if isinstance(d, list) else d["jobs"])}
   for n, was in f(old).items():
       if f(new).get(n) != was:
           print(f"{n}: before={was} now={f(new).get(n)}")
   PY
   ```

   Restore by setting the flag back and writing atomically (temp file + `os.replace`), then **reset any
   `next_run_at` that is now in the past to its next natural slot** — re-enabling a job whose next run
   was two hours ago makes the scheduler fire it immediately, and several restored jobs firing at once
   contend for the same lock or browser, which is how a careful restore becomes an incident.   Verify by
   re-reading the file and printing name/enabled/next_run_at. For a child run against a
   shared resource (a logged-in browser, an API lease), also confirm no orphan process or lock survived
   it — the disabled flag is only the visible half of an interrupted lane's residue.

   **A single live mutation run is not a fan-out — do it in the parent.** When the task is one stateful
   sequence against shared infrastructure (a browser sweep that clicks on the user's real account, cron
   surgery on the scheduler file, a send loop), delegating it buys nothing and costs a turn that can be
   killed mid-action: an interrupted child leaves the account half-swept, the flags half-flipped, and
   no report. Run it backgrounded ON THE HOST (`nohup … &` writing its own log/ledger), poll its own
   counter file, and fix what you find between polls. "Thin orchestrator" governs multi-lane
   research/implementation fan-outs, not the operator's own single long-running command.

## Lane failure triage

Run this in order. Do not re-dispatch before step 2.

1. **A lane that fails in seconds is not a task failure.** Wrapper-level errors such as
   `Final answer does not satisfy the declared output_schema` mean the child never produced an answer
   at all. The real cause is underneath the wrapper error.
2. **Read the lane's live transcript.** One append-only log per task:
   ```
   ~/.hermes/cache/delegation/live/<delegation_id>/task-<n>.log
   ```
   Find the `final | status=failed` line; it carries the provider's actual message — credit
   exhaustion, auth failure, rate limit, unknown model id. The parent-facing error rarely does.
3. **When every lane in the batch failed identically, the fault is shared infrastructure, not the
   briefs.** Do not rewrite the briefs. Fix the shared cause, and while it is broken do the work
   inline rather than idling. A dead provider is a reason to change lanes, not a reason to stop.
4. **Only after the cause is known**, either repair it or re-brief the lane against a healthy path.
5. **A `status=timeout` lane may already have SHIPPED.** A timeout that lands during final verification
   is not proof of success or proof that nothing happened: edits or external effects may already exist. Before
   re-dispatching, reconcile actual artifacts and external state; accept completion only after the required proof. Check the branch and pipeline (`git log --oneline origin/<branch>`, `gh run
   list`) rather than the lane's status. When the timeout swallowed the summary, reconstruct the
   findings from the transcript's own `think`/`assistant` lines and tool calls, then verify the results
   yourself — re-running the lane throws away work that is already live.

   The work may also be sitting **UNCOMMITTED** in the lane's own worktree, in which case `git log` on
   its branch reads as though nothing happened. Run `git status` there before concluding anything, and
   find the tree with `git worktree list` — a lane frequently creates it as a **sibling directory
   outside the repo root**, so the path you expected may not exist. When it is missing, the tail of the
   lane's log names the tree it built in (the typecheck/build lines carry the absolute path). Then:
   commit what is on disk (excluding `__pycache__`), `git rebase origin/main` — a lane's base is stale
   by the time it dies, so its HEAD is regularly a DIFFERENT agent's older commit and
   `origin/main..HEAD` reads empty — re-run the lane's own gates plus a runtime probe, and push. Two
   timed-out lanes were cleared this way in minutes each; a re-dispatch would have re-paid their whole
   recon and could have clobbered correct work.
   6. **A lane killed by a provider/connection error has usually already written its files — re-brief a
      FINISHER, never restart.** Inventory the artifact before dispatching anything: `git status
      --porcelain` plus the paths that lane owned, and its transcript's last successful action. A batch
      that dies identically leaves partial trees in several lanes at once — one with its pages written
      and the gates not yet run, another with `server.js` patched but no route, no tests, no docs. Open
      the replacement brief with that inventory: a previous worker died on a network error, here is what
      exists, read it line by line, keep what is correct, finish the missing pieces (the file it never
      reached, its tests, its docs, the proof run), do not rewrite working code — and require it to
      report what it changed versus what it inherited. Restarting from scratch re-pays the whole lane's
      recon and can clobber work that was already correct; finisher briefs cleared three dead lanes in
      minutes each. For a CAPTURE lane (downloads, frame extraction, OCR, page sweeps) the partial
     inventory IS the expensive half: a dead capture child leaves the media on disk (e.g.
     `research/refs/<id>/` with frames, crops, `frames_text.json`, a flowed transcript) while the
     write-up never happened. Open the finisher brief with those exact paths and forbid re-fetching,
     and require the finisher to write its deliverable file BEFORE its summary, since the next
     timeout takes the summary and leaves the files. Re-downloading a tutorial's frames to re-learn
     what one grep of the saved OCR already says is a pure waste.
   7. **The batch's failure notice arrives AFTER the files do.** Inspect the worktree before concluding a
      dead lane produced nothing, and do not read its killed background processes (a local server, a
      deploy) as evidence about its files — check the tree, then decide what to re-dispatch.

8. **After you STOP a lane, verify the irreversible step did not happen — against the TARGET SYSTEM,
   not the transcript.** An interrupted lane's log shows where it was, not what landed: "its last
   visible action was writing a payload file" does not prove the POST was never sent. Query the
   target directly (the API's list endpoint, the DB row) and compare the specific field the lane
   would have changed — a row that is still `dockerfile` after a lane meant to convert it is the
   evidence, and nothing in the transcript gives you that. Then inventory and remove the lane's
   non-file residue: branches, registered worktrees, temp payloads. Before deleting a branch, prove
   nothing is lost — `git rev-list --count origin/<base>..<branch>` must be 0.

9. **A lane that dies with a STORAGE or DB-write error is a host failure, and it takes the whole
   batch with it.** `the turn was stopped because session storage could not be written` is ENOSPC
   on the host's `state.db`, not a corrupt database: check `df -h` on the data volume before
   touching anything Hermes-level, and re-check it before re-dispatching, because at full capacity
   the replacement lane dies identically — re-dispatching into the same full disk is the same bug
   twice. The orchestrator is usually part of the cause: N worktrees each carrying `node_modules`
   and `.next` is tens of GB, so clear the reinstallable space first (package-manager store prune,
   worktrees whose branches already merged, your own scratch) while keeping the `node_modules` of
   any lane running right now. Once the host is healthy the failure was environmental — re-run the
   lane, do not rewrite its brief. And because such a kill can take siblings silently, confirm what
   is still alive with `delegate_task action='list'` instead of waiting for results that will never
   arrive. Cleanup and capacity procedure: `macos-storage-and-volume-ops`.

## Budget-bound lanes: the cap is neither a failure nor a success

A deep lane can end `status=completed` with `exit_reason=max_iterations`. That is a
TRUNCATED lane, not a delivered one: the model hit the iteration ceiling, its summary
carries an ordered "remaining" list, and the working tree is usually left uncommitted.
Read it as an unfinished unit and triage it like one.

The authoritative outcome is not in the transcript. `~/.hermes/cache/delegation/live/<id>/task-<n>.log`
truncates the summary on its `final |` line and clips tool results with `(+N chars)`.
The full per-task summary and its telemetry live in `state.db`, table
`async_delegations`, keyed by **`delegation_id`** (there is no `id` column):

```bash
sqlite3 "file:$HOME/.hermes/state.db?mode=ro" \
  "SELECT delegation_id, state, datetime(dispatched_at,'unixepoch','localtime'),
          datetime(completed_at,'unixepoch','localtime'), length(result_json)
     FROM async_delegations ORDER BY dispatched_at DESC LIMIT 20;"
```

`result_json` carries `api_calls`, `duration_seconds`, `exit_reason`, `truncated`, the
model, and token totals per task. Observed `exit_reason` values: `completed`,
`max_iterations`, `timeout`, `error`, `interrupted`. Run `scripts/lane-audit.py` (this
skill) instead of hand-typing the queries — it merges the DB record with a tool-call
histogram and the repeated-signature count.

Determine liveness from the dispatch/process handle and the native ledger together. Transcript mtimes show recent activity only; a quiet log is not proof of death, and a recent log is not proof that its process still runs. For asynchronous children with completion delivery, do not poll transcripts to wait for results; perform independent work and yield the parent turn.

### "Raise the cap, or is it cycling?"

Answer with measurements, in this order:

1. **Identify the actual bound from its receipt and configuration.** Separate elapsed deadline, inactivity expiry, provider failure and iteration truncation. Do not compare total duration with `delegation.child_timeout_seconds` to infer a hard wall; ongoing progress can keep an inactivity timer alive.
2. **Is it looping.** Compare total tool calls against DISTINCT work: count patch calls
   by target file, repeated identical command signatures, results containing
   `"no_change": true`, and hard errors. Tens of distinct patches, a stable file list,
   and a low repeat/fail count is budget-bound. Repeated identical failing invocations
   with no new artifact is the cycling signature.
3. **What the final actions were.** Staging a BEFORE/after pair, writing a negative
   control, or re-reading a fixture right before the cut means it died in the final
   verification step, not in a retry loop.
4. **Where the work actually stands.** Check `git log`/`git status` in the repo it
   edited — a capped lane's "nothing has been staged" is frequently already false by the
   time you read it, because the orchestrator or a sibling lane finishes and commits the
   tail minutes later.

Then pick the lever:

- **Raise a task's iteration allowance only after measuring useful distinct progress.** Keep a separately enforced elapsed budget and provider-call allowance; an iteration is not a fixed number of seconds or API requests. Preserve partial artifacts and a remaining-work handoff before any bound.
- **Reserve the tail for proof and handoff.** Have the worker write artifacts before its final summary, run the required targeted gates, and commit/push only if authorized. Do not increase every worker's allowance because one lane was truncated.
- **Scope the raise against the fleet, not one lane.** Ordinary lanes finish well inside
  the default; generally only multi-file code-change lanes bind. Sample several lanes'
  `exit_reason` before changing a global default.
- **A raise applies to lanes dispatched after it.** A lane already running keeps the cap
  it started with — never promise the live lane will benefit.

## Repairing a dead provider

Config changes are a CLI operation, not a file edit:

```bash
# Hermes blocks direct agent writes to its own config by design
#   -> "Refusing to write to Hermes config file"
hermes config set delegation.provider <name>
hermes config set delegation.model <model>
hermes config get delegation.provider          # verify
```

- List the target provider's real model ids before choosing, and prefer the stronger model for lane
  workers doing implementation.
- Back up the config file before a manual edit, and prefer `hermes config set` regardless.
- Verify activation using a fresh child and the exact session's full provider-call trace. Do not assume a running gateway reloads every setting or that a written value updates an in-flight child; avoid a restart unless the installed runtime actually requires one.

## Target-list fan-outs (N hosts, N homes, N repos)

When every lane does the SAME operation against a different target (a host, a config home, a repo checkout), the fan-out is a rollout, not N investigations:

1. **Write ONE idempotent script first, then make every lane run that identical invocation with its own target.** Lanes hand-editing the same class of YAML/JSON independently reflow files, disagree on key paths, and flip-flop values when targets overlap — and you lose the ability to diff. The script takes the target path as a flag, backs up before writing, skips already-correct values, and self-verifies.
2. **Tell each lane to run the tool with the TARGET's own interpreter/environment**, not the parent's, so the target's own library resolves the target's config. Paste the exact command line into `context`; do not let a lane improvise it.
3. **Require the verify-only re-run as the lane's evidence.** A lane's "enabled on host X" is a claim; the same tool re-run with `--verify-only`, or the target's own status command, is evidence. Ask for the raw trimmed output, not prose.
4. **Stagger overlapping writers.** If two lanes (or another live session) can touch the same file, serialize them or give that file a single owner, then re-verify afterwards — a concurrent writer can silently undo a lane's edit between its write and its report.
5. **Verify the highest-risk child claim yourself before reporting success.** Re-run the lane's tests, read the diff, or query the target directly. Cheap, decisive, and lanes' summaries are self-reports.

## Coupled lanes: shared artifacts, sequencing, handoff

Lanes stop being independent the moment they share a file, a generated artifact, or a config. Rules for a multi-lane implementation split:

1. **A lane that depends on another lane's in-flight output cannot start on a frozen interface alone.** A written contract is not enough when the dependent lane's *proof* is produced by the upstream tool — a baseline fixture is whatever that tool emits. Make the upstream lane's FIRST deliverable a runnable skeleton (argument parsing, exit codes, report schema, a no-op path) and gate the dependent lanes on that landing. Everything after the skeleton genuinely parallelizes; before it the dependents can only write unverified wiring that diverges from real behaviour at merge time.

   **When the skeleton CANNOT be committed — no push consent, or the lanes run in their own worktrees
   cut from `origin/main` — decouple with an OPTIONAL require instead of a shared file.** Freeze the
   interface in the brief and let the dependent lane load it defensively, with today's behaviour as the
   fallback, so it can prove itself green before the upstream module exists:

   ```js
   let tpl; try { tpl = require('./utils/email-templates'); } catch { tpl = null; }
   if (!tpl) { /* current plain-HTML body; log a warning */ }
   ```

   Two conditions make this safe rather than hand-waving: the fallback must be what the system does
   TODAY (so a missing module degrades instead of breaking), and the lane must test BOTH branches. What
   it does not buy is merge-time certainty — a fallback that never fires in the lane's own tree is
   exactly where divergence hides, so re-run the dependent lane's spec on the merged tree at
   integration before believing the wiring.

   **At integration the SEAM is the test, and every dependent-lane spec was written against its
   sibling's ABSENCE.** Two habits follow. Rewrite any spec whose expectation is "the upstream module
   is unavailable" so it FORCES that state (a sandboxed require) instead of asserting a condition the
   merge removes — left alone it keeps passing while describing something that is no longer true. Then
   run one probe with the REAL modules on both ends, calling the consumer's entry point and reading each
   call site against the frozen parameter shape. Measured at one merge: the consumer handed over
   pre-rendered `{subject, html, text}` where the frozen interface required `{templateId, data}`, the
   producer answered `{ok:false}` without throwing, and the consumer logged "queued" for mail that never
   sent — invisible from inside either lane's own run.
2. **A shared artifact has exactly one owner: the orchestrator, at integration.** When N lanes each "keep a copy" of the same vendored file across N repos you get N revisions, and a drift check that fires on staleness dressed up as drift. Let the upstream lane own the canonical copy, then place copies into consumer repos in a single integration step with one recorded hash. Dependent lanes reference the path and never copy the file.
3. **Config that changes strictness is not a lane decision.** Lanes run the shared tool in report-only mode for their whole span and leave promotions to integration, recorded in a hashed config that the drift job compares — otherwise two repos run an identical script at different severities and nothing detects it.
4. **A lane whose files are blocked on a user decision must not also produce a competing edit of those files.** Give it the unblocked files now, and hand it the blocked ones as its first action after approval. Two lanes editing the same two files get reconciled by hand at integration otherwise.
5. **The handoff must be re-runnable, so it must carry SHAs.** Require `git rev-parse HEAD` AND the base SHA the worktree was cut from, plus an explicit statement that every proof re-runs from that SHA with no lane-local state (no untracked fixture left behind, no env edit, no cached artifact). The base branch can move under a worktree while a lane runs, so a proof without its base SHA is not evidence.
6. **Keep implementation worktrees off `/tmp` on a machine that sleeps.** Reaped temp dirs leave `.git/worktrees` entries pointing at nothing and make `git worktree list` lie. Use a stable path under the project, and put `git worktree prune` in the integration checklist either way.
7. **A lane's write-up of work it did not do is a draft, not a record.** Status pages, brain pages and handbooks about the shared system must be rewritten at integration from what the lanes actually produced, or the plan's intentions get filed as the outcome.
8. **Integrate by the lane's EXPLICIT file list — never copy or merge its worktree wholesale.** A worktree reused across batches keeps the revisions it was cut with, so it still holds files an earlier lane already shipped, and a bulk copy silently reverts them (a re-used lane handed back pages a previous batch had already landed and verified live). Take the file list from the lane's report, copy file by file, and check each base before copying: `git show <base>:<path> | diff - <path>`. Where lanes and the orchestrator share one repo, give the orchestrator sole ownership of the cross-cutting files (sitemap, index, manifest, baseline fixtures) and have lanes return only their own content files — otherwise two lanes each "update the index" and the second overwrites the first. A server's ROUTE REGISTRATION TABLE (the import block plus the route branches in a `server.js`-style dispatcher) is exactly this class of file: with N lanes each adding one endpoint, N-way conflicts on a single dispatch file are guaranteed, so forbid every lane from editing it, have each RETURN the exact snippet plus the line numbers it belongs near, and register them all yourself in one pass at integration. Remember what that costs: an unregistered route is a **404 in production**, so a lane correctly forbidden from registering its endpoint has shipped nothing in the running system yet, no matter how green its tests are — wire it, then verify the route exists in the deployed artefact before telling the user it works. **Registering is only half the wiring, and the second half fails differently.** A dispatcher imports its handlers in a list that is SEPARATE from its route branches, so adding the branch for a new handler while leaving the existing `import { … } from './src/<module>.js'` line untouched leaves the symbol undefined at its own call site: the path resolves, then throws, and the route answers **500 `<name> is not defined`** rather than 404. Three states, and the symptom names the one you are in — path absent = 404, path present with an unimported symbol = 500, both present = live. So after registering, grep the dispatcher for the SYMBOL and not merely the module, and read a 500 on a single endpoint as an import-list bug before you go looking at sessions, CORS, or entitlements. The generalizable shape: a symbol consumed in one file and exported from another needs BOTH sides edited in the same change, and no unit test of the exporting module will catch the missing side.
9. **Land multi-build work as a STACK, never as replacements.** With N lanes on one repo, each becomes its own PR against the base, and each later PR rebases onto the previous one as it lands — never force-push, never close an earlier PR to make room, never rewrite a branch another lane's work sits on. That is what "built on top of each build so nothing is lost" means operationally: a pushed build is history, so the rebase target moves forward and the diff of the newest branch shows only its own files. When you hand a lane its file list, also tell it the sibling branches exist, so it does not "clean up" a file it believes is stale. Mechanical procedure for this rule — surface partitioning, rebase order, conflict-by-intent, the shared-runner queue, and how to verify the landed stack — is in `references/stacked-lane-pr-merge.md`.

   **Do not rebase a branch that contains a merge commit; check ancestry and push instead.** When a lane's slice is a hotfix off a moved base, the reflex is `git rebase origin/main` — but rebasing replays commits rather than merging, so a branch that already carries a `--no-ff` merge loses that merge's shape and conflicts in every file the merge had integrated by hand, re-litigating conflicts that were already resolved correctly. Test ancestry first and let it decide:

   ```bash
   git merge-base --is-ancestor origin/main HEAD && echo "base is already contained — plain push"
   git rev-list --left-right --count origin/main...HEAD   # only when that is false
   ```

   A true answer means the branch already contains everything on the base, so it can be pushed as-is with nothing to replay — and a branch built on top of a landmined base is exactly this case. Only when the base has moved beyond the branch is a rebase (or a merge) the right tool.

10. **Before MOVING an interface — a route, an endpoint, a component — grep the test tree for the path and let the blast radius choose the method.** A move that looks like a rename is often a restructure, and the specs that drive the old path are the thing that tells you which. `grep -rn 'goto("/members")\|href="/members"' tests/ app/` answers it in one call: a handful of literals is a rename to fix in the same change, while references scattered across fixtures, fixtures-of-fixtures and assertions mean you are restructuring and should expect to re-derive the expectations, not just the strings. Then decide the URL contract EXPLICITLY and say which you chose, because the two options differ in kind, not degree: **one canonical URL plus a redirect** (correct; costs a hop, keeps one page indexable) versus **two live routes rendering the same component** (cheap, breaks nothing, but you have just created duplicate content and a second thing to keep in sync). Choosing the second because it avoids touching specs is a decision to make out loud — never a silent side effect of not wanting to edit tests. And when the blast radius includes ANOTHER lane's specs, that is a coordination problem for the orchestrator, not a reason to leave both routes live by default.


   when the blast radius includes ANOTHER lane's specs, that is a coordination problem for the
   orchestrator, not a reason to leave both routes live by default.

11. **Before fanning out builders, make the PLAN name each lane's files, and serialize any two
   lanes that share one.** A plan that settles the design but not the file ownership hands you N
   lanes editing the same component: two half-applied features and a conflict nobody owns. Require
   the planning lane to emit a per-lane file list PLUS the files two lanes both touch (the
   coordination point), then dispatch only the lanes whose lists are disjoint this round and hold
   the rest until the shared file lands. Where two lanes must touch one file, that file is a
   serialization constraint, not a merge to resolve later; where one lane's file set is a strict
   subset of another's, run the smaller one first. A PLAN-ONLY lane that writes no product code is
   safe to run concurrently with builders regardless of the map — that is how you keep a design
   round-trip off the critical path. Fan out the breadth that survives this check and no more: two
   lanes that cannot collide beat four that can.

## External CLI agent lanes (backgrounded agent CLIs)

When the lanes are external agent CLIs running as background shell jobs rather than `delegate_task`
children, arrange terminal completion notification and durable per-lane receipts explicitly. Do not assume native delegation delivery exists for an arbitrary background shell job, and do not interpret a completion notification as artifact acceptance.

1. **Smoke-test each CLI with a trivial prompt before dispatching the real brief.** A lane that is out of
   quota, off entitlement, or unauthenticated dies in the first second - and with its output redirected
   that is indistinguishable from a lane that is still thinking. Four lanes dispatched, three dead, and
   the batch still reads "completed".
2. **One log per lane, with the exit code appended INTO that log:**
   `cmd > lane.log 2>&1; echo "EXIT $?" >> lane.log`. Then read the exit code before interpreting an
   empty log - a `0` with no output is a lane that ran and said nothing; a `1` is a lane that died.
3. **Log size is not liveness.** Agent CLIs buffer the entire answer until exit, so a 0-byte lane log is
   normal mid-run. Judge progress by artifact files on disk and process state, and never re-dispatch a
   lane that is still running.
4. **Name the fallback agent up front, and re-dispatch the SAME brief to it.** The brief (goal,
   non-goals, stop condition, output schema) is the durable artifact; rewriting it while the run is
   already degraded costs the lane its scope discipline.
5. **Preserve failures in the batch report.** Name every lane that died, its exit reason in one clause,
   and what is running instead - then the actionable results. A batch summary that hides a dead lane
   reads as success and the user plans on work that does not exist.
6. **A lane that produced NO output may have done its whole job and died in the REPORTING step — check
   the TARGET before re-dispatching.** A lane's exit is not its effect. When a scheduled or backgrounded
   lane ends with zero stdout, a truncated log, or a non-zero exit, query the target directly for the
   mutation it was briefed to make (the API's own list/search endpoint, the branch, the ticket, the row)
   instead of reading silence as "nothing happened" — measured: a lane filed its issue and then crashed
   while formatting the notification FOR that very result shape, so a re-dispatch would have duplicated
   live work. The structural fix belongs in the lane's own design: write the machine-readable result
   (JSON summary) to disk FIRST, then hand it to ONE non-throwing notify wrapper that catches every
   error, appends it to a `<lane>-notification-errors.jsonl`, and returns a status object. Presentation
   must never be able to fail the work, and making that a property of the code beats writing "send a
   summary" into a brief.
7. **Every RESULT SHAPE needs its own formatter branch and its own self-test.** A lane that emits a
   different message per outcome (item opened / issue filed / skipped / blocked / no-op) has as many
   branches as shapes, and a shape added without its branch fails only in presentation: the external
   work is complete, the formatter throws, and the run reports as a failure. Ship the checks INSIDE the
   lane as a flag (`--self-test-format-<thing>`) that feeds each shape through the formatter and prints
   the exception instead of raising it, so verification is one command that runs at deploy and in CI
   rather than after the next production crash.
8. **Gate CREATION on the estate's own idle backlog — repair before you add.** A lane that files new
   work while its earlier output still sits untouched multiplies the queue and buries its own results.
   Make the creation preflight deterministic and cheap: count the lane's own open items older than a
   cutoff (its agent PRs idle past N days) and BLOCK new creation while that count exceeds a small
   allowance, running that check BEFORE any expensive model-based review so the block costs nothing and
   the gate cannot itself become the bottleneck. Key it on AGE, not on a verdict — a verdict-based gate
   needs the very model you are trying to stop spending on.
9. **A learned score stays a SHADOW until you have measured what gating on it would DISCARD.** Before
   letting a model's score decide whether an item is attempted or skipped, log the score and act on
   everything, then compare: items below the threshold that succeeded anyway mean the gate trades real
   output for tidiness, and its cost is the discarded work rather than the noise it removes. Quote the
   discard count and the sample size when you promote — or decline to promote — such a gate, and keep
   the cheaper deterministic filters (age, size, already-attempted) for anything that must actually
   block.
10. **A fleet or deployed lane is a SECOND copy of the script — patch and verify the one that actually
    runs.** When the lane executes from a deployed home (a fleet `bin/`, a scheduler entry, a wrapper on
    another host) rather than from the repo checkout, a repo-only edit changes nothing: find the path the
    scheduler really invokes, patch BOTH copies, run the file's syntax check at the deployed path, and
    record that file's hash as the evidence of what will execute. Reconcile the two copies at the next
    chance, or the deployed one quietly becomes the source of truth. Fleet rollout procedure:
    `hermes-fleet-config-rollout`.

Runbook with the dispatch/logging pattern, smoke-test shapes and the fallback matrix:
`references/external-cli-agent-lanes.md`. For a REVIEW lane (a second-model pass over a plan or diff),
see dispatch discipline item 18 — same backgrounding discipline, with the reviewed artifact as its input.

## Verifying a repaired fan-out

Dispatch a two-task smoke fan-out whose results you can check on disk, not from summaries:

- one lane that runs a command and reports stdout verbatim;
- one lane that writes a file and reads it back, reporting path and contents.

Then confirm both yourself. A child claiming success is not evidence; the file on disk is. This same
rule applies to production lanes: a lane that reports "uploaded" or "deployed" must return a URL, id,
commit sha, or absolute path, and the parent verifies that handle before reporting success.

## Pitfalls

1. Re-dispatching a failed lane unchanged. If it died in seconds on a schema error, the brief was
   never the problem — read the live transcript first.
2. Believing a child's success claim on an external side effect. Verify the handle (path, URL, id)
   before telling the user the operation succeeded.
3. Letting a lane write outside its stated scope. Pin absolute paths and forbid modifications to
   already-verified directories in the brief itself.
4. Editing `~/.hermes/config.yaml` with the generic file tool. Hermes refuses it by design; use
   `hermes config set`.
5. Retrying the same provider on a guess after a credit or auth failure. Confirm the cause from the
   transcript, and confirm the fix with a smoke fan-out whose artifacts you inspect.
6. Batching too many lanes on a constrained host. Concurrency competes for RAM and provider rate
   limits; light lanes tolerate more parallelism than browser or build lanes.
7. Fanning out a rollout without a shared script. N lanes inventing N ways to edit the same kind of
   file produce N subtly different results and no diffable trail — build the idempotent tool, then
   parallelize the targets.
8. Trusting a lane that says a service "is running" without checking supervision state. A process
   started as a fallback after a failed service install runs now and vanishes on reboot; ask for the
   supervisor's own output (`launchctl print` / `systemctl is-active`), not `ps`.
9. Gating dependent lanes on a frozen contract instead of on the upstream lane's runnable skeleton.
   The dependents write plausible wiring that fails at merge on some detail of the real interface.
10. Letting two lanes each vendor or "sync" the same shared file. Three lanes then hold three
    revisions and the drift check reports staleness as if it were divergence.
11. Accepting a lane's proof without the base SHA it was cut from. The proof cannot be re-run once the
    base branch moves, so it is a claim rather than evidence.
12. Reading a lane's outcome from the transcript `final |` line alone. It truncates the summary, and
    `status=completed` next to `exit_reason=max_iterations` is a truncated lane, not a delivered one —
    the full text and `api_calls`/`duration_seconds` are in `async_delegations.result_json`.
13. Treating an inactivity timer or a brief's requested duration as a hard elapsed deadline. Require an independently enforced wall-clock envelope where needed, and verify partial-result retention and cleanup instead of guessing from iterations times average latency.
14. Re-dispatching a capped lane from scratch. Its green work is usually still on disk and often
    already committed; read `git log`/`git status` first or the new lane re-derives recon over the
    same files.
15. Letting a lane probe a live MUTATION endpoint "just to check it works". A `POST` against a
    production capture/write route is a production write into the client's real data — a lane
    probing a public waitlist endpoint created genuine CRM rows nobody asked for. Brief lanes to use
    a marker address (`probe@example.com`) only when a removal path already exists, require them to
    report every write they made, and remove those rows yourself at integration (back up the store,
    filter, then re-read to prove it still parses and the marker is gone). A lane's own "I did not
    change any data" is a claim about a side effect, so verify it.

    The same class covers anything that SENDS. An outbound-mail lane must be briefed to address only a
    user-owned mailbox, to record the provider's message id as its proof, and never to hit a customer
    address — there is no un-send, so a "let me verify the template" send to a real subscriber is a
    customer-visible mistake no rollback answers.

16. Planning a steer for a lane that has already finished. Steers land on a LIVE child; a completed one
    cannot be re-briefed, so its output stands until you rework it. Check live state
    (`delegate_task action='list'`) before choosing between steering and a new lane — and when a
    requirement changes *under* a finished lane, the rework is either a fresh lane against that lane's
    pushed branch or your own edit, never a steer you had already planned.

17. **A brief's premise can name FILES that no longer exist — re-measure the paths, not only the state.**
    State drift is half the problem: a concurrent session can REPLACE the very artifact a lane is about to
    change. Measured: a lane was briefed to restyle a player that a sibling session had deleted twenty
    minutes earlier in a rewrite that removed two whole surfaces (`+1367 / -7679`, and ~34 tests with
    them). The lane would have spent its budget styling a component nothing renders. Before dispatching
    into an area another session has been working in, `git fetch origin` and confirm each path in the
    brief exists on the CURRENT tip (`git ls-tree -r --name-only origin/main -- <path>`), and that the
    symbol the brief names still has the same importers — a file can survive a rewrite with its
    consumers gone. A **falling** test count is the tell that a rewrite deleted coverage rather than
    gained it: read the delta (`584 -> 550`) as a question to answer, never as a clean run.

18. **A dead or stopped lane leaves infrastructure running that corrupts YOUR verification.**
    Stray `start-server*.mjs` processes still holding the webServer port and `while(...)` CPU generators
    from a killed lane both outlive it. The next run then dies before booting and prints nothing, and
    that empty result gets read as a product finding — here it produced "these routes are not registered
    in production", which was false; the same routes answered 401 against a 403 control once the box was
    quiet. After any lane ends, and before your own verification: confirm the test port is free, check
    load (`uptime`), kill the residue, then re-run the probe you were about to interpret. Evidence
    gathered while a lane's leftovers were loading the box is UNGATHERED, not evidence.

    Two rules for the cleanup step itself. **Do not find the residue by grepping a process list for a
    pattern your own command contains:** `ps ... | grep -E "run_eval.py|sweep_lease.py" | xargs kill`
    matches the shell running it, because the pattern sits in that shell's own argv, so the command
    kills itself mid-flight — the symptom is exit `-9` with no output, which reads like the tool
    crashing rather than your own pattern coming back at you. Build the pattern at runtime so it
    cannot match your own command line (`PAT=$(printf 'run_e%s' 'val.py'); ps -eo pid,etime,command |
    grep -E "$PAT"`). **And prefer the lock over the process list anyway:** a lease file plus a
    non-blocking `flock` attempt answers "who owns this work right now" exactly, while `ps` answers
    "does some process with a matching name exist" — which is the question that leaves orphans alive
    and makes two owners look like one.

19. **A lane whose verification depends on a QUEUED deploy is dead at dispatch — ban `sleep` and
    background waits in the brief, and split "verify" from "observe it live".** Two lanes in one batch
    burned their entire 1800s budget and returned nothing, and neither failed at the work: the first
    ended its run polling a deploy that sat `queued` behind a busy shared runner pool (three build
    runners, all occupied), the second ran `sleep 240` and then waited minutes on its own backgrounded
    process. Both had the fix already on disk. The tell is a `status=timeout` whose transcript's last
    actions are polls with no new artifact in between. So write three clauses into every brief that
    touches a deployed system: (a) NEVER poll or wait on a CI run, a deploy, a queue, or any other
    system; (b) NEVER use `sleep`, and never background a process and wait on it — a bound is a
    `--max-time` on the call, not a timer in the lane; (c) verification means PROVING THE ARTEFACT
    LOCALLY (build it, assert the generated output, commit, push) and then REPORTING the deploy as
    pending, which is a complete and acceptable outcome. Live observation belongs to the parent, who
    can retry it once with a bounded window, or to a later lane dispatched after the artifact actually
    moved — never inside the lane that produced it. This bites hardest exactly when you have just
    added shared infrastructure: a new deploy-time gate competes for the same runners the deploy needs,
    so the estate's queue and your gate can hold each other up, and a brief that says "wait for the
    deploy to confirm" is asking the lane to wait on a queue you yourself made longer.

## Verification Checklist

- [ ] Each lane had its OWN worktree and branch; any lane that shared a tree had its gate output treated as unassigned and re-run on a clean checkout.
- [ ] Each lane's worktree was cut from the freshly-fetched `origin/main`, dependencies symlinked, and `npm install` forbidden in the brief.
- [ ] The lane environment was proven by running the repo's existing fast spec inside a fresh worktree BEFORE dispatch.
- [ ] Each lane's commit file list was checked against the paths it was allowed to touch (`git show --name-only --format= <sha>`).
- [ ] For counting/classification lanes, the parent measured the expected answer first, named the near-miss that must not match, and reconciled any disagreement.
- [ ] Removal lanes produced a reversible exclusion (item + reason) consumed by the build, and their scripts were grepped for the destructive primitive.
- [ ] Every lane brief carried its own context, scope, output schema, and stop condition.
- [ ] Write-scoped lanes had absolute paths and an explicit do-not-touch list.
- [ ] Global state a lane could rewrite (global CLI configs, credential files, shell profiles, cron/launchd) was recorded before dispatch and re-read after the batch; any account/profile default a lane changed was restored.
- [ ] Lane failures were diagnosed from the live transcript before any re-dispatch.
- [ ] Lanes that died on provider/connection errors were re-briefed as finishers against the artifacts already on disk, not restarted from scratch.
- [ ] Repaired fan-out proven with a smoke lane whose artifact was checked on disk.
- [ ] External side effects verified by handle, not by child summary.
- [ ] Config changes made via `hermes config set` and verified with `hermes config get`.
- [ ] For a target-list rollout: one shared idempotent script, per-target verify output collected, and the highest-risk claim re-checked by the parent.
- [ ] For coupled lanes: the upstream lane landed a runnable skeleton before the dependents started.
- [ ] At merge: each lane spec that asserted a sibling's ABSENCE rewritten to force it, call sites re-read
      against the frozen parameter shape, and one seam probe run with the real modules on both ends.
- [ ] Shared/vendored artifacts had one owner and one recorded hash, placed at integration.
- [ ] Every lane handoff carried HEAD + base SHA and a re-runnability statement.
- [ ] Implementation worktrees used stable paths and `git worktree prune` ran at integration.
- [ ] Any lane-authored page about the shared system was rewritten at integration from actual results.
- [ ] Lane output was integrated by explicit file list, with each file's base verified before copying.
- [ ] Lane probes against live write/mutation endpoints were enumerated, and every row they wrote was removed.
- [ ] Lanes ending `exit_reason=max_iterations` were triaged as truncated: remaining-items list read, repo state checked, tail finished or re-briefed.
- [ ] Elapsed, inactivity, iteration, effort, output-token and monetary controls were distinguished; any hard deadline had a verified enforcement and cleanup mechanism.
- [ ] Lane briefs named the publication gate (branch vs PR); CI/deploy/shared-config changes went through a PR.
- [ ] For every stopped lane: the target system was queried to confirm the irreversible step did not land, and its branches/worktrees/tmp residue were removed.
- [ ] Deep code lanes were briefed to commit and push their green slice before writing proof or docs prose.
- [ ] Each lane was handed the secret-retrieval COMMAND, not a secret value, and named the secrets it may read.
- [ ] Every lane that could spend money carried a numeric cap, a per-call log requirement, and a no-account-creation clause; the reported total was checked against the cap.
- [ ] Host disk capacity was checked before dispatching, and the lanes' own worktree/node_modules footprint counted against it.
- [ ] Concurrent lanes were checked for a shared file; any shared file had a single owner and a serialization order.
- [ ] Before dispatching into an area another session has touched, every path in the brief was confirmed present on the current tip, and any fall in the test count was explained.
- [ ] No lane brief let a lane wait on a deploy/CI/queue: `sleep`, background waits and polling were
      forbidden by name, verification was scoped to local artefact proof, and the live check was
      reserved for the parent.
- [ ] After any lane ended, its stray servers and load generators were cleared before the parent ran its own verification.
- [ ] External CLI agent lanes were smoke-tested before dispatch, each logged its own exit code into its own log, a fallback agent was named, and every dead lane was named in the batch report.
- [ ] A lane with NO output was checked against the TARGET for its side effect before any re-dispatch, and its
      machine-readable result is written before its notification runs.
- [ ] Every result shape a lane can emit has a formatter branch and a self-test flag, and the deployed copy
      of any patched lane script was updated and hashed, not only the repo copy.
- [ ] Every lane's output filename/number was allocated in the brief (no two lanes can claim the same path), and capture media directories were ignored BEFORE dispatch; the parent committed text only.
- [ ] The parent dispatched once per lane and did not run a steering commentary; any mid-flight change was one steer or a finisher lane.
- [ ] Every job the batch could pause/disable was compared against the pre-batch snapshot, restored, and its past-due `next_run_at` reset to a future slot.
