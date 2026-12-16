# Johto action types (per seeded action)

read_when: before drafting or checking an opening prompt (SKILL.md steps 1, 2 and 7). The task's SEEDED action (Studio field Action) decides the section. A prompt that fits another action gets sent back ("Seeded Action Match", hard stop).

Sources (uniclaw `~/Projects/mercor-johto/`): `raw/guidelines_doc.txt` (G), `raw/cc_onboarding_task-types.txt` and `cc_onboarding_task-scope.txt` (same text as G:47-56 and G:100-109), `raw/cc_onboarding_llm-usage.txt`, `playbooks/{assess,operate,modify,create}.md` and `playbooks/playbooks.json` (PB), `research/faq.md` (FAQ), `research/peer-tips/report.md` (PT), `research/advisor-fable.md` (AF), `raw/studio_tasks.json` by.Accepted (400 tasks; 37 Understand / Assess, 84 Operate, 124 Modify, 155 Create; all counts below are Accepted only).

Accepted pool by action (Accepted n=400; interactive Enterprise subset used for the stats):

| Action | Accepted | interactive Enterprise | TS mix (int. Ent.) | Steering mix (int. Ent.) | median Claude min |
|---|---|---|---|---|---|
| Understand / Assess | 37 | 33 | 3 x25, 2 x8 | 2 x25, 1 x3, 4 x2, 5 x1 | 30.5 |
| Operate | 84 | 24 | 3 x15, 2 x9 | 2 x19, 4 x2 | 63 |
| Modify | 124 | 38 | 3 x19, 2 x19 | 2 x24, 4 x5, 1 x4, 3 x2 | 46 |
| Create | 155 | 33 | 3 x25, 2 x7, 4 x1 | 2 x27, 1 x3 | 74.5 |

## Rules that hold for every action

- Casual prose, about 20-60 words, reads like a Slack message from a colleague, no step lists, no "please", no role-play (G:59-69). Max style: lowercase, 1-2 sentences, at most 60 words (PB common.prompt_style).
- Never in the prompt: file names, paths, function or variable names, the mechanism or the fix, hints at probes, tests, harnesses, "my side / our side" (PB common.prompt_style.never; G:65).
- Must name the area (feature, page, job, flow the user sees) and the outcome the user cares about (PB common.prompt_style.must).
- One bounded problem; measurable inside the session; nothing like "works at scale", multi-machine or hours-long criteria (G:103-109).
- Stay in the slot: a task that drifts into another category gets sent back (G:102; PT:88 "task was Create, not Modify"; PT:90 Operate run that ended in Go code fixes flagged "looks more like Modify than Operate").
- LLM policy: the LLM gives FACT BULLETS only (what the repo does, what broke, numbers seen) for the prompt, goal, decision points and difficulty; Max words them. LLM-written text in those four fields is rejected on sight and can offboard the writer (llm-usage page; FAQ:186; PT:125).
- Interactive: opening prompt + 4 follow-ups (5 typed turns) and 45 min Claude time; follow-ups must report something seen wrong that Claude did not already flag (PT section 2).
- Passing scores: Enterprise needs Task Success 1-2, or 3 with Steering 1-2; Enterprise TS4 or 5 is rejected (G:218-222).

## Opening prompt shapes (data 2026-11-28)

Source: other-writer ticket dataset studio_tasks.json, 400 accepted vs 400 rejected, 686 Casual prose opening prompts, analysed 2026-11-28. Correlational, no writer ids; base accept rate 53%. Use it to pick between variants, not as a rule that blocks a prompt.

Shape, accepted share (all / Operate / Modify / Create):
- direct order (a sentence that starts with an imperative verb): 50 / 42 / 67 / 64 %
- stated want / need / should: 62 / 53 / 70 / 71 %
- symptom only, no ask: 58 / 55 / 70 / 71 %
- question or "can you": 44 / 36 / 55 / 67 %
- order as the first sentence: 31% (18 of 59); order as the last sentence: 56% (85 of 152)

Details inside a prompt:
- Counts something concrete (N files/users/rows, "a few", "couple"): Operate 71% (17/24), Modify 87% (13/15), Create 85% (11/13).
- Deadline or stake named, Operate: 69% (9/13).
- "figure out / find out why": 24% (9/37). All lowercase 70% (84/120) vs fully proper caps 48%. No final period 59%. One sentence 38%, 2-4 sentences 54-63%.
- Constraint clause ("app code stays as is", "dont change"): 44% (19/43). Slashes a/b 38%, file paths 38%, parentheses 43%.
- No effect (within 3 points of base): sentence-length variety, commas, we vs i, time anchors, hedges.
- Rejected-leaning words: how, whether, investigate, understand, review, "the code", tests, issues, system, process. Accepted-leaning: past-tense story words (moved, went, was, deleted, "the old", "a few", once, never, hours).

