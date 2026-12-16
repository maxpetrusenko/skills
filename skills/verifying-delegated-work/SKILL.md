---
name: verifying-delegated-work
description: "Use when verifying subagent output or correcting a claim."
version: 1.1.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [delegation, verification, subagents, artifacts, grounding, corrections]
    related_skills: [multi-lane-research-orchestration, subagent-driven-development, dispatching-parallel-agents]
---

# Verifying Delegated Work

## Trigger

Use this when work you farmed out comes back and you have to decide whether to
trust it — and when later evidence forces you to correct something you already
delivered. Planning the delegation is a different skill; this one is the
controller-side discipline for reading what returned.

Load it when:
- a `delegate_task` batch returns and its claims will reach the user or a file
- a lane reports a number, a verdict, or "done" as its own summary
- a lane returns while you have already shipped a recommendation
- you are about to edit a delivered artifact because new evidence contradicts it

## A lane's self-report is not evidence

A subagent's final summary is a CLAIM, not a finding. It may be wrong, may
describe work it intended rather than performed, and may be confident in both
directions. Everything below follows from that.

## Consuming lane results

**Verify the sharpest claim yourself.** Hand-check the single most citable,
surprising, or load-bearing claim before it reaches the user or a finished
artifact. Headline figures are the ones most likely to be quoted downstream and
least likely to have been self-checked, while a lane's supporting detail is
often better sourced than its headline. Checking the one claim the deliverable
leans on beats spot-checking five ambient ones.

**Re-derive a lane's headline figure from the artifact it shipped, at that artifact's own
settings.** A lane can quote a distribution, score, or count that is internally consistent
and still not describe the file it left behind, because the figure came from a parameter
sweep rather than from the shipped run. When a lane delivers both a script with a default
(a threshold, a window, a filter) and a results file, recompute the file from its own raw
values and confirm the script's default reproduces it. Reported numbers that match some
other setting are a sweep quoted as a result, and every downstream decision inherits the
wrong rate — including the scale of your recommendation. Recompute before recommending
anything that applies at scale.

**Read per-field metadata from the lane's artifact, not from its prose.** A research lane often
returns a table whose free-text fields were reconstructed from memory while its scraped values sit
in a JSON or TSV it wrote. When a lane ships both an enrichment script and an output file, the
file's own fields (`upload_date`, `view_count`, `status`) are the scraped truth and the summary's
are recollection — a lane reported publication years that its own artifact contradicted on most
rows. Diff the two before any of those values reach an artifact a reader will trust.

**Require a verifiable handle for any claimed side effect.** If a lane says it
wrote, uploaded, deployed, or sent something, demand the absolute path, URL, or
id, then read it back yourself. "Wrote the file" without a path is unverifiable,
and re-running the artifact is the only real proof. A path that does not exist is not proof the work is missing either: locate the artifact by name or content in the run's own directories before reporting it unproduced, because a lane routinely cites the directory it intended rather than the one its runner wrote to. Direction does not matter:
a lane reporting that a live URL, page or endpoint is BROKEN is equally a claim,
and a false alarm reaches the user as a defect — re-fetch it before relaying it.

**Verify a change is in EFFECT, not merely present.** A config file on disk, a
tool call that returned success, and the behaviour you asked for are three
different things. Ask the runtime for its effective view — `sshd -T`,
`nginx -T`, `docker inspect`, a live request, a delivered-message status —
because layered or ordered config silently defeats a plausible-looking edit when
the tool honours the FIRST value it sees. A later drop-in file can be completely
inert; a service reported stopped can still be running; a monitor can read as
"configured" while pointing at a retired host. Presence is the easy thing to
check and the wrong thing to trust. Treat "this was already done" the same way:
a prior report of a completed change is a claim, and the timestamps or the
effective config are the evidence. This is also the usual reason a previous fix
"did not work" — it never actually applied.

