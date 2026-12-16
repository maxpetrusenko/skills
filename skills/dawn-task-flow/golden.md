# Dawn golden rules (Studio fields)

Source of truth: Notion "Rules Dawn Mercor" (https://app.notion.com/p/425272b5679781e09f14c0e0fc09be8b), handbook summary (idea form, complexity bar, chains, apps, narration, files, review, AutoQC, LLM rules). Handbook is confidential, do not quote it outside Notion.
Format per field: Studio label, checker key, PASS criteria, common FAIL with the handbook reason. Rule ids are what `dawn-golden-check` prints (`dawn-golden ✗ G2 no 'for whom'`). `[M]` = mechanical (code), `[R]` = REVIEW (model judges, never fails the checker). Voice: Max's own words, lowercase engineer; examples are shape only, never fact templates. Max-supplied text is checked, never rewritten.
Global: no Mercor, Dawn, Studio, TaskRecorder, Insightful or Maven in Goal and Metadata (hard fail, rule X9 as `<code>9`); elsewhere a note. No generative-AI interaction in the video. Em or en dash = note only.
Known send-back: qwypa99b V5 returned "not complex enough (Expertise 1 of 3)" (rule E1).

# IDEA fields (19, Studio order; Domain, Main app and Supporting apps are task-level fields)
Task-level fields (Max 2026-12-06): Domain (1), Main app (3) and Supporting apps (4) are Dawn My Tasks properties, the source of truth, and are not versioned unless the task details change. Their checks run against the task properties (`dawn-golden-check task-fields <json>`, or `dawn-sync golden`), and the result goes to the task's Agent notes as a "Task fields check" line. New versions have no Steps rows for them; V1..V8 rows stay as history.

## 1 Domain (`domain`)
PASS [M DOM1]: exactly the assigned domain "Software Engineering (Brownfield Repos, CI/CD, Cloud & Infra)".
FAIL: another domain or a paraphrase (the form asks you to select the assigned one).

## 2 Goal (`goal`)
PASS [M G1] 1-2 sentences; [M G2] says for whom; [M G3] says what it achieves (outcome or measurable target); [M G4] says what you will produce; [R G5] plain words, not a tool tour.
FAIL: 3+ sentences (handbook: "1-2 sentences that describes what you will produce, for whom, and what it will achieve"); no audience; only a task list. The Goal is copied to the TaskRecorder description and Metadata.rtf Request, so Mercor/Dawn/Studio in it is a hard fail (G9).

## 3 Main app (`main-app`)
PASS [M MA1] exactly one app; [M MA2/MA3] on the Priority App List (SWE rows: Cursor, Zed, JetBrains IDEs, Xcode, Android Studio, Docker Desktop, OrbStack, Podman, Lens, Grafana, Datadog, Sentry, DataGrip, pgAdmin, Postman, Insomnia, Bruno, Playwright, Cypress, n8n, Kubernetes, etc.); [R MA5] the majority of the recorded workflow is in this app.
FAIL: VS Code, Terminal or iTerm (not on list), a standalone database (SEC EDGAR, PubChem...) or a database engine, an app on no list (post in #dawn-app-requests, pending client review); an AI assistant (MA4; AI assistants must be disabled). Handbook: main app "must be where the majority of your workflow takes place"; wrong main app = sent back.

## 4 Supporting apps (`supporting-apps`)
PASS [M SA1] filled (write none if none); [M SA2] no AI assistant (Antigravity is allowed); [R SA3] licence allows commercial and AI-training use.
FAIL: ChatGPT, Claude, Gemini, Copilot as a tool (any generative-AI interaction in the video is a top rejection reason); an app with a no-commercial licence. VS Code, Microsoft 365, Google Workspace are fine here, iTerm for minimal use.

## 5 Suggest an app (`suggest-app`)
PASS [M]: empty or none; or an app NOT already on the Priority list [M SUG1]; [R SUG2] permissive licence, request also posted in #dawn-app-requests.
FAIL: suggesting an app that is already listed.

## 6 Why is this app relevant (`why-app`, optional)
PASS: empty, or 1-3 sentences [M WHY1] tying the app to the workflow [R WHY2].
FAIL: feature marketing; more than 3 sentences.

## 7 Chain (`chain`)
PASS [M CH3] "Start of a chain" or "Continues a chain"; if continues: [M CH1] parent Studio task link (your own earlier Dawn task) and [M CH2] "How this continues the parent task".
FAIL: neither option; a continuation without the parent link. Handbook: "Every task builds on existing work"; from-scratch tasks are not eligible.

## 8 Starting input (`starting-input`)
PASS [M SI1-SI3] existing, messy or unfinished work (broken file, failing test suite, inherited repo, half-built project, raw data) of at least 25 words; [R SI4] it is your own work, a project underway or a starting file you prepared; licence allows use (public repo with CC0, PDDL, ODC-by, Apache 2.0, BSD, MIT, Public Domain; no private repo); PII removed.
FAIL: blank file, near-empty scaffold, "from scratch", a clean finished deliverable the recording barely changes (chain eligibility). Strong example from the handbook: picking up an inherited repository with a failing test suite and fixing the regression.

## 9 Chain vision (`chain-vision`, for "Start of a chain")
PASS [M CV1] at least 15 words; [R CV2] names a concrete next task that builds on this task's output.
FAIL: "more of the same"; a vision that does not use this task's output.

## 10 Expertise 1: What (`expertise-1`)
PASS [M E1] at least 30 words; at least 2 decision markers between named options (vs, or, choose, trade-off) [E12]; realistic constraint or technical specifics [E15]; not an explainer or tutorial [E13]; not setup, navigation, import or export [E14]; [R E16] the decisions need multiple years (2+) of experience.
FAIL: low complexity. Handbook bar: "The recorded work must demonstrate multiple years (2+) of experience within the domain": advanced hands-on tool use, expert decisions between named options with realistic constraints, phases that build, a check of the result. Weak: importing a CSV, one chart, exporting. "Explainer videos will not be accepted." Known send-back: qwypa99b V5 "not complex enough (Expertise 1 of 3)". Strong examples: choose batched vs shadow-table backfill within a two-second lock limit; index vs join rewrite then confirm run time.

## 11 Expertise 2: Why (`expertise-2`)
PASS [M E2] at least 40 words; [M E22] gives consequences or failure modes; [M E23] not just "requires expertise"; [R E24] each reason ties to a decision in Expertise 1 and to 2+ years.
FAIL: "this requires expertise" without a reason. Handbook: "Saying that it requires expertise isn't enough - explain why."

## 12 Expertise 3: Novice (`expertise-3`)
PASS [M E3] at least 20 words; [M E32] says how someone without the experience would fail (what they would do, what breaks).
FAIL: restates Expertise 1; no failure mode.

## 13 Anticipated judgment calls (`judgment-calls`)
PASS [M JC1] exactly 3 calls, numbered or one per line; [M JC2] each at least 12 words; [R JC3] each is a decision with named options and a reason.
FAIL: 2 or 4 calls; steps instead of decisions.

## 14 Workflow 1: Phases (`workflow-1`)
PASS [M W11] at least 3 phases ("phase N" or numbered); [M W12] a check of the result; [M W13] no phase that is only setup, navigation or export; [R W14] each later phase builds on an earlier one; the main app carries the majority.
FAIL: phases that do not build; no verification. Handbook: setup, navigation and exporting are not phases.

## 15 Workflow 2: Rising complexity (`workflow-2`)
PASS [M W2] at least 40 words; [M W22] says what gets harder and why (then, after, builds, depends).
FAIL: flat list of the same difficulty.

## 16 Workflow 3: Constraints and decisions (`workflow-3`)
PASS [M W3] at least 30 words; [M W32] a concrete limit or number (time, size, percentage); [R W33] an explicit decision between options.
FAIL: no realistic constraint ("realistic constraints" is part of the complexity bar). Also state typing stays under 35% (coding) when relevant.

## 17 Workflow 4: Changes to your files (`workflow-4`)
PASS [M W4] at least 30 words; [M W42] at least 2 concrete change verbs (add, fix, route, split, export...).
FAIL: [M W43] "no changes", "only reads". Handbook: input not materially changed is a top rejection reason.

## 18 Input files (`input-files`, table rows)
PASS [M IN1] rows "input N ..." each at least 4 words [IN2]; [R IN3] source link or own work, licence ok, no PII, AI-generated files ticked.
FAIL: missing rows; unverifiable source (send back); private repo; copyrighted or unclear-licence content.

## 19 Final output files (`output-files`, table rows)
PASS [M OUT1] rows "final output N ..." each at least 4 words [OUT2]; [R OUT3] materially changed versus inputs, match the Deliverables.zip rows later.
FAIL: outputs identical to inputs; no rows.

# SUBMISSION fields

## 20 Expertise and judgment (`expertise-summary`)
PASS [M ES1] summary of 1-2 sentences; [M ES2] three judgment calls; [R ES3] match the approved idea.
FAIL: 3+ sentence summary; fewer than 3 calls.

## 21 Metadata.rtf Request (`metadata-request`, `--goal FILE`)
PASS [M MR1] equal to the approved Goal exactly; [M MR9] no project words.
FAIL: edited Goal. Never edit the Metadata.rtf file name; never show it on screen.

## 22 Metadata.rtf Topology (`metadata-topology`)
PASS [M MT1/MT2] only LOOKUP, CREATE, MODIFY (one or more).
FAIL: other words.

## 23 Metadata.rtf Task Description (`metadata-task-description`)
PASS [M TD1] numbered steps (min 3); [M TD9] no project words; [M TD2/TD3] no PII (only @mercor.expert emails; no phones or MAC addresses); [R TD4] steps follow the recorded order.
FAIL: prose blob; PII; Mercor/Studio mentioned.

## 24 Deliverables.zip rows (`deliverables-zip`, `--idea FILE`)
PASS [M DZ1/DZ2] rows "input N" and "final output N" (artifact N when made); [M DZ3/DZ4] counts equal the idea tables.
FAIL: missing files in Deliverables.zip (top rejection reason); rows that do not match the idea tables.

## 25 video.mp4 (`video`)
PASS [M VID1] named video.mp4; [M VID3] 15:00 to 59:59 (from Dec 1; Max's house target 15-25 min); [R VID4] unedited, nothing confidential on screen, clear audio.
FAIL: outside length (split into a chain); trimmed or edited; Studio, handbook, Slack, Insightful or Metadata.rtf visible; silence of 15 s or more (house limit 5 s); more than 10 shortcuts (Cmd+C/V excluded).

## 26 Recording zip (`recording-zip`)
PASS [M RZ1] recording_TIMESTAMP.zip name kept; [M RZ2/RZ3] contains screenshots folder, video.mp4, frames.jsonl, ax.jsonl, input.jsonl, processes.jsonl, recording.log, metadata.json; [R RZ5] over 0.5 PNG per recording second.
FAIL: renamed or modified archive; frame loss; Accessibility Inspector not running.

## 27 AutoQC Files & Recording (`autoqc-files`)
PASS [M AQF1/AQF2] no open Major; each Major fixed or disputed with a written reason and timestamp; run once on the current uploads.
FAIL: Major findings open (blocks Submit); stale result.

## 28 AutoQC Narration (`autoqc-narration`)
PASS [M AQN1] >= 70% of counted actions with spoken What and Where; [M AQN2] <= 10 keyboard shortcuts; [M AQN3] typing <= 25% (35% coding) and <= 45 s in a row; [M AQN4] 10 or more actions without a spoken Where blocks (undisputable); [M AQN5] 1 missing Why blocks (disputable), 2 or more undisputable; silence < 15 s; clicks followed by another action within 1 s <= 20%; no pasted solution code; [R] pointer size/color, circling, full screen; [R AQN6] opening statement <= 2 min with Goal on screen, epilogue <= 4:00, silence <= 5 s. [R AQN7] (Loom a5871077) location by neighbour plus visual cue; sheet cell/range, code line or notebook cell named; every value spoken with its reason; waits (load, generate, export) narrated, not silent; no here/this/that object references.
FAIL: coverage under 70%, over 10 shortcuts (blocks Submit); narration issues are the number one return reason. Use What, Where, Why.

## 29 Manual checks (`manual-checks`)
PASS [M MAN1/MAN2] every item checked. [R MAN3] Inspector ran all through, dock left/right with clock seconds, shortcuts, typing.
FAIL: an unchecked item.

## 30 PII checks (`pii-checks`)
PASS [M PII1/PII2] every item checked; [M PII3] no non-mercor.expert email; [R PII4] nothing Mercor/Studio/Dawn visible or audible, no full real name, real account numbers or MAC addresses; generic user /Users/recorder.
FAIL: project references or PII in video or audio (top rejection reason; example: licence text on screen got a task rejected).

## 31 Final Confirmation (`final-confirmation`)
PASS [M FCF1/FCF2] all confirmations checked.
FAIL: any unchecked.

## 32 Final Notes (`final-notes`)
PASS [M FN1] each non-AI source URL on its own line, or exactly "AI-generated before recording" (also tick AI-generated file on the card and describe what you asked Gemini; explain the file's content at first use in the video, not how it was made).
FAIL: prose; extra words around the AI line; unverifiable source (send back).

# Known send-backs
- qwypa99b V5: "not complex enough (Expertise 1 of 3)" -> E1. V8 fixes: named options, realistic constraints, a verification phase.
- Task rejected for licence text ("student (not for commercial)") visible on screen -> PII4.
- V8 (2026-12-06) Goal had 3 sentences -> G1.

# Approved vs denied (golden set)
Sources (mini `/Volumes/EVO 990 4TB/mercor/dawn/golden/`): `PEERS.md`, `PEERS-FEEDBACK.md`, `SCRIPT-VS-GOLDEN.md`, `PASTE-RULES.md`; Notion golden-set page https://app.notion.com/p/42f272b567978155b036c030be932358. Confidential. Peer numbers are whisper/frame-diff estimates, not AutoQC output.
**Approved (7 Ready-for-Delivery peer videos, PEERS.md):**
- Length 39.6-56.3 min (median 48.1), 95-129 wpm; opening 80-111 s; epilogue 161-243 s (final check plus reflection, 86-199 s); mic gaps over 5 s: 0-9 per video, longest 15.4 s.
- Where phrases 1.4-2.8 per min; UI events 1.4-4.1 per min; spoken shortcut combos 0-3.
- Pattern (SCRIPT-VS-GOLDEN.md): say expectation before each run ("I expect all 15 tests to pass") then the result; final compare against the Goal or note (6 of 7); each input named by role when opened; caret position said before typing (line number, key); load the project on camera.
- Reviewers praise (PEERS-FEEDBACK s3): plan up front, line number and panel on every edit, each choice tied to a measured result, reasoning spoken not keystrokes.
**Denied or at risk:**
- 12/7 audit sweep moved 758c0a8e, 554b2605, 5384f47f, 072f9f4e, 20be0500 from Ready for Delivery to Needs Edits: "N actions that change your deliverable are done without saying what you are acting on or where it is on screen" (PEERS.md). Ready for Delivery before 12/7 is not proof.
- ffq475ca would fail today (where proxy 32%; project preloaded; possible AI text on screen at 02:08, unverified). 4ikadf9c at risk (proxy 38%, nine gaps over 5 s, longest 15.4 s vs the 15 s block).
- Flag classes (PEERS-FEEDBACK s2): Where missing (most frequent; typing counted action by action); silence over 15 s; circling or nervous cursor ("Requires a re-record"); clicks followed by another action under 1 s over 20%; Why on routine navigation; closing the Goal doc or TaskRecorder without saying so; over 10 shortcuts; typing over share or 45 s; padding; intro over 2 min or preloaded start; reading values aloud.
- Never say "this", "here", "that", "there", "we can see". Say element plus position ("the Layers panel on the right", "cell C3", "line 18").
- Paste: no staff ruling that pasting solution code is allowed; Cmd+C/V only skip the shortcut count, not the typing share or 45 s run (PASTE-RULES.md, Slack 12/7). Treat paste as denied.
- Narration findings for Where (10+) and 2+ Whys cannot be disputed since 12/4-12/5: re-record.