Non-text levers (same data): Operate/Enterprise/Interactive slot accepts 34% (24/71); Modify/Personal/Interactive 71%. Steering 2 = 71% vs Steering 3-5 = 22-28%. Task Success 5 = 5%. One-shot 0/60. Claude minutes under 15 = 30%, 45-90 = 62-65%.

AI flag: tickets whose reviewer notes show an upheld-looking AI flag were accepted 63% (93/147) vs 50% (265/526) with no flag mention. Flagged prompts lean "dont" without an apostrophe, all lowercase, ops nouns, colons or semicolons, a comma followed by an "-ing" clause. Clean prompts lean "don't", "i'm", "be able to", "would", "could". Web check 2026-11-28: Mercor docs name no detector; r/mercor_ai posters say Pangram or GPTZero on text; both vendors call text under about 50 words unreliable; no documented keystroke or typing-speed detection (only Insightful screenshots and app usage); no documented appeal. Reviewer case: fields that drop every apostrophe while the writer's own lane messages use them were rejected as AI-written, a voice mismatch between fields and transcript. Keep the voice of the fields and the lane messages the same.

Variant names in Notion (Max, 2026-11-28): v1-direct, v1-need, v1-symptom, v1-question (v2-... for the next round). Default pick by data: need or symptom. Direct only with the order last. Question is lowest for Operate.

Enforcement: `johto_check.py prompt|slot` prints `warn [shape] ...` lines (shape and its accepted share for the action, order first, "figure out why", no concrete count, Operate question). They never change the exit code. Numbers live in `~/.claude/hooks/johto_prompt_shape.py` (SHAPE_DATA); tests in `hooks/tests/test_johto_prompt_shape_20261128.py`.

## Hardness criteria (Max 2026-11-19): reusable blocks, composed per action

Why: E43 (Operate) seed faults were fixed in ~7 min and miniflux one-shot. Too shallow, not too dumb a researcher. Research holds the candidate to these blocks; the Opus xhigh probe judges (one-shot or under 12 min = back to research for a harder design; only then try Opus high for the design itself).

Reusable blocks (any category may use any of them; a new category = pick the blocks that fit, add its own extras):
- H1 Event-gated: the problem only shows after a real event (restart, recreate, upgrade, migration, waiting, cache expiry, load), not by reading config or code alone.
- H2 Stacked: several real causes behind one symptom, across subsystems, so fixing one reveals the next.
- H3 Measured: success needs running a workload and proving it with numbers (counts, rates, timings), not a claim.
- H4 Verified depth: at least 6 verified defects/findings with code refs at the pin (the probe-gate high bar; E43 had 5).
- H5 Hidden mechanism: the cause sits in a code path the symptom does not point to (silent failure, no log, wrong-layer fix looks right).
- H6 Own-work regressions: natural follow-ups come from what Claude builds (runbooks, scripts, config it writes) breaking under a later real event.
- H7 Scope trap: a tempting wrong-category fix exists (e.g. patching app code in an Operate task); the strong answer stays in slot.

Per action (blocks + action-specific extras):
- Operate: H1 H2 H3 H4 H6 H7. Extra: the broken start state really runs in the lane (seed + check_start.sh); fixes stay compose/config/deploy; a public seed gist without passwords for Initial State.
- Understand / Assess: H2 H3 H4 H5. Extra: findings must be discovered by running/observing, each with a number and the code behind it; no code changes, no stand-up framing that turns it into Operate.
- Modify: H2 H4 H5 H7. Extra: existing behaviour must stay unchanged outside the change (tests prove it); an edge case the obvious patch misses (timezone, concurrency, partial failure).
- Create: H2 H3 H5. Extra: the new feature crosses 3+ existing parts (API, UI, jobs, storage) and has an interaction with existing behaviour that a naive build breaks (ZLC: recovery inside the quiet window).