**Verify the integration target, not just the artifact.** A delegated change can pass every test it ships and still be wrong in the deployed topology. When a change crosses an origin or process boundary — a static page calling an app API, a client hitting a cross-origin service — read the committed code and confirm it points at the absolute target (the app's real URL), not a relative path that resolves against whatever host serves the caller. Relative-path wiring passes its own unit tests and 404s only in production, where no test is watching.

**Re-verify a lane's edits in the environment you SHIP from, not the one it tested
in.** A lane editing a shared working copy can be right and still unshippable: its
base may be stale, so copying the file into your ship branch silently reverts commits
that landed after that base. Before copying each changed file, diff it against the
shipping base (`git show origin/main:<path> | diff - <path>`) — only the lane's change
should appear. A diff that DELETES newer work means the local file is a stale base:
hand-merge onto origin's version instead of copying it. Untracked files are invisible
to that diff and therefore read as deletions, so confirm with
`git ls-files --error-unmatch <path>` before concluding a file is gone. Then re-run the
lane's own verification in the clean tree: a lane that reported "verified" against a
shared tree tested page/content versions you are not shipping, and its green does not
transfer.

**Carry the lane's own uncertainty into the deliverable.** When a lane returns
an `unverified` list, low-confidence ratings, or explicit "no source found"
gaps, those flags survive into the final artifact as visible markers. Dropping
them for polish converts a known-unknown into a silent assertion — the exact
failure the flags existed to prevent. A deliverable that advertises its open
questions reads as more authoritative, not less. Mark provenance per number
(measured, vendor-claimed, inferred, assumed) rather than asserting a flat
figure.

**Prefer a lane that reports over one that reconciles.** When a lane writes a
document that DESCRIBES an artifact another lane owns (a schema, an API, a
spec), forbid it from editing that artifact and require a returned list of every
place the brief disagreed with the real thing. Silent normalization is the
failure mode: the writer smooths the mismatch in prose, the document reads
clean, and the underlying defect stays hidden. Put the field in the lane's
`output_schema` so it cannot be omitted, then fix the defects yourself. A clean-
reading document that hides a real defect is worse than a noisy one.

**Distinguish fast-fail from slow-fail.** Every lane in a batch dying within
seconds with the same harness-level error is a route or configuration problem,
not a task problem — read one child's live transcript before editing any brief
or schema. (For the config-side fix, see `hermes-config-provider-diagnostics`.)

**Check the artifact on a timeout.** A lane can time out while composing its
summary AFTER finishing all its writes. When a lane reports failure or timeout,
check whether the artifact landed before re-dispatching it.

## Correcting a delivered artifact

**Announce in-flight verification at delivery.** If a recommendation ships
while a verification lane is still running, say so at ship time ("a lane is
still running; I will tell you if it contradicts this"). Do not let an
unverified recommendation quietly harden into settled fact.

**Honor contradictions loudly.** When a lane returns and contradicts an
artifact you already delivered, correct it visibly and name what changed and
why. Silently patching means the user believes the first answer was always
right and never learns the claim was revised, which destroys the entire value
of having verified at all. Correcting in the open IS the deliverable, not an
admission of failure. Also fix the same claim wherever else it already spread.

**Separate a number correction from an advice correction.** If the evidence
contradicts a figure, restate the figure and move on. If it contradicts the
RECOMMENDATION, say the advice changed and give the revised call — do not bury
a reversed recommendation under re-sourced numbers.

## Verifying a shipped-report claim set

When the user hands you another agent's report of work it claims is DONE — merged, tested, live,
measured — score it claim by claim instead of reading it as prose. The report's arithmetic is the
thing under test, and the answer has three buckets: verified (with the command that proves it), not
verifiable (a process claim you cannot audit), and stale (true when written, no longer true now).

- **Nail which artifact the claim is about, first.** Merge claims are ancestry claims: resolve the
  SHA across candidate checkouts and prove it with `git merge-base --is-ancestor <sha> origin/main`.
  A PR's own state and the sentence "merged" are not ancestry. Then read the code you are judging
  with `git show origin/main:<path>`, never the working tree — a shared checkout can be hundreds of
  commits behind with someone else's edits on top, and grepping it produces a confident, false
  "the fix is not there" (cf. 36).
- **Recompute every count from the artifact.** File presence for "N of M carry X", distinct-blob
  counts for "N distinct images behind M files", catalog lengths for "all N rows". Two counts that
  COINCIDE from independent derivations are what verify the report's EXPLANATION, not just its
  totals — distinct images equalling distinct parent objects is the difference between "the artwork
  is shared by design" and "the mapping is broken".
- **Hash-tie the one concrete example the report cites** (the four files it says share an image, the
  single lesson it says has no artwork). The example is the cheapest falsifiable thing in the report;
  when it holds, the aggregation around it is credible.
- **Re-run a claimed test suite at the claimed commit**, in a throwaway detached worktree with
  `node_modules` and the gitignored env files symlinked in, and quote the runner's own pass/fail/skip
  totals. A near-match is the claim, not the evidence: "751 pass / 0 fail" reproduces or it does not.
- **Prove liveness from the bytes the browser downloads, and grep BOTH directions.** Assert the new
  value present AND the old value's count 0 in the same served chunk — a build can carry a superseded
  rule and its replacement at once, and only one wins at render time.
- **Re-measure any "we measured X on <third-party site>" figure against that surface yourself.** A
  design constant borrowed from a reference product is publishable only when your own measurement
  reproduces it; agreement between two independent instruments is the whole of the proof.
- **Open items decay — re-check them before repeating them.** "Still outstanding: a run is holding a
  builder", "docker access is blocked", "the roll has not landed" are live-state claims with a short
  half-life. Re-query the API or the host; when the run has finished and every runner reports idle,
  report the item as STALE rather than carrying it forward as a blocker for the user to act on.
- **Reproduce access/permission claims at the privilege the report used** (`id`, group membership
  against the resource's mode) and then take a route that works — root, the service's own registry or
  API — instead of relaying the block as the verdict.
- **Name what you could not audit.** Where the report's support is process ("two independent browser
  runs agreed", "the reviewer preferred the originals"), say the number checks out and the provenance
  cannot be verified. Do not launder a taste call into a measured finding.

Command battery for the above: `references/verifying-shipped-claims.md`.

## Closing out the work a report leaves behind

When the ask is "find that thread and complete what it left", the report is a claim set about the
PAST; the deliverable is the artifacts it did not finish. Work the artifacts, not the prose:

- **Enumerate the lane's scratch state first.** `git worktree list`, then `git status --porcelain`
  in each one. A lane's highest-value leftover is usually UNTRACKED, not uncommitted.
- **An untracked producer behind shipped artifacts is the top find.** A lane generates hundreds of
  artifacts while the script that makes them stays untracked in a scratch worktree — and tracked
  code starts CITING its path in a comment, so the repo cites a file it does not contain and the
  artifact set can never be regenerated. The tell is `git grep -n "<script>" origin/main`
  returning a hit while `git ls-tree origin/main <path>` returns nothing. Land the producer
  verbatim, plus a test asserting it exists, parses, still declares the output directory and
  geometry its consumers assume, and that every tracked citation resolves to a real file.
- **A stale red check measures the past: re-run it before judging, then land it.** A job that failed
  days ago failed against that day's live state, so re-running can go green with zero code change. A
  gate that alerts on live production is behaving correctly when prod was behind and passes once it is
  current — do not close it as flaky.
- **Close the dead PR with reasons; never rebase it.** A PR whose own body says DO NOT MERGE, or that
  is superseded by a merged one, is closed with the mechanism spelled out (a secret rename that must
  be staged with the old names alive; a fix main already carries in better form), branch left on
  origin.
- **A merge is not a deploy — check the trigger filters before expecting a roll.** Where the PR-gate
  path list and the deploy path list are held in parity by a manifest (enforced by a contract test
  that deep-compares every workflow's list), widening the PR gate ALSO widens what triggers a prod
  build: that is a deploy and capacity decision, so back it out and report it rather than deciding it
  for the user. Confirm the roll from the running container's tag, and run the repo's own gate script
  locally (it reaches prod over ssh and reads the default branch through the repo's token) instead of
  reading a green CI status as proof of deployment.
- **Match the repo's merge convention before merging:**
  `git log --merges --oneline -50 origin/main | wc -l`. A mostly-merge history wants
  `gh pr merge --merge`; one `--squash` in it is a permanent inconsistency with every neighbour.
- **Read a worker's PR file list as part of the claim, and strip what the brief did not ask for.** A lane
  asked for four mechanical fixes also committed a 459-line audit report at the repo ROOT: the fix was
  landable, the artifact was not. Diff `gh pr view <n> --json files` against the brief's file scope, remove
  the unrequested files from the branch yourself, and route their content somewhere durable (a tracking
  issue carrying `file:line` per held-back item) instead of merging a one-off report into the repo. Take that file list from `gh pr view <n> --json files`, never
  from a local `git diff origin/main --name-only`: on a branch cut before other work merged, the stale-base diff
  reports the intervening merges' files as absent, so the PR looks like it touches its neighbours' work and its
  real scope is unreadable. The API's file list is what the PR itself contains.
- **Verify a "this change is only inside the step bodies" claim with a structural diff, not with the
  summary.** Diff base...branch and grep the ADDED and REMOVED lines for the keys that change behaviour —
  `on:`, `paths:`, `jobs:`, `runs-on:`, `needs:`, `if:`, `permissions:`, `concurrency:`, `uses:`,
  `timeout-minutes:` — then compare the two refs' headers byte-for-byte by extracting everything before the
  first `jobs:` line from each version and diffing those blocks. Any hit means the edit is structural and
  needs real review; a clean result is what licenses merging under the worker's "same triggers, no structural
  key touched" wording.

## Commissioning an independent verifier (pre-ship)

When the user asks for an independent check that a release candidate "works and has no issues", you
are commissioning an adversarial verification lane, not a diff review. Brief it for that:

- **A second-model review is the expected close-out for a load-bearing change, not a favour to wait for.**
  When he names a model ("verify this with opus"), launch the review lane as part of finishing the work
  rather than after being asked, and keep the two lanes separate when he also names a model for the fixes:
  the reviewer stays read-only on the tree, the fix pass is its own write-enabled launch (recipe:
  `references/second-model-review.md`).
- **"Review this with A and B and C and tell me what they agree on" is ONE brief through N reviewers,
  and the deliverable is the AGREEMENT set, not N raw reviews.** Feed the identical brief to every model
  with a fixed output schema, keep one output file per reviewer, then partition into agreed-by-all /
  split / disagreed. Recipe and the CLI traps (constrain codex read-only, alias expansion in scripts) in
  `references/second-model-review.md`.

- **Run it against the shipping tree with read-only enforced by CAPABILITY, not by instruction.**
  Give it read/search/run tools plus write access for its report file only, and withhold the edit tool.
  Pair that with an iteration cap AND a spend cap: verification legitimately needs more turns than a
  fix, because it boots the app and builds.
- **Run it in the background and stay out of that worktree while it runs** — it will start the dev
  server and build on the default ports. Spend the wait on checks that live outside the repo: host
  config, required env names, DNS.
- **Carry the environment's traps inside the brief**, or the lane burns its budget rediscovering them:
  the exact dev-server command and the env vars it needs, which dependency directories must be real
  rather than symlinked, the test command, and whether the framework's own dev server serves the API
  functions at all (it usually does not — point it at how the repo's API specs exercise the handlers).
- **State the constraints as a numbered list it must not violate:** no edits/commits/push, no deploy or
  publish, no payment-provider API calls, at most ONE live message and only to the owner's own address,
  secret values never printed (refer to variables by name). A verifier holding a shell with no recipient
  constraint can mail strangers or burn spend.
- **Require the finding format, not a narrative** (cf. 19): severity, `FILE:LINE`, the claim tested, the
  exact command, the raw output. Add explicit buckets for what it PROVED correct and what it could NOT
  verify — the ruled-out false positives are as useful as the bugs.
- **Make it reproduce your headline claims independently** (artifact counts, suite totals) instead of
  echoing your commit messages back at you.
- **Require a fixed report path plus a short digest** — a verdict line, finding counts by severity, and
  the top blockers — so you can act without reading the whole file. Then treat that verdict as a CLAIM
  set: re-verify each finding before writing a fix, and apply only the ones that reproduce.
- **Budget the verifier's ACCOUNT, not just its turns and spend.** A subscription-backed CLI can die
  mid-run on a session limit shared by every model on the plan: the run burns 39 turns of investigation,
  writes no report, and switching models does not help because the limit is account-wide. Invoke it with a
  machine-readable result (`--output-format json`) so the `session_id` is captured alongside the cost, and
  when it dies that way RESUME it (`claude -r <session_id> …`) rather than re-dispatching — the turns it
  already spent are preserved and the resumed run continues where it stopped. Schedule the resume for after
  the reset instead of blocking the session on it, and read the dead run's transcript tail for the findings
  it had already established (cf. 6) rather than discarding them with the run.
- **While the verifier is blocked, prove the half that needs no adversarial agent yourself.** Route and
  status sweeps, structured-data parse counts, built-artifact assertions and env completeness are cheap,
  independent of the verifier, and exactly the claims the user asked about — deliver those findings with
  the verifier's status instead of a promise that a review is coming.

## Pitfalls

1. Treating a lane's summary as verified fact because the lane sounded
   confident. Confidence is not provenance.
2. Reporting a delegated side effect as done without reading the artifact back.
   A successful tool call is not a successful task.
3. Dropping a lane's `unverified` flags to make the artifact look cleaner.
   That launders a known-unknown into an assertion.
4. Letting a writer lane reconcile a mismatch it found instead of reporting it.
   Require the disagreement list in `output_schema`.
5. Quietly patching a delivered artifact when new evidence arrives. The user
   never learns the earlier claim was wrong, so they over-trust the next one.
6. Re-dispatching a lane that "failed" before checking whether its artifact is
   already complete on disk. A timed-out lane usually finished its writes: read the
   tail of its live transcript to recover what it found - the root cause is often
   spelled out in its last few tool calls - then verify those edits yourself instead
   of re-dispatching and throwing that away.
7. Editing an existing long document by anchoring a `patch` replacement ON a
   heading line. If `old_string` includes the heading and `new_string` does not
   re-emit it, the patch silently DELETES the heading and the document loses its
   structure. Anchor below the heading, or repeat the heading inside the
   replacement — and scan the returned diff for a missing heading line before
   moving on.
8. Trusting a lane's own count of what it found ("19 entries"). Re-count from
   the artifact when the total is load-bearing; declared totals are hard
   assertions. The same holds for an index or catalog a lane GENERATES from a live
   or still-moving source: it is a snapshot of that moment, not the set. A catalog built
   mid-pipeline held 38 entries because 38 objects were in the bucket when it ran, against a
   real set of 1016 — the number was honest and useless, and every later lookup for anything
   that landed afterwards 404s. Regenerate generated indexes at the END of the pipeline and
   reconcile their count against the source of truth. When the lane's generated artifact
   carries its own id scheme, ADOPT that scheme — shipping your own second generator for the
   same objects gives two id vocabularies for one set, and whichever one the code reads wins
   silently.
9. Reading a lane's test TOTAL as a lie because it differs from yours. A clean
   worktree off `origin/main` legitimately has fewer specs than a shared tree
   carrying other sessions' untracked files; compare the FAILING-test set, not
   the count.

10. Auditing a lane's analysis by its output alone when that output gates an
    irreversible action. Open the lane's own script and check which way its failure
    modes point. A helper that returns a sentinel for "could not compute", a default
    that favours the action, or a comparison that reads a failed probe as a hit will
    fail in the destructive direction and stay invisible in a summary that otherwise
    looks clean. Read the direction of failure, not just whether it ran. Then set the
    threshold so borderline items land on the safe side: for a classifier gating a
    destructive batch rewrite, enumerate which error direction is destructive (eats real
    content, irreversibly) versus cosmetic (leaves a few seconds behind), and require the
    setting that sends ambiguous items to the cosmetic branch. A threshold that swings the
    risky bucket several-fold across its plausible range is not calibrated — say so, and
    hand-label a sample before anything runs at scale.

11. Accepting a lane's green suite without confirming the artifact is ON the shipping
    branch and WIRED into the shipping entry point. A lane can write real, passing tests
    for a module that is untracked in the shared tree and imported only by a dirty local
    copy of the entry point — the tests prove the code works, not that the behavior ships.
    Before reporting the behavior as delivered, check
    `git ls-tree -r --name-only origin/main -- <dir>` for the module AND grep the shipping
    entry point for the import/call. When the module is absent from main and its landing
    would take over a request path another lane already serves, that is a production
    behavior change: report it as a decision for the user with the exact wiring diff,
    never land it as a side effect of "adding tests".

12. Reading a lane's "implemented" as landed. A lane can finish its edits, hit its
    iteration cap, and return with the work UNCOMMITTED — and it may have left the repo
    checked out on its own feature branch, so YOUR commit lands there and your push to
    main is a no-op while the push output shows the range of somebody else's commit.
    Before trusting a lane's file list: `git status --short` (uncommitted),
    `git branch --show-current` (stray branch), then reconcile both sides with
    `git log --oneline origin/<branch>..HEAD` and `HEAD..origin/<branch>` and
    `git cherry-pick` your change onto the intended branch. Expect a cap-struck lane to
    have skipped the EXPENSIVE step — a long verification run is exactly what a lane
    postpones while it polishes code — so the deliverable's proof (a real run, a live
    artifact) is usually the part left for you or for its own lane.

13. Letting a lane WAIT on a long-running external job (CI run, deploy, generation
    pass, training). It burns its entire iteration budget watching and returns no summary
    at all, losing whatever it verified on the way. Instruct lanes to dispatch and
    report — hand back the run id, URL, or job handle — and never block on it; the
    orchestrator does the waiting, which costs one poll instead of a lane's whole budget.
    Stating the instruction is not sufficient on its own: a lane whose DELIVERABLE is 'verify these
    workflows go green in CI' cannot finish without waiting, so it writes a sleep-poll loop anyway and
    dies at the cap. Measured twice in one session — both lanes timed out at exactly the cap with their
    changes already landed and only the summary lost. Shape the deliverable so the wait is not required:
    the lane ships the change and returns the run IDs plus the furthest evidence it actually has, and the
    ORCHESTRATOR polls the runs. When a lane does die in a polling phase, read its transcript tail to
    recover what it found before re-dispatching — the writes are usually already in place.

14. Two lanes editing the same file in parallel. Concurrent edits to one file collide,
    and reconciling them costs more than serializing the work. Give each lane exclusive
    ownership of the paths it touches (or scope it to one subsystem), tell every lane to
    stage only its own paths so it cannot sweep a sibling's dirty files into its commit,
    and keep a shared file (a controller, an entry point) with one lane at a time.
    When two lanes genuinely both need the shared WIRING files (sitemap, index page,
    coverage manifest, baseline fixtures), do not split those files between them: have both
    lanes edit only their own content files and take the wiring yourself, or give each lane
    its own worktree. Before merging sibling lanes, prove the file sets are disjoint —
    `comm -12 <(git -C <a> status --short | awk '{print $2}' | sort) <(git -C <b> status
    --short | awk '{print $2}' | sort)` must print nothing — then copy the sibling's files
    into the shipping worktree yourself and re-run the gates there, because the merge is a
    new tree that nobody has verified.

15. Trusting your own ad-hoc audit instrument over the purpose-built one when a headline
    is surprising. A quick scan you hand-rolled to "verify" a claim is itself a claim, and its
    blind spots point in a direction: a raw-text regex over markup cannot see comments,
    escaping, or client-side injection, so it reads commented-out or template content as live.
    When a parser or validator for that format already exists, run it and let it arbitrate. When
    you must hand-roll, model the consumer (strip comments, decode entities) and reproduce any
    alarming finding a second way before it reaches the user - especially a "live risk on the
    deployed site" headline, which is what nobody re-checks because it sounds urgent. The same
    rigor applies in the reassuring direction: "there is no X in production" is also a claim
    about your parser. A structural variant of the same trap: when you compare a lane's
    rendered artifact against a source dataset, assert your checker's schema assumption
    (header order, column mapping) before believing any of its findings — a comparison that
    reads the wrong columns reports every correct row as a mismatch, and a wall of "errors"
    on valid data is the checker's defect, not the lane's. Print the header it parsed
    alongside the first mismatch so the failure is visible in its own output. The blind spot is also
    spatial, not just semantic: a raw-text scan cannot see INSIDE a compressed container, so
    `strings <file>.pdf | grep <url>` reports zero for genuinely present link annotations held in
    Flate-compressed objects. Enumerate the format's own structures before reporting anything
    embedded as missing - for PDF, walk each page's `/Annots` -> `/A` -> `/URI` with pypdf and print
    the URLs found.

16. Relaying a tool's write-failure warning as a defect without reading the artifact. A
    mutation warning can be raised by a LATER overwrite attempt while an earlier good version is
    intact on disk. Open the file, parse or run it, and only then say something is broken; the
    alternative is telling the user their working file is damaged when it is not.

17. Treating one rule firing on independent lanes as two site problems. When two unrelated
    properties return mostly legitimate findings from the same rule, the rule is wrong. Aggregate
    the misfire pattern across lanes before fixing any site - a rule producing hundreds of
    non-issues per run is what gets the whole check disabled.

18. Letting the author review its own output. A worker that wrote a file is the worst reader of it:
    the blind spot that produced the defect is the blind spot that misses it on re-read, so "review
    the work" and "wrote the work" must never be the same agent. Cross-assign by path — the reviewer
    of file X is never the lane that authored X — and state the pairing in the brief. The same rule
    applies to yourself: an audit instrument you hand-rolled is not an independent check on a claim
    you also made.

19. Accepting a review's verdict as its deliverable. A review is worth exactly its reproduction
    commands. Require every finding as `FILE:LINE | the claim tested | the assertion | the exact
    command | raw output`, and refuse a self-reported confidence field — confidence is a verdict in a
    numeric costume. Anything the reviewer could not reproduce is marked UNPROVEN and carried as
    such, not softened into a finding.

20. Relaying a review finding that has gone stale. A review is a snapshot of an artifact at a SHA;
    the artifact keeps moving, so a finding can be true when written and false when you repeat it — a
    "the gate never receives its config" finding had already been fixed on the very branch it
    reviewed, and repeating it into a plan of record recorded a non-issue as current. Re-derive each
    finding against the current artifact, or against the SHA you are actually shipping, name that
    SHA, and mark the review's claim as superseded rather than re-asserting it.

21. Propagating your own unverified claim out of a document you wrote. The assertion-from-summary
    failure runs in both directions: a claim written into a findings table, a handoff or an earlier
    plan gets cited later as established fact by you and by every downstream reader. When one of your
    own documents is the only source for a claim, treat it as a claim — re-check the artifact before
    repeating it, and when it turns out wrong, retract it in the document that carried it, not only
    in the new one.

22. Committing in a shared repo where a lane has already staged files. A bare `git commit` (or a stray
    `git add -A`) takes whatever is in the index, so your commit lands a sibling lane's entire staged
    change set under your message — measured: an 85-file release shipped under a note about log files,
    and the only reason it surfaced was a later `git diff --cached` coming back empty. In any repo other
    agents stage into: list `git diff --cached --name-only` FIRST, stage only your own paths, commit
    them with an explicit pathspec, and after every commit on a shared repo run `git show --stat HEAD`
    and confirm the message describes the content. When it has already happened on a pushed branch, do
    not force-push a shared `main` to fix a message — land a follow-up commit naming what the earlier
    one actually carried.

23. Tidying up a one-off proof's artifacts. A proof that rests on a throwaway branch or a /tmp fixture
    becomes unfindable the moment you clean up: a later verification round reported the CI-level
    negative control as "not done" precisely because the branches had been deleted, and only the run
    IDs remained. While the proof is fresh, commit its durable handles inside the repo whose history
    will be relied on — the run IDs, the captured logs, and a one-line README carrying the re-verify
    command (`gh run view <id>`) — because the remote run record outlives the branch and a /tmp fixture
    does not.

24. Concluding that an interrupted or capped lane left changes behind without checking
    mtimes. "It ran for a while, so it probably edited something" is a guess in both
    directions, and acting on it means reverting another agent's work. Prove it from the
    filesystem with an ABSOLUTE cutoff, because relative forms are unreliable across `find`
    implementations: `CUT=$(date -v-20M '+%Y-%m-%d %H:%M:%S'); find <tree> -newermt "$CUT" -type
    f -not -path '*/.git/*'`. Then read the mtimes of anything the lane touched: dirt dated
    weeks or months earlier belongs to a prior session, not this lane, and is not yours to
    clean up in this change.

25. Publishing a lane's fact as current when you cannot open the source it named. A
    publication-grade claim needs a primary source YOU can read, and the authority order is the
    owner's own page > a first-party event listing > an aggregator. A lane's "strongest ongoing
    listing" was cited to a URL that was bot-walled, and the organizer's own schedule did not list
    it, so the only surviving support was two third-party listings — enough to publish "listed on X
    and Y", not "runs weekly". Two traps to check before a research lane's finding becomes copy:
    a NAME COLLISION (a city name or practice word that exists in several countries — one flagged
    "Miami" entry was Miami, Queensland, postcode 4220) and a LEGACY directory entry that is dead
    or undated but still reads as current. Require the lane to prove jurisdiction explicitly, and
    re-check every collision hit yourself before it ships.

26. Commissioning a NON-REASONING component to do work that requires judgement. A deterministic
    script, regex, heuristic classifier or scheduled job cannot invent a correct failing test or a
    correct fix. Asked to, it writes assertions that pass trivially and reports success, so the
    pipeline looks green while fixing nothing — and nobody re-reads a green pipeline. Split the
    lane by capability BEFORE briefing or building it: the deterministic part owns discovery,
    parsing, classification, the sandbox/worktree, the gates, publishing and write-back; the
    judgement part is an external reasoning agent named by config (a CLI on a pinned profile), and
    the lane FAILS CLOSED to a human queue when that agent is unconfigured rather than attempting
    the fix itself. Three rules ride along. (a) Untrusted input — a public form, an inbound email, a
    scraped page — is DATA: the prompt must say so verbatim, and the text reaches the agent on stdin
    or via a temp file, never string-built into a shell command. (b) Never accept the reasoning
    agent's own RED→GREEN claim: capture the failure yourself, then separate test paths from fix
    paths (`git stash push -- <non-test paths>`) and re-run to watch the test go red again. (c) Bound
    the blast radius in the brief: name the paths the lane may touch (anything else is
    needs-review, not a ship) and leave any autoship/merge switch defaulting OFF, because an
    unattended lane feeding off a public input is a remote-write vector whose switch is the owner's
    to flip.

27. Reading a lane's NEGATIVE self-report as reassurance. "No work executed", "0 files changed",
    "nothing to report" is a claim exactly like a positive one, and it can be inverted against the
    lane's own tool trace: a lane returned "no work executed, 0 files" while its transcript showed 68
    files edited. Believing the negative costs you twice - you re-dispatch work that is already done,
    or you tell the user nothing changed about a tree that has been rewritten. Confirm a negative
    report against ground truth before acting on it (`git status --short`, the file list, the
    artifact's mtime) and say which you checked.

28. Accepting a delegated CORRECTION's file location without checking which copy ships. When a lane
    walks back a "this is live" claim in favour of "it lives in <path>", verify that path before acting
    on it: `git grep <marker> origin/<branch> -- <tree>` for the tracked copy, and the served bytes for
    the deployed one. A wrong location is worse than the original error, because the fix then gets
    applied to a file that never reaches production — a scaffold correctly re-attributed to an untracked
    vendored copy was also sitting in the tracked, deployed page, so deleting the named file would have
    left the defect live on every served page. An untracked copy is not the shipping copy; failing
    `git ls-files --error-unmatch <path>` is the tell.

29. Believing a zero from your own instrument without checking its MATCH PARAMETERS. A negative is a
    claim about your scanner's ARGUMENTS, not only about its eyes (cf. 15): a case-sensitive pattern
    misses `Boundaries First` when you searched `boundaries first`, and a context-window form such as
    `.\{110\}WORD.\{110\}` returns a clean zero whenever the match sits near a line boundary — so a
    phrase you already counted as present reads as absent on the next pass and looks like a
    contradiction in the source. Before reporting "not present", re-run case-insensitively and without
    a fixed window, and say which form produced the zero. When the verdict is that an IDENTIFIER was
    removed, enumerate the FORMS it takes on that surface and grep each one — capitalised display name,
    lowercase `@handle`, personal email, bare domain, camel-case slug — because a clean case-sensitive
    grep for the name says nothing about the handle still sitting in the served page body, and a
    removal claim that reaches the user that way has to be retracted. Name the remnants kept on
    purpose (own-brand property links in a footer, a dashboard-side contact field) so "removed" is a
    precise claim instead of a rounded one.

30. Counting matches through a shell-variable round trip and reporting the number. Capturing output
    into a variable and re-filtering it is a DIFFERENT measurement from grepping the file, and flag
    combinations such as `grep -o -c` quietly change what gets counted — one pass reported two
    forbidden tokens on a page that contained none, and the artifact's own bytes matched nothing.
    When the question is "is the served artifact the one I committed", answer it with a hash
    (`curl -sS <url> | shasum` vs `shasum <path>`) or a direct read of the bytes, and re-run any
    hand-rolled count against the file before the number reaches the user. A disagreement between
    your two instruments is evidence about the instrument first, the artifact second. The same
    applies to a CAPPED query: a store or search command run with a result limit (`--limit 100`)
    reports that limit, not the total, so a hit count at the cap is a LOWER BOUND — raise the limit
    or page before quoting it as a figure, and say which bound you measured.

31. Reporting an ABSENCE from a check performed in the wrong place. "There is no runner on
    the builder" was reported as fact after `ls ~/actions-runner` as `root` (nothing) and
    `systemctl is-active github-runner` (inactive) — while two runners were running from
    `/opt/actions-runner` as user `ghrunner` under systemd names `actions.runner.*`. The user
    had to correct it. Absence of evidence in a directory you chose is not absence. Before
    reporting that something does not exist: enumerate the plausible locations, prefer the
    service's OWN registry (its systemd units, its API, its CLI listing) over a path guess,
    and state in the report WHERE you looked.

32. Briefing a lane on a premise you have not verified. The bad absence check above produced
    a brief instructing a lane to "register a runner on the box", when runners already existed
    and were proven. A lane handed a false premise can duplicate work, or silently ignore the
    brief and do the real task — both of which waste the run and make its report hard to score.
    Recon the premise first, mark measured facts as measured and assumptions as assumptions
    inside the brief, and when the premise does turn out false mid-flight, steer immediately:
    a steer that lands after a lane's final tool call is lost, so send corrections the moment you
    have them rather than after you have finished investigating.

33. Letting a FAILED AUTHORIZATION, or a field list that cannot match, read as an empty result.
    A probe can answer a valid-looking zero for reasons unrelated to the data: an admin API called
    with a token it does not accept returns `{"error":"forbidden"}`, which a parser written for the
    success shape reads as `enrollments: 0, catalog: 0` — a near-miss that contradicted the very
    entitlement call answering 200 in the same minute. Same class, different mechanism: a filter
    that cannot match, such as grepping an object's uuid prefix out of a `docker ps` format string
    that emits only container IDs and image names, returns nothing forever while the object is up
    and healthy. Before reporting an absence, assert the response STATUS, print the RAW body, and
    confirm the field you are matching on is actually present in the output — two instruments
    disagreeing about the same object is evidence about the instruments first. Also assert the SCANNED COUNT: a checker that prints "complete for N targets" has passed nothing when N is 0 or its target list was empty, so require that count as part of the evidence. And when the manifest a lane verifies against is itself being written concurrently — a locale registry, a route declaration, an index — a sibling lane's edit can empty or revert that input mid-run, so the lane reports a green for a state that never shipped, or verifies against an in-memory reconstruction of it to get any answer at all. Re-run that lane's acceptance YOURSELF on the restored input before counting the work as verified.
    The same trap runs through FIXES: when the thing you changed to cure a flake is a runtime
    option, a subsequent success is not proof it applied — the deploy has merely correlated with
    it. Read the runtime's own view of the setting (`docker inspect` for `HostConfig.Dns`, `sshd -T`,
    `nginx -T`), because a stored-but-ignored option leaves the original failure live while looking
    fixed, and a fix you already announced then has to be retracted.

34. Approving a batch exclusion rule that matches on an ANCESTOR path. Decide inclusion or
    exclusion on the LEAF of a key (its basename) plus an intrinsic attribute of the item — never
    on a parent directory or a path substring, because an ancestor's name is shared by everything
    under it. A path-substring rule would have excluded five real lessons whose collection directory
    merely contained the keyword (`<module>/collection-intro-<x>/02-…`, `03-…`), and silently
    removing five lessons from a paid library is worse than leaving one bumper in. When a lane
    proposes a rule, ask which FIELD it matched on and construct the false-positive case yourself
    before approving it. State the direction of failure out loud (cf. 10): an over-broad rule
    destroys real content, an over-narrow one leaves cosmetic junk, so require the narrow rule and
    a separate review list for the ambiguous middle — and require an explicit test asserting the
    known real items are still present after the batch.

35. Assuming a lane's count is wrong because it disagrees with yours. If you compute the expected
    figure BEFORE dispatch, a mismatch is a signal to ask which rule produced it, not a verdict: a
    lane can apply a strictly narrower rule that you would also approve, and land on a higher number
    for a principled reason. One reported 142 against a hand-measured 140, and the delta was two
    items caught by an extra runtime guard plus the correct refusal of a full-length class recording
    the loose rule would have eaten. That is a better outcome than a matching number from a loose
    rule. Treat the delta as the thing to explain, require the lane to reconcile it explicitly, and
    never average or paper over the two figures.

36. Acting on a review's "this does not exist / this premise is false" verdict without checking which REF
    it read. A reviewer comparing against a local branch instead of the fetched remote can invert half a
    document: one read a `main` sitting 232 commits behind `origin/main` and reported that a file, a helper
    and a guard a plan cited all did not exist — while every one of them was present on the remote AND
    deployed. The artifact never moved (cf. 20); the reviewer read a stale ref. Before acting on any absence
    verdict, `git fetch` and prove the ref: `git rev-list --count origin/main..HEAD` (0 = your work is on the
    remote) and `git rev-list --count main..origin/main` (non-zero = the ref you were handed is behind).
    Re-derive the finding against the ref that actually ships, and state which ref you read.

37. Believing a "your change failed" verdict before proving the harness ran YOUR code. A browser suite
    invoked BEFORE the build step serves the previous build output, so the fix under test is not the fix
    that ran and the failure is an artifact of ordering. Separately, a stale server left holding the
    suite's port makes the run abort with a port-in-use error that reads like a real defect. Both produce a
    confident red for working code. Order every browser/E2E run build-then-specs, confirm the port is free
    (kill only the identifiable stale test server process), and treat a failure appearing immediately after
    a change as a claim about the harness until you have seen your change in the served output.

38. Letting a lane change PRODUCT code to make a spec green after an intentional design change. When a
    decision invalidates existing specs, the SPEC is what moved, not the product. Brief the lane to reframe
    the spec while preserving its coverage — rename the test, say in a comment why the expectation changed,
    keep every previously-passing case passing and change no test count — and to REPORT a product defect
    rather than edit product code to satisfy an assertion. Enforced that way, a lane surfaced a real defect
    the design change had introduced (a nav element whose links pointed at a section the new layout no
    longer rendered) instead of hiding it by rewriting the assertion.

39. Writing a NEW assertion for a contract a sibling test already owns, using a proxy metric that varies
    legitimately. A layout assertion compared children's `top` offsets to detect a wrapped row; the row was
    `align-items:center`, so a shorter control on ONE row still sits lower and the test reported a wrap that
    was not there. Before adding a geometric or structural assertion, check whether another spec already owns
    that contract and strengthen or defer to it; if you must assert it, assert the metric that ENCODES the
    property (the container's height) rather than one correlated with it.

40. Asserting a hardcoded LITERAL where the source of truth can be referenced. A test that pins a design or
    config value — a colour, a token, a theme constant — to the literal it happens to equal today stops being
    a test the moment the source of truth changes: it keeps passing while the artefact drifts, so the
    alignment it was written to protect decays silently behind a green check. Read the value from its OWNER
    at assert time (the stylesheet's custom property, the constant, the config) and compare the rendered
    value against that read, so a look-alike literal FAILS rather than passes. Two habits ride along when the
    claim is numeric: take the number from the artefact the user actually SEES (read the pixel, parse the
    served bytes) and report the second, independent measurement when it agrees with the computed one —
    agreement between two instruments is what makes a figure publishable. And discard rather than ship an
    assertion about a value that was never produced: a probe returning a wrong result for a rendering path
    you did not exercise is a broken instrument, not evidence.
41. Merging sibling lanes without re-proving the SEAM between them. Each lane's suite is green against the
    other lane's ABSENCE: a spec asserting the sibling module is unavailable (`registryAvailable() === false`)
    passes on the lane's branch and becomes a false statement the moment the merge lands, so rewrite it to
    FORCE that absence inside a sandbox rather than depend on it. Then exercise the interface for real on the
    merged tree — consumer and producer both real, no stub on either side — and read every call site against
    the frozen parameter shape. Two defects surfaced only at this step: a consumer passed pre-rendered parts
    where the interface required an id, and the producer's refusal arrived as a resolved `{ok:false}` that the
    consumer read as success (logging "queued" for mail that never sent); separately, header keys the producer
    forwarded verbatim were dropped by the transport for missing the provider's prefix. Both lanes' own runs
    were green, and the finding lived in the seam, not in either lane.

42. Taking an agent-authored document's OBSERVATIONAL claims on trust. When a lane's deliverable is a
    reading of evidence it stored itself - frames, strips, screenshots, transcript segments - with a
    citation per claim, re-read two or three LOAD-BEARING claims against those stored files before the
    document steers anything. The citations exist so the check is cheap, and roughly one will be wrong: a
    documented "shoulder lift, legs trailing" was, on the frames, a piggyback carry with the legs wrapped
    at the carrier's waist - and it had been cited as evidence for the hardest row of the ranking built on
    it. A wrong CONFIGURATION is the expensive error because decisions get written from it; a timestamp
    off by a second or two is cheap and needs only noting. Correct in place - fix the row, drop the bad
    citation from what it wrongly supported, add one short verification note naming what changed - rather
    than appending an "UPDATE:" block that leaves the wrong claim standing as the finding.

43. Reading two lanes' CONTRADICTORY verdicts about the same object as a conflict to arbitrate by
    confidence. Sibling lanes usually disagree because they measured different RESOURCES, so reproduce
    BOTH by the exact identifier each one named and print the status plus content-type before choosing:
    one lane reported a live page route as `404` and another as `200`, and both were right — the 404 came
    from probing an API endpoint for that route family, not the page. Relaying the losing claim as a
    finding puts a defect against a working surface, and "resolved in favour of the louder lane" is not
    a resolution. Then the same discipline for a claim that spans REFS: "I re-vendored the file into N
    repos" is N claims about N branches, and a push carrying the old blob looks identical in a summary
    table. Read the file's content IN each pushed commit — `git show origin/<branch>:<path> | shasum -a
    256`, or the contents API pinned with `?ref=<branch>` — and compare against the intended hash before
    counting the work as landed.

44. Treating a second MODEL's endorsement as verification of a NUMBER. When a reviewer corroborates your
    claim by citing a matching upstream bug, issue or discussion, that corroborates the MECHANISM (the
    failure mode exists) and says nothing about your figure — and an endorsed wrong number is HARDER to
    retract, because now you must walk back an agreement too. If a review's agreement rests on a figure
    you produced, re-derive that figure from the raw source and run the contradiction test before
    repeating it: enumerate the records that would have to be impossible if the claim were true (jobs that
    demonstrably ran inside a claimed multi-hour window, rows that would collide, entries that would
    exceed their own count) and check them. Then report the correction myself, naming that the reviewer
    endorsed a figure that turned out to be an artifact. Accepting a verdict because two agents agree is
    the same error as accepting one because it sounded confident (cf. 1, 19) — the review is a claim set,
    not an authority, and it is also where a competent reviewer beats you: adopt what it wins on (a better
    central metric, a cheaper enforcement mechanism, a smaller parameter) and say so out loud.

45. Deciding to MERGE a lane's PR on the strength of its own write-up. A lane that opens a PR has told
you what it BELIEVES; the merge decision is yours. Do four things first — all cheap, and a missing one is
    a reason to hold, not a reason to trust:
    - **Reproduce RED on the BASE tree, by copying the new test in.** A lane's regression test usually does
      not exist on the base branch, so checking it against base's sources means `git worktree add <base>`,
      copying the test file in, and running it THERE. Invoke a suite on base without that copy and it
      reports nothing at all, which reads as "no failure" when it means "no test". Success is the exact
      assertions the lane named failing in the exact shape it described; anything else is a different
      defect (cf. 26b).
    - **Classify any failing test by running the IDENTICAL command on the base.** A failure that reproduces
      identically on base is pre-existing, not a regression, and saying so is what keeps it out of the
      merge decision. Check the local runtime/interpreter version against CI's before blaming the change: a
      test that dies as a bare file-level crash under a NEWER local runtime than CI's is environmental, and
      a suite that fails standalone while an aggregate run of the same tree reports zero failures is the
      same signal. A fresh worktree with no `node_modules` is the third version of this: its dep-importing
      tests die instantly as `ERR_MODULE_NOT_FOUND: Cannot find package '<x>'`, and a pass/fail counter
      reports that as N failing tests with a several-hundred-ms total. Read the RAW error and re-run in a
      tree that has deps before calling anything broken — reporting it as a failure sends the user to
      re-open a working change. Report which of the three you have.
    - **Measure what a loosened gate ADMITS.** When the PR relaxes a threshold, a coverage rule or a
      manifest so its own change can pass, the comment explaining it is not the check — the counters are.
      Diff the gate's own totals across the change (expected-vs-checked counts, the admitted route/set
      sizes, the threshold) and report what now passes unverified. A disclosed trade is still a trade, and
      the user is the one who has to accept it.
    - **Read an empty check conclusion as "no verdict", not as green.** `mergeable=MERGEABLE` with
      `mergeStateStatus=UNSTABLE` and a required check whose `conclusion` is empty means the check exists
      and has not run — normal on a congested self-hosted pool, and never evidence of passing. Print the
      per-check name/conclusion pairs instead of trusting the rollup's colour.
    - **Reproduce a claimed speed-up with the lane's own counter, and read any concurrency arm as a
      CORRECTNESS result.** Counter-based evidence (DB engine stats deltas, rows read/written/survived,
      requests served) is the measurement; a stopwatch is not, and the lane's own benchmark script is the
      thing to re-run, since it already encodes the observed shape. When that script has a parallel arm, the
      figure to report is not only the ratio: a write path measuring 13x faster also took eight concurrent
      writers from 1-of-8 rows surviving to 8-of-8, meaning the status quo it replaced silently destroyed
      seven of eight concurrent writes — a loss that outranks the speed-up it was sold as. Quote both arms,
      and when the win is real but a DESTRUCTIVE branch (row deletion, slice/prune, audit cap) is untested,
      hold the merge and name the missing test rather than merging on the launch-day number. Then separate the two claims a benchmark licenses: a reproduction in a LOCAL harness proves that HARNESS can lose writes, and "this is a current production defect" is a strictly stronger claim that needs evidence production can reach the same execution path. Read the production topology before repeating the stronger version — how many processes hold the store, whether the two paths take the SAME lock, and where each one reads its snapshot relative to acquiring that lock — and say which of the two claims the numbers support. That separation also decides the VEHICLE: an application-layer fix found while landing a CI or infrastructure lane is parked as its own issue and the lane finishes, not merged as a side effect of the rollout. A prototype's own `not verified` list is not decoration — it names the untested dangerous paths (the delete/slice branch, the two-container rolling-deploy overlap, the migration path), so it IS the review checklist: carry each entry into the issue you file instead of letting a benchmark table stand in for them.
    Merge only what survived all four, and say which evidence justified it. The same discipline applies to a
    lane that CONTRADICTS you: a falsified diagnosis is a claim like any other, so check its mechanism tell
    yourself (the same-process API answering 200 beside the 404 page, the image build's COPY list, a local
    repro that matches production byte-for-byte) — then retract YOUR claim in the open everywhere it spread
    (cf. 21).

46. Accepting a lane's environment claim without asking whether the lane's own probe CHANGED the
    environment it measured. An audit that exports a variable, creates a directory or writes a config
    to test an override can falsify its own conclusion: a lane reported that a runtime's environment
    variable "currently overrides the global config on this machine" when the value was a scratch path
    the probe itself had just created and no shell rc file set it at all — the finding described the
    audit, not the machine. Re-check from a clean shell (grep the rc files, print the variable, re-read
    the evidence line the lane cited rather than only its conclusion), and remember the reverse
    direction too: a variable YOU export reaches every process the runtime spawns, so a later
    measurement can be silently testing your scratch path. State the environment you measured in.

47. Relaying a negative verdict about an EXTERNAL system before proving your own setup installed what
    you tested. A probe that mis-installs its subject reports the subject's absence, and the finding is
    about your instrument wearing the costume of a fact about someone else's software: a generated
    surface whose payload was classified by a path-substring test (the real path had no leading
    separator, so the files landed on the rules file instead of in the skills directory) made a clean
    session truthfully answer "no such skill", which read as "this runtime does not load project
    skills". The runtime was fine. When a probe returns a negative about something outside your
    control, first assert that what the probe intended to install EXISTS at its intended location —
    print the file tree and hash what landed — then re-run. This is the negative-verdict twin of
    cf. 46: there the probe changed the state it measured, here it never created the state it judged.

48. Treating the PLAN you commissioned as the plan. A planner run returns prose full of `file:line`
    citations about a repo it just read — that is a claim set like any other, and it is what every
    implementation run downstream inherits. Both halves apply:
    - **Lock the brief to facts you already verified, and say so.** Do the presearch first (files, live
      URLs, command output) and put the findings into the brief verbatim with one line of instruction:
      "build on these, do not re-discover them." A planner handed an open question spends its budget on
      reconnaissance you already paid for; a planner handed the facts plans against them.
    - **Re-verify the plan's load-bearing claims before it becomes an implementation brief.** Anything
      that changes what gets built — a flag's default, a route's real behavior, "this is already
      shipped", "nothing links to it" — gets its own grep/read/curl. Priorities drift: a plan written
      against a review document a few days old will happily re-propose items that shipped in between.
    Keep the planner read-only by CAPABILITY, not by instruction: `--permission-mode plan` AND a tool
    allowlist (`--allowedTools "Read,Grep,Glob"`) — either one alone and it starts editing. Run it in
    the background with a notification, check `EXIT=` in the `.err` file before reading the plan, and
    state the plan's OUTPUT SHAPE in the brief (numbered sections, a decisions block with one
    recommendation each, a change list with paths, proof gates) or you get prose you must rewrite
    before anyone can act on it. Recipe with the exact commands: `references/planner-brief-handoff.md`.
49. Accepting a lane's "N runs, all green" as proof that a FLAKE is fixed. A pass count only speaks to the
    rate it could have observed, and a rare flake hides behind any practical sample: a ~4% hit rate needed
    about a hundred executions of the file under an agent-driven CPU-burner loop to appear once, and a dozen
    concurrent runs of the file showed nothing at all — so "40 clean runs" is not evidence, and neither is
    the lane's failure to reproduce it. Require a DIFFERENTIAL proof instead: a deterministic probe that
    forces the exact condition the flake depends on (inject a stall longer than the timeout the code arms,
    immediately after the trigger action) must fail on the PRE-FIX code with the CI assertion verbatim and
    pass on the fixed code at the same probe. Read the mechanism before crediting the fix: when the client
    behaviour is correct and the test merely assumed an in-flight request, the fix belongs in the TEST
    harness (inject the fake clock the file already uses), and the assertions and test count must be
    unchanged — a fix that relaxes an assertion or drops a case is not a fix. Then re-run with the client's
    gate removed to prove the tests still bite. Pre-warm the lane's worktree before it starts (hard-link
    `node_modules` from the main checkout — with the runtime pinned by absolute PATH if the shell default is
    wrong — and state the exact test command) so its budget goes into the mechanism instead of install steps,
    and have it grep the test tree for other files that load the same module the same way.

50. Reading a lane that returned NO output as a lane that did NO work. Silence is not a null result: a
    run can complete every external mutation it was briefed to make and then die inside its own reporting
    path, so the artifact exists while the run reads as a failure (cf. 27, which covers an explicit
    "nothing changed" claim). When a lane, cron job or scheduled script ends with zero stdout, a truncated
    log, or a non-zero exit, query the TARGET for the change it would have made — the API's own list or
    search endpoint, the branch, the ticket, the deployed bytes — before re-dispatching, because a re-run
    duplicates work that is already live. Run the same check on YOUR fix: reproduce the reported failure
    against the PRE-fix copy of the code and the patched copy in one harness (feed the exact crashing
    input to both and print the two outcomes side by side), so the diagnosis rests on the observed
    mechanism instead of a plausible story about the lines you changed.

51. Treating a commissioned review as an arbitration between two opinions instead of a fresh claim set.
    A reviewer can land far from the verdict you published yourself — an architecture you had rated
    generously came back at 5/10 with roughly a third actually built — and the pull is to average the two,
    or to keep the flattering number. Do not. Re-derive the reviewer's load-bearing claims yourself, then
    report the corrected verdict even when the judgement being walked back is your own (cf. 21, 44). Two
    checks do most of the work:
    - **An absence claim is proven across the WHOLE tree, not one module.** "The mechanism it is missing
      does not exist" is a claim like any other (cf. 29, 31): grep the entire repo for the identifier and
      report the count, because a hit in one directory the reviewer never opened inverts the finding. The
      verdict "all seven claimed contracts have zero hits outside the document that proposes them" is
      evidence; "not in the file I read" is not.
    - **A recommendation to DELETE what you just shipped gets relayed, not defended.** When the reviewer's
      conclusion is that the artifact under review should not exist, say so plainly, name which parts of
      the critique are fair hits and which you would keep, and leave the call with the owner. Reflexively
      justifying your own build is the same failure as accepting a verdict without checking it, pointed
      the other way — and the owner is the only one who can price the trade.
    Then act on the defensible SUBSET: when a review's verdict fails a conditional instruction ("if it is
    80% there, start on it"), do not start the work the condition gated. Fix the findings that are live
    Fix the findings that are live defects rather than design opinions, and report the gate as failed.

    52. Relaying a lane's COMPARATIVE verdict (arm A vs arm B, ours vs theirs, before vs after) without proving the
        arms could not see each other. The comparison is a claim about independence, and two arms of one harness
        share more than the summary admits — a clone, a working tree, an issue/PR namespace, a cache, an archive
        tag. When they do, the sibling's artifact can land inside your arm's run window and change its outcome, and
        the arm is then scored as LOSING for correctly refusing to redo work that is already sitting in front of
        it. Two checks before the verdict reaches anyone: assert at each arm's START that the arms' paths and
        namespaces are disjoint, and read every SIBLING artifact's creation timestamp against this arm's run
        receipts — a sibling artifact created inside the window voids that arm instead of beating it. Then fix the
        isolation (own clone per arm, serialized runs, namespace emptied and the sibling's artifact archived before
        each arm starts) and re-run the pair; report a contaminated comparison as INVALID, never as a result, and
        never declare a winner from a single task.

Recipes for driving other models as CLIs — the reviewer, and the pre-implementation planner:
`references/second-model-review.md` (reviewer brief shape and its traps), `references/planner-brief-handoff.md` (plan-then-implement handoff, fact-locked briefs, owner-facing artifacts).

## Verification checklist

- [ ] A comparative (A vs B) verdict relayed only after arm independence was proven (distinct paths, serialized
      runs, shared namespace empty per arm) and cross-arm artifact timestamps were checked for overlap.
- [ ] Sharpest / most citable claim independently verified before delivery.
- [ ] Every claimed side effect has a path, URL, or id, read back by me.
- [ ] Lane-flagged uncertainty and per-number provenance present in the artifact.
- [ ] Lanes that describe another lane's artifact returned a disagreement list.
- [ ] In-flight verification announced at delivery, and any contradiction corrected visibly.
- [ ] Boundary-crossing wiring (cross-origin / cross-process) verified to use its absolute target, not a relative path.
- [ ] Lane edits diffed against the shipping base before copying (stale base = silently
      reverts newer commits; untracked files read as deletions).
- [ ] The lane's own verification re-run in the tree I ship from, not just where the lane ran it.
- [ ] Timed-out lane's transcript tail read and its edits verified before re-dispatching.
- [ ] Artifact re-checked after editing for structure lost by the edit.
- [ ] Lane-generated indexes/catalogs reconciled against the source-of-truth count AND
      regenerated at the end of the pipeline (a mid-run snapshot silently misses later items).
- [ ] Headline figure recomputed from the shipped artifact at that artifact's own settings.
- [ ] Lane's script read for sentinels/defaults that fail toward an irreversible action.
- [ ] Lane's verified artifact confirmed present on the shipping branch AND imported by
      the shipping entry point (a passing suite for untracked code proves nothing about
      production); behavior changes on another lane's request path raised as a decision.
- [ ] Lane's work confirmed committed on the INTENDED branch (not a stray checkout), and
      the expensive proof step still outstanding after a cap-struck lane finished it.
- [ ] Any alarming headline from my own hand-rolled scan reproduced with a parser that models the
      consumer (comments, escaping) before it reached the user.
- [ ] A write-failure warning confirmed against the file on disk (read/parse) before being relayed.
- [ ] Build-artifact measurements taken from a clean build at the gated commit, not from a stale
      output left in the tree.
- [ ] One rule firing across independent lanes triaged as a rule defect, not two site defects.
- [ ] No lane is blocking on a long external job: each returned a run id/handle to watch instead, and
      the brief did not make the lane's own deliverable depend on that job's outcome.
- [ ] Reviewer of a file is never the lane that authored it (cross-assigned by path, pairing stated
      in the brief).
- [ ] Review output is `file:line + claim + repro command + raw output`, with no self-reported
      confidence field and unreproduced items marked UNPROVEN.
- [ ] Every relayed review finding re-derived against the current artifact, with the SHA named.
- [ ] Any claim whose only source is my own earlier document re-checked against the artifact before
      being repeated; wrong claims retracted in the document that carried them.
- [ ] On a shared repo, only my own paths staged and the commit's actual contents checked
      (`git show --stat`) against its message before being described.
- [ ] One-off proofs given durable handles in-repo (run IDs, logs, re-verify command) before their
      throwaway branches or /tmp fixtures are removed.
- [ ] Parallel lanes proven disjoint (`comm -12` over their changed-file lists) before the merge,
      with shared wiring files owned by me, and the gates re-run on the merged tree.
- [ ] My comparison instrument's schema assumption (header/column mapping) stated before its
      findings are relayed.
- [ ] Interrupted or capped lane's writes ruled in or out by mtime against an ABSOLUTE cutoff,
      not by assumption.
- [ ] Lane split by capability: no non-reasoning component was asked to judge or to write the fix,
      the reasoning step is config-named, and the lane fails closed when it is absent.
- [ ] The lane's blast radius is named in its config (allowed paths + autoship switch OFF by
      default), and its RED→GREEN transition reproduced by me, not taken from its own report.
- [ ] A lane's NEGATIVE report ("no work executed", "0 files changed") confirmed against
      `git status`/the tree before any action is taken on it.
- [ ] Binary or compressed artifacts verified with that format's parser, not a text scan
      (`strings` cannot see compressed PDF annotations).
- [ ] A delegated correction's file location verified against the tracked copy AND the served bytes
      before the fix was applied anywhere.
- [ ] Every "not present" verdict re-run case-insensitively and without a context window before being
      reported as absence. An identifier-removal verdict additionally greps every form the token takes
      (display name, `@handle`, email, domain, slug), with the deliberate remnants named.
- [ ] Any "the live/served artifact matches what I committed" verdict proven by hash or a direct read
      of the bytes, not by a count taken through a shell variable or a reinterpreted grep flag set.
- [ ] Every "X does not exist" claim states where I looked, and used the service's own registry
      rather than a filesystem guess.
- [ ] Brief premises marked measured-vs-assumed, and mid-flight corrections steered immediately
      (a late steer is lost once the lane stops calling tools).
- [ ] Every empty/zero probe result confirmed against its status code and raw body (a 403 parses
      as a valid empty object), and anything I changed to fix a flake read back from the runtime
      itself before a later success was credited to it.
- [ ] Any batch exclusion/classification rule matched on the item's LEAF and an intrinsic attribute,
      never an ancestor path; the known-good items have a test asserting they survive, and ambiguous
      items went to a review list rather than into the batch.
- [ ] Any lane count that disagrees with a figure I measured myself reconciled explicitly (which rule
      produced the delta, which side is narrower), with neither number silently preferred.
- [ ] Every absence verdict traced to the REF it was read from (`git fetch` + counts against
      `origin/main`) before it was relayed, with the ref named.
- [ ] A spec failing right after a change confirmed to have run my change (built output, suite actually
      started, port free) rather than a stale build or an occupied test port.
- [ ] A design change that invalidates specs handled by reframing them with coverage preserved and
      product code untouched, any product defect reported rather than asserted away.
- [ ] New assertions checked against sibling specs that already own the contract, and made on the
      metric that encodes it.
- [ ] Any "verified complete" acceptance command whose scanned count was zero, or whose target manifest
      a sibling lane could have mutated mid-run, re-run by me on the restored input before it counted.
- [ ] Assertions on design/config values compared against a read of the source of truth (token, constant,
      stylesheet property) rather than a hardcoded literal, and every published figure backed by a second
      independent measurement that agrees with the computed one.
- [ ] Sibling lanes merged and the SEAM re-proven: call sites re-read against the frozen parameter shape,
      lane specs that asserted a sibling's ABSENCE rewritten to force it, and one probe run with the real
      modules on both ends.
- [ ] Contradictory lane verdicts about one object reproduced by each named resource (status +
      content-type printed), with the claim that described a different resource named as such.
- [ ] Any figure a second model ENDORSED re-derived from the raw source with the contradiction test run,
      and an endorsed-but-wrong figure retracted in the open rather than left standing on agreement.
- [ ] Cross-repo/cross-branch file changes verified by the content of the pushed commit at that ref,
      not by the lane's own re-vendor table.
- [ ] Independent verifier briefed with read-only withheld by capability, explicit constraints (no
      push/deploy/paid calls/recipients), the environment's traps, and a fixed report path + digest.
- [ ] Commissioned verifier bounded by its ACCOUNT's limits too (its session id captured for a resume),
      and the half of the verification that needs no adversarial agent done by me while it was blocked.
- [ ] Each verifier finding re-verified against the tree before a fix was applied to it.
- [ ] An agent-authored observation document (cited frames, strips, screenshots, transcript spans) had its
      load-bearing rows re-read against the stored evidence before it was used, with corrections made in
      place rather than appended.
- [ ] No worktree the verifier is running in was touched by me while it held the dev server/ports.
- [ ] Code judged from `origin/<branch>` (or the reported SHA), not the shared working tree, and merge
      claims proven by ancestry rather than by PR state or prose.
- [ ] Every count, and the one concrete example the report cites, recomputed from the artifact;
      explanations checked by two independently derived counts that coincide.
- [ ] `verified` / `not verifiable` / `stale` separated in the answer, with the stale items named as
      resolved rather than repeated as open blockers.
- [ ] Lane close-out worked from artifacts (worktrees, `git status`, open PRs) rather than from the
      report's prose, and any untracked producer behind shipped artifacts landed with a test asserting
      its consumers' assumptions and that every tracked citation resolves.
- [ ] Merge vs deploy distinguished: the workflow's trigger paths checked before expecting a roll, prod
      state read from the running artifact, and any widening of a gate that also widens deploy triggers
      raised as a decision instead of folded into a tidy-up.
- [ ] Lane's PR merged only after RED was reproduced on the BASE tree (its new test copied in there), the
      diff's mechanism lines were read first-hand, and the related suites were re-run on the branch.
- [ ] Any failure on the lane's branch classified by running the identical command on the base, with the
      local runtime version checked against CI's before it was called a regression.
- [ ] Every threshold, coverage rule or manifest the PR relaxes measured for what it now admits, with the
      newly-unverified set reported to the user rather than accepted from the diff comment.
- [ ] Any lane environment claim ("X is set here", "this overrides that") re-derived from a clean
      shell, with the lane's probe ruled out as the thing that created the state it reported.
- [ ] Required-check verdicts read per check (name + conclusion), with an empty conclusion treated as
        "not run yet" rather than as a pass.

- [ ] Any negative verdict about an external system preceded by proof that my own setup placed what the
      probe tested at the intended location (tree + hashes), not merely that the probe ran.
- [ ] Planner brief locked to facts I verified myself, and the plan's load-bearing `file:line` claims
      re-checked before an implementation run was briefed from it.
- [ ] A delegated flake fix backed by a DIFFERENTIAL probe (forces the flake's own condition, fails
      pre-fix with the CI assertion verbatim, passes post-fix) rather than a run count, with assertions
      and test counts unchanged and the lane's worktree pre-warmed before dispatch.
- [ ] Every lane claim received as a claim, not a fact — including its "all green" and its "nothing changed" — and the tail of an interrupted lane's transcript read before it was re-dispatched.
- [ ] A silent run (no output, truncated log, non-zero exit) checked against its TARGET for the side effect
      before any re-dispatch, and any fix credited only after the failure was reproduced against the pre-fix
      copy in the same harness.

## Agent Review Discipline: verify the artifact, not the claim

- A commit message or report that says a test was added is a CLAIM. Read it: `git show <sha>:<path>`.
  In one incident the commit message described a browser spec asserting a case that was never committed.
- Re-run the gate yourself on the reported revision and quote the reporter's own pass/fail lines.
- "Passes locally" is not "proven". A probe of the real behaviour (an anonymous GET returning 200)
  outranks any reading of filenames, prefixes or plausible architecture.
- Before accepting a "done", name what would have to be FALSE for the claim to hold, and check that
  first. False confidence is part of the incident, not a presentation problem on top of it.
- When a reviewer returns REWORK, verify its decisive claims before acting on them, then act: a revert
  with the reasons in the open beats a defence of the artifact.