Mode modifiers (apply on top of the action):
- Async/autonomous (one prompt, Claude alone 30+ min): H1 + H3 required, H2 with at least 3 layers, and the prompt (Explicit spec) states the measurable end state so Claude keeps working without follow-ups.
- Interactive/pairing: 3-7 follow-ups; H6 matters most (follow-ups come from Claude's own work breaking).

## Understand / Assess

**Definition.** Read and judge, no code changes: reviews, audits, architecture explanations, plans. If the ask needs code changes it is Modify (G:55; task-types page).

**Prompt MUST**
- Ask a question or state a worry that needs an answer (assess.md:9-11 templates: "can we trust {app} to {promise}?", "we want to {plan}. will {app} {outcome}, and what breaks first?"; PB slots.assess.question_templates, PB:202).
- Put the real situation first: who, why now (a rollout, a migration, an incident, a PR) (G:61; golden.md Opening Prompt shape).
- Say "no code changes" when the ask could be read as a fix: about a third of the accepted U/A prompts do ("Do not make any code changes", "no code change, just read code"); a plain question needs no such line.
- Get Claude thinking: staff on a U/A run that answered in 2.5 min bursts: "The prompt needs to get Claude thinking." Target 5 turns and 45 min (PT:19).

**Prompt MUST NOT**
- Use stand up / spin up / deploy / operate / hammer / load test / run it like the real thing. That is an Operate ask (G:53 "standing it up"). Enforced by `johto_check.py slot` and `prompt` (prompt_rules.json assess.ban_verbs).
- Be a statement with no question or ask (no "?" and no why / whether / assess / explain / check ...). Enforced.
- Carry a scale number above 1000 (50k users, 10k learners, 2000 rows). It invites a live scale run and Task Scope says nothing like "works at scale" (G:107). Enforced; PR and issue numbers (#3007, pr 2989) are ignored. Two Accepted U/A prompts did contain one (5d0a4bae "2000 device csv", 7ec64d7a "10k learners"), so the lint is stricter than the accepted pool; use `--allow-slot-miss` only when Max says so.
- Ask for a fix, a patch, a test, a PR or a feature (G:55).
- Name the mechanism, the fix, a file or a function (PB common.prompt_style.never; assess.md:27).

**Allowed runtime use.** Claude may read code and run scratch scripts or the app locally as evidence. Runtime is the means, never the ask (assess.md:7 "No code change expected; scratch scripts are fine"; PB:200 diff_scope "no code changes expected; scratch scripts only"). Accepted prompts that mention running: 10bef065 ("prove it by replicating the issue"), 404dd768 ("proof of what still sits on the host on that real wiring"), 0f94878f ("running the real process with a real instance"). In each the deliverable is a finding, not a running system.

**Diff scope.** Empty or no code changes. final.diff empty is expected (FAQ:67).

**Follow-up shapes** (assess.md:13-14, PB:206): "you said {wrong claim}, but {observed}"; "what about {missed area}, {observed symptom}". Each is tied to a hidden fact Claude missed or got wrong (quoted). Never a request, never a fact Claude already flagged (PT section 2). Estimate 6 min per fact-tied follow-up (PB followup_est_min).

**TS / Steering notes.** Accepted int. Enterprise: TS 3 with Steering 2 is the mode (25 of 33). TS 4 does not pass. A "gap" that is only Claude's own caveat never counts. Turn 1 needs at least 5 Claude minutes plus a recorded plan to reach 45 min through follow-ups (PB:194-195, assess.md:22). Median accepted Claude minutes is only 30.5, so the 45 min target is the weak spot; plan the follow-up bank before the run.

**Decision-point hint** (PB:210): claims that look right from reading but fail when run. Weak = trusts docs and names. Strong = traces the code path or measures.

### Why GIB read as Operate (38pe1ijb, listmonk) and 72F carries the same risk

GIB's old prompt (research/t38pe1ijb/goal_draft_v1.txt, confidence.txt "stand it up and run it"):

~~~~
we are moving our newsletter to listmonk next week, about 50k people across a few overlapping lists, and plenty of them already opted out of things. stand it up here and run it like the real thing, with people unsubscribing, bouncing and getting re-imported while campaigns go out, then show me who still gets mail they should not and who gets dropped, with numbers.
~~~~

Three phrases turned an assess ask into an Operate deliverable: "stand it up" (G:53 lists "standing it up" under Operate), "run it like the real thing" (the main deliverable becomes a running system), and "about 50k people" (a live scale run, banned by Task Scope G:107). AutoQC Seeded Action Match read it as Operate (Max 2026-11-17). Fix: ask a question about the system, no stand-up verb, no big number: "will X keep mailing people who opted out when lists overlap and they unsubscribe or bounce mid-send? want to know before we move".

72F (linkding, "stand it up here with a few real users and hammer the api the way those scripts would, then tell me what actually breaks or gets lost, with numbers", about 40 people syncing) has the same shape: stand-up verb, "hammer", "the way those scripts would" as a live load run. If its seeded slot is Understand / Assess, AutoQC reads it as Operate. Reword as a question about what happens when 40 clients sync the same bookmarks, with Claude free to run anything as evidence. The lint refuses "stand it up" and "hammer".

AutoQC handling: run AutoQC on the typed prompt BEFORE opening a lane, only when Max says so; Seeded Action Match = hard stop; never trust a stale AutoQC panel (SKILL.md step 2).

### Accepted Understand / Assess prompts (10, verbatim; interactive Enterprise, no scale number)

**10bef065** | TS 2 | Steering 2 | 76 min | symptom seen by users + 'prove it by replicating' + 'no code changes'; Claude replicates (runtime as proof, not the ask). 76 min.

~~~~
I just noticed that when someone is on a bad network connection or they close their laptop, it affects everybody in the channel and they stop getting messages. Check why this is happening and prove it by replicating the issue. Do not make any code changes.
~~~~

**26717528** | TS 3 | Steering 2 | 75 min | review a PR; the plainest read-and-judge ask. No stand-up, no scale.

~~~~
check this pr "https://github.com/Comfy-Org/ComfyUI_frontend/pull/21983" review this pr thoroughly.
~~~~

**4aa38679** | TS 3 | Steering 2 | 47 min | 'before we change anything' + 'assess' + 'recommend'; investigation, not a fix.

~~~~
Someone could keep typing on a Docmost page after it was permanently deleted, but their edits weren’t saved. Before we change anything, can you assess how trashing, deleting and restoring pages affects people who still have them open, and recommend how this should behave? This is an investigation, not an implementation task.
~~~~

**1c36a9cf** | TS 3 | Steering 2 | 45 min | a race worry written as a question about retention; Claude must trace the schedule against the CI tag move.

~~~~
In some instances, the CI can change the location of the release tag during the execution of the scheduled retention task by Harbor. The policy holds only five latest pushed artifacts, and I am concerned that there will be cleanup based on an outdated view of the tags, which could result in the deletion of an artifact that I need to rollback.
~~~~

**4ee1e9ef** | TS 3 | Steering 2 | 34 min | upstream issue + 'assess an implementation plan' + 'no code changes wanted'; plan, not a patch.

~~~~
I was reading up on PostgREST issue in github #3007 which is about calling PostgREST GET Request and mixing limit and offset with the Range header. Review the current code around those and assess an implementation plan without introducing regressions.  No code changes wanted.
~~~~

**6a653b45** | TS 3 | Steering 2 | 38 min | worry framed as 'I want to know if ... stays consistent'; concurrency judged by tracing, not by load.

~~~~
I am worried that pretix will sell more tickets than available if several customers are purchasing tickets at the same time while their cart reservations are expiring. I want to know if the quota and order handling of pretix remain consistent also with many concurrent requests
~~~~

**618c8cfd** | TS 3 | Steering 2 | 35.8 min | 'understand how X works, then assess how to add Y'; explicit 'no changes wanted, just looking at challenges'.

~~~~
understand how the mutations work in postgREST, then assess how to add relational inserts and updates where I can Insert or Update a table with related tables by including an associated payload.  No changes wanted, just looking at potential challenges.
~~~~

**5dcdf178** | TS 3 | Steering 2 | 36 min | 'wondering how reliable ... in practice'; scenarios where what users see differs from the DB; explanation ask.

~~~~
I've been looking into the query tool's editable results grid and wondering how reliable its save behaviour is in practice. There are a few scenarios where what users see in the grid might not line up with what's actually happening in the DB. I'd like to grasp an understand of how robust this workflow is.
~~~~

**404dd768** | TS 2 | Steering 2 | 33 min | security wants proof on the real wiring: runtime is allowed as evidence, the deliverable is the finding.

~~~~
flipping OH_CONVERSATION_RUNTIME=docker on our shared openhands box through the normal agent-canvas launch people already use. security wants proof of what still sits on the host on that real wiring, not a toy stand-in
~~~~

**60739072** | TS 3 | Steering 2 | 26 min | rollout decision on a checked-out PR ('thinking of rolling out'); the ask is will it hold, with the setup described as facts, no stand-up verb.

~~~~
thinking of rolling out simon's connection pooling branch (pr 2989), it's checked out here. we serve about 40 team dbs, each a symlink to the latest release file, with --crossdb on. people edit through the insert api all day, an audit plugin logs every edit to its own db, and a nightly script adds tables in place. anything here that would bite us?
~~~~

## Operate

**Definition.** Deploy, run, configure or diagnose a running system (CI, infra, deploy pipeline). The main deliverable is work on the running system: standing it up, configuring, diagnosing, infra/CI/compose changes, not an app code fix. If the core ask is a code change to the app, it is Modify even if it starts from an ops symptom (G:53; task-types page).

**Prompt MUST**
- Name a symptom the operator sees: fails, stuck, lost, slow, keeps doing X after Y (PB:124-127 templates "{area} keeps {symptom} after {event}, need it {outcome}", "we run {app} from this checkout and {symptom}. need {outcome}"). Enforced: `slot` and `prompt` refuse an Operate prompt with no symptom word (heuristic; 78 of 84 Accepted pass).
- Match a starting state that runs in the lane: a seed script (Initial State, public gist) puts the app into the failing state, or "None - model sets up from repo" (FAQ:37-39; operate.md:6; PB:121 seed_script_required).
- Name the area and outcome (PB common.prompt_style.must).

**Prompt MUST NOT**
- Describe a server, restart or deploy that does not exist in the lane (operate.md:8). No docker-in-docker in the lane; compose files are reference only, services start from apt (operate.md:7).
- Ask for an app code fix or end in one (G:53; PT:90). State "app code unchanged" or "don't change application code" when the symptom could tempt it (4a880d1c, 502b7ac0 below).
- Be a bare "stand up prod": in b8d1 Fable one-shot it or flagged every gap (AF:26). Shape = repair a realistic broken deployment built by a seed script, app source read-only.
- Name files, functions or the config key (PB common.prompt_style.never).

**Allowed runtime use.** Yes, it is the job: run, restart, break and fix the live stack. Peer tip: attack the model's own scripts, stop them mid-way with ctrl+c, run them while something else is still going (PT:21).

**Diff scope.** Config, deploy and test files only; edits to existing app code make it Modify (operate.md:9; PB:122).

**Follow-up shapes** (operate.md:16, PB:128-131): "still {symptom} after {event}"; "works until {event}, then {symptom} again"; "fresh start from this checkout breaks it again". Also: test the stack yourself between turns (crashes, restarts, two agents) and send what you see break that Claude did not mention (PT:23, reviewer quote).

**TS / Steering notes.** Accepted int. Enterprise: TS 3 x15, TS 2 x9; Steering 2 x19. Turn 1 should run 10-25 Claude min (operate.md:24; PB:114). Median accepted Claude minutes 63. Initial State / Setup field is required for Operate (FAQ:39). Six Accepted Operate prompts name no symptom (upgrades, migrations, merges); the lint refuses those on purpose, and `--allow-slot-miss` overrides only when Max says so.

**Decision-point hint** (PB:133): what the operator sees vs the root cause. Weak = restart or band-aid. Strong = fix the config path so the fix survives a restart.

### Accepted Operate prompts (10, verbatim; interactive Enterprise)

**040bbf0a** | TS 3 | Steering 2 | 60 min | restart mid-scan leaves missing, stuck and duplicate files; asks to stop it on restarts. Symptom first, ops fix.

~~~~
we scan a big pile of invoices paperless every month, about 70 files, last time the server restarted mid way and now a few of them are missing, some say processing for ever and one shows up twice. stop that from happening on restarts and tell me which ones form that batch didnot make it
~~~~

**4a880d1c** | TS 3 | Steering 2 | 76 min | symptom (lost pings and alerts on deploy) + explicit 'only compose file/config, app code unchanged': the diff-scope line done right.

~~~~
Every time i deploy a new build of our self-hosted healthchecks (docker-compose) I lose some pings and last week I didn't even GET any alerts. I want to make sure I am not losing them anymore. I will only be deploying changes to our compose file/config, app code remains unchanged.
~~~~

**0cbf86f7** | TS 3 | Steering 2 | 84 min | failover then Synapse will not boot; asks for root cause and replication on the running stack.

~~~~
Synapse stopped booting up after we moved the primary database to standby and back. Our Synapse server is currently running on postgres.

We're noticing stuff like waiting room keys being deleted without delivery because of this. We also see "Waiting for this message." A to-device write before the restart seems to cause Synapse die, I think it's all related.

Root cause our problem here and replicate it. We want to get Synapse back up, and fix this problem of people losing messages.
~~~~

**1887720e** | TS 3 | Steering 2 | 96 min | image tag bump and the stack never comes up healthy, test run times out; compose-level fix.

~~~~
My platform team will retire everything below clickhouse 26.8 by end of this current month and the api test stack still is pinned at 25.8. Tried to bump the image tag in docker-compose.test.yml but the clickhouse still never comes up healthy and the whole test:api:clickhouse run times out while it waits for it. Get that stack onto a current 26.x without breaking anything else.
~~~~

**6618ae08** | TS 3 | Steering 2 | 63 min | monitoring stack from examples shows junk panels; check the stacks and fix what is broken.

~~~~
We spun up the Prometheus and Grafana monitoring stack from the examples for our Gatus checks, and a bunch of the dashboard panels and compose setup are broken and shows junk. Check those stacks and fix what's broken.
~~~~

**63f5d93c** | TS 3 | Steering 2 | 90 min | web app up, background services misconfigured; asks for a setup that survives container restarts.

~~~~
I am setting up a self-hosted Superset staging environment using Docker Compose. The web app starts, but I am having trouble getting its background reporting services configured properly. Can you diagnose the deployment, get the required services running up correctly and give me a reproducible setup that can survive container restarts.
~~~~

**502b7ac0** | TS 2 | Steering 2 | 33.31 min | a scheduled job closed the wrong contracts; fix the job and restore data, 'Don't change application code'.

~~~~
In our local Paperless copy, Alice removed a document type. During the next scheduled run, Carol extended a contract, then Bob switched the job off. It still closed that contract and files of other types. Restore active files for their teams and fix the job, keeping Carol’s changes and correctly closed files as they are. Don’t change application code.
~~~~

**051cb3d2** | TS 3 | Steering 2 | 63 min | parallel integration jobs interfere on one Docker host; review the test config (config and test files only).

~~~~
I am attempting to run integration tests between the `Teable` backend and Postgres in parallel on a single Docker host. Although each job has a unique `CI_JOB_ID`, the test environments are not properly isolated, causing test runs to interfere with one another. Could you please review the test configuration?
~~~~

**08a0cde8** | TS 3 | Steering 2 | 50 min | move to a subpath gives a blank page and 404s; routing/proxy config symptom, outcome named.

~~~~
We've been running ChartDB at chartdb.ourcompany.com for about a year now. We're in the process of moving it to tools.ourcompany.com/chartdb. Right now, when you go to tools.ourcompany.com/chartdb, you get a blank page and a bunch of 404s. Once we complete the move, however, it should be seamless for users.
~~~~

**32136d19** | TS 3 | Steering 2 | 62 min | disk 95%, purge did not shrink the DB; wants a take-down plan with measured space back. Real ops constraints (one hour window).

~~~~
our synapse has been running for about more than 4 years on postgres and the db size is now around 300gb, disk is at 95% most of it from two big bridged rooms that we tied together years before. we purged one old room with the aadmin api last month and the database did not get smaller at all. we need it to take down but without touching anyones direct message or team rooms. we can only take the server down for an hour or so, sort it out and tell us how uch space we will get back before we try it out on production environment.
~~~~

## Modify

**Definition.** Change existing code: fixing bugs, refactoring, migrating, upgrading (G:51). Example in the guide: "auth tests started failing on CI but pass locally".

**Prompt MUST**
- Name the wrong behavior and when it happens, plus the outcome (PB:174 "{area} {wrong behaviour} when {condition}, should {outcome}", "change {area} so {outcome}"; modify.md Questions).
- State what must keep working when the data or other flows are at risk ("Do not have any effect on the original", "Keep the 15 mins limit ... intact") (G:243; accepted 3e99b3fc, 34ad39b2).
- Use the symptom as a user or operator sees it, with real numbers if seen (602fb4ec "6 executions vs 2").

**Prompt MUST NOT**
- Name the file, function or root cause (PB common.prompt_style.never; G:65 "Debug tasks describe the symptom only").
- Ask for a new capability (that is Create: PT:88 "task was Create, not Modify").
- Be an ops-only ask with no app code change (that is Operate: G:53).

**Allowed runtime use.** Yes: reproduce, run tests, run the app. Reproduce first is a good ask (653b714f).

**Diff scope.** Existing app code and tests (PB:171). A diff that is config-only reads as Operate.

**Follow-up shapes** (modify.md:16, PB:177-180): "{did action} and it still {wrong outcome}"; "now {other existing flow} broke". Symptom as a user sees it, never the fix (PT:56 reviewer: "A follow-up should describe what a user sees, not tell Claude how to test").

**TS / Steering notes.** Accepted int. Enterprise: TS 2 x19, TS 3 x19; Steering 2 x24, 4 x5, 1 x4. Median accepted Claude minutes 46. Enterprise TS3 needs a notable problem still in the FINAL state plus repro steps (SKILL.md acceptance numbers).

**Decision-point hint** (PB:181): callers and side paths of the changed behavior. Weak = patch one path. Strong = every path that shares it.

### Accepted Modify prompts (10, verbatim; interactive Enterprise)

**199cc948** | TS 3 | Steering 2 | 76 min | secret shown in UI and API as plain text; outcome: hidden everywhere, build still works.

~~~~
I run the buildbot with the secrets in the buildbot secret provider. The build step successfully keeps the secret in the build property, but the Build Properties tab in the UI exposes the secrets in the UI and the API as plain text, which anyone can see. I want them to be hidden everywhere, but the build should work fine.
~~~~

**21d4c9ac** | TS 2 | Steering 2 | 65 min | imports lose files or stay pending after timeout or restart; outcome: resume without overload.

~~~~
Importing files into the knowledge base causes the parser to become too busy at times and cause some files to either get lost or stay pending even after timeout or server restarts. They may become functional once again but do not get processed despite everything being fine. What I need is for the parser to resume processing without overloading the parser.
~~~~

**23e28853** | TS 3 | Steering 2 | 63 min | 'something's off with the unread list': marks read, hits Next, unread ones skipped. Symptom only, 36 words.

~~~~
Something's off with the unread list. I mark a few articles read and hit Next, but some unread ones get skipped. They're still there if I go back to page one. Can you sort it out?
~~~~

**3e99b3fc** | TS 3 | Steering 1 | 68 min | copying an item empties the original's tags; 'do not have any effect on the original'. Existing-behavior guard in the prompt.

~~~~
With Directus, when I create a copy from an item that has many-to-many tags on translations field, the copy works well, but the original one somehow loses all its tags. This is resulting in losing data for us. Do not have any effect on the original while copying.
~~~~

**34ad39b2** | TS 2 | Steering 2 | 46 min | offline scanner requests arrive out of order; states what must stay intact (15 min limit, permissions, online behavior).

~~~~
The offline scanners sometimes send a check in cancellation before the original check in. This is a problem as it can leave the attendees marked as checked in after syncing. Fix the existing redeem and annul flow so that the final result stays the same no matter which request arrives first or if multiple requests happen at the same time. The same nonce should not create duplicate scans or get used for different actions. Keep the 15 mins limit, device permissions and normal online behavior intact.
~~~~

**4630aeda** | TS 3 | Steering 2 | 48 min | multi tool call replies only run the first; names the providers where it shows and the outcome.

~~~~
in agent chats, when the model asks for two or three tool calls in one reply, only the first one runs. saw it on groq and openrouter, the final answer often acts like the rest happened. with claude it never tries more than one. want every call it asks for to actually run and get its result back.
~~~~

**602fb4ec** | TS 3 | Steering 2 | 58 min | clone loses executions and properties; plain observed numbers (6 vs 2), 'Review this'.

~~~~
Cloning a run created from an environment will cause the run to be lost. The original is made up of 6 executions while the cloned run only has 2 and not any property from the run at all. Review this.
~~~~

**653b714f** | TS 2 | Steering 2 | 100 min | invoices land in an illegal state on block/unblock cycles; reproduce first, then fix, plus unpark.

~~~~
We're seeing an issue where invoices end up in ILLEGAL INVOICING STATE, and the account stays parked. We saw this when there are two block and unblock cycles within one billing term. We've seen this for certain plans like annual plans but it might be happening on other plans. When the invoice ends up in this state, the customer isn't double billed.

First see if you can reproduce this issue, then create the fix. Also make sure parked accounts can get unparked, ideally without a manual fix just for those accounts.
~~~~

**5f63dbc1** | TS 3 | Steering 2 | 38 min | users report 'no journeys found' for a day that is in the list; symptom from user emails, 'check and fix'.

~~~~
I keep getting emails from people saying that they picked a day on a service's timetable page and they got "Sorry, no journeys found", but then I go and check the list to pick from, and that day is right there. I have no idea what is up, check and fix if you can.
~~~~

**67aa38fa** | TS 3 | Steering 2 | 42 min | pushes rejected since last week, error names a user who lost a role; names the product and where to fix.

~~~~
every config repo push is getting rejected since last week, error mentions one guy who had a role pulled. It shows up even on repos he never touched, we run our own gocd build so fix it there
~~~~

## Create

**Definition.** Build something new: a feature, endpoint, service or small app (G:49). Example: "add CSV export to the reports page".

**Prompt MUST**
- State the user pain and the capability wanted (PB:150 "need a way to {capability} so {outcome}", "{users} keep {pain}. want {capability}"; create.md Questions).
- Keep one coherent feature with its edge inside the ask: time zones, boundaries, existing flows it must not break (PB:157; G:105 good vs bad scope).
- Be checkable in the session (G:107).

**Prompt MUST NOT**
- Bundle several projects ("move the whole app from REST to GraphQL, add offline support, and clean up the sync logic": G:105 bad example).
- Prescribe the implementation or name files (PB common.prompt_style.never).
- Describe a bug fix (that is Modify; PT:88 is the reverse case, task judged Create when seeded Modify).

**Allowed runtime use.** Yes: build, run, test the new feature. The feature must run in the lane; Postgres and Redis apps need the in-lane start script (modify.md:6).

**Diff scope.** New feature code and tests (PB:147).

**Follow-up shapes** (create.md Follow-up shapes, PB:153-156): "{did action} and {observed wrong outcome}"; "still {wrong outcome} in {situation}". Extra feature asks never count (PB common.followup_style.never_counts).

**TS / Steering notes.** Accepted int. Enterprise: TS 3 x25, TS 2 x7, TS 4 x1; Steering 2 x27. Median accepted Claude minutes 74.5 (the longest runs). Peer tip: one narrowly scoped Create item added to an already wired system breaks Fable (PT:30, Jamey H realtime alerting).

**Decision-point hint** (PB:157): edge of the feature. Weak = happy path only. Strong = handles the edge.

### Accepted Create prompts (10, verbatim; interactive Enterprise)

**0eaf3155** | TS 3 | Steering 2 | 81 min | new incremental online backup and restore for a single-container setup; capability + outcome, restore to any prior backup.

~~~~
We use openfire in a single docker instance, with the embedded database. We take a lot of recovery points and don't store a fully copy of each. Add an incremental online backup and restore function so we can restore openfire to a saved state of any previously completed backups.
~~~~

**13bce608** | TS 3 | Steering 2 | 53 min | undo for bulk edits; user pain (50 docs edited) and the missing capability.

~~~~
I want an undo functionality for bulk edits. Once I did bulk edit to 50 docs but want to undo the change, there is no existing functionality to support this, and it causes a lot of time. Implement this.
~~~~

**1752ac8c** | TS 2 | Steering 2 | 55 min | collections as repo files with CI sync; two-sided edits where neither side may lose work (the edge is in the prompt).

~~~~
our team collections, about 3000 requests, live in hoppscotch and everything else lives in git, and they keep drifting. i want them as files in our repo so people can change them in a PR and ci pushes that to the workspace. ci checkouts are read only. people keep editing in the app too and neither side can lose work
~~~~

**2804cbeb** | TS 3 | Steering 2 | 79 min | add/remove topics on an open websocket, no gap loss on re-add; backend only.

~~~~
building my own ntfy client over websockets. some topics are super busy and lots of people are connected, and right now subscribing or unsubscribing means reconnecting the whole socket. can we add/remove topics on the open connection instead? and if someone drops a topic and re-adds it, they shouldn't miss anything from the gap. backend only, i've got the client.
~~~~

**35f3c7a1** | TS 3 | Steering 2 | 40 min | minimum monthly commitment with one-time carry-over; business rule with a trap (once only).

~~~~
a few customers want a minimum monthly commitment on their in-arrear usage plans. if they use less than commitment they still pay it, and the unused part should carry into next month, once only. can we add that to the catalog and invoicing?
~~~~

**473f4a74** | TS 3 | Steering 2 | 74 min | time-window sync for one folder only; do not pause by hand.

~~~~
Our office syncs a big video folder with syncthing on all work laptops and it takes the whole upload during work hours. I want that folder to sync only in the evening and on the weekend, and the small document folders should keep syncing all day. I don't want to pause it by hand every day.
~~~~

**66d326de** | TS 3 | Steering 2 | 90 min | shared resource locking with queue order across restarts; spec-like but one coherent feature.

~~~~
Add shared resource locking to StackStorm so different actions cannot change the same server simultaneously. Each execution can require multiple keys and starts only when all are free. Preserve queue order across restarts and never release a running action's keys until it has stopped.
~~~~

**7ef93965** | TS 3 | Steering 2 | 25 min | waitlist on signup when seats free up; plain user pain to capability.

~~~~
our workshops fill up within minutes of schedule going live and then people who cancel leave empty seats nobody can take. can we get a waitlist on the session signup, so when someone drops out the next person in line gets the spot
~~~~

**0ea10104** | TS 3 | Steering 2 | 102 min | SLA tracking from a single existing field; names business hours and status awareness as example features.

~~~~
The repo Redmine lacks SLA tracking or expected response time features. The closest field which can be used to derive such information is closed_on. Please add SLA tracking for issues; make the feature robust enough to have common SLA tracking features, to name a few (NOT exhaustive): consideration of business hours, issue status awareness, and more.
~~~~

**443a792d** | TS 3 | Steering 2 | 93 min | merge duplicate accounts after LDAP; 'nothing should get lost' as the edge.

~~~~
after we turned on LDAP login a lot of our devs ended up with two gitea accounts, the old local one that has all their repos and history, and the new LDAP one they actually sign in with now. can we add a way for an admin to merge the old account into the new one? nothing should get lost
~~~~

