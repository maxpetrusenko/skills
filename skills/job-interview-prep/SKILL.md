---
name: job-interview-prep
description: Job ops — interview prep, comp, post-interview follow-ups.
version: 1.3.0
triggers:
  - job ops
  - load into context
  - interview prep
  - prep me for my
  - who are they
  - what to ask
  - how much do they pay
  - interview fit
  - did I sound committed
  - we're doing this now
  - read my screen
  - the round already started
  - how do I follow up
  - was this followed up
  - who else can I follow up with
  - send the follow-up emails
mutating: true
---

# Job Interview Prep & Fit Assessment

## Contract

Max's interviews come from his own job ops (YC Work at a Startup, a16z board, Gmail leads, Upwork). The 2:15-style ask is URGENT: identify the interviewer/company from his real threads, pull their comp from the public job board, give him a 30-second spoken pitch + what-to-ask, and when the call changes things, give honest fit judgment against his hard constraints.

**Prep replies run one minute of reading or less.** He says it plainly after a long one ("next time make it
shorter 1 min max reply"). That means 15-20 lines, plain terminal text, no bold labels with colons, no
"two failure modes to avoid" closer, no offer-to-build paragraph at the end unless he asked for an artifact.
The same length limit holds for chat replies about schema and design work: lead with the answer, cut the
narrative, and put the depth in the repo or Notion rather than the message.

## When to Use

- "prep me for my 2:15 interview" or similar time-boxed asks (interview is often minutes away — do research in 2-3 tool calls, not 10).
- "who are they / what to ask / how much do they pay" about a company he's interviewing with.
- Post-call debriefs: "they want SF and long hours", "I didn't sound committed", "how do I recover".
- Any YC/startup interview where he wants salary + equity numbers before or during the call.
- **A round that has already started** — "we're doing this now", "read my screen", "the stage clock is running". That is live mode, not prep mode: run the policy gate below FIRST, then support fast.
- Post-interview follow-ups: "how do I follow up", "was this followed up?", "any other companies I can follow up with". Pipeline-wide sweep, not one email.

## Loading a hiring process into context ("job ops for X, and the progress")

A recurring ask with no single artifact behind it: he wants the whole pipeline for one employer —
role, current stage, what the recruiter is waiting on, where the prep material lives — loaded into
context before the next conversation. Four steps, and step 1 decides whether the rest are worth
running.

1. **Read the clock, then the calendar, before anything else.** `date`, then
   `gws calendar events list --params '{"calendarId":"primary","timeMin":"<today-1>T00:00:00-04:00","timeMax":"<today+1>T00:00:00-04:00","singleEvents":true,"orderBy":"startTime"}'`.
   The event carries the round's interviewer and length, the meeting URL, and the organizer's own body
   text (who is running it, what to expect); the browser history shows whether he has already clicked
   into the call. If a round is live or starts within the hour, STOP loading and answer in live mode —
   a process recap delivered mid-round is worth nothing. If no round is imminent, say when the next one is.
2. **Rebuild the pipeline from the recruiter thread; the thread IS the ledger.**
   `gws gmail users messages list --params '{"userId":"me","q":"<company> <role>","maxResults":20}'`,
   then read the bodies (`format:"full"` plus a recursive walk of `payload.parts`, base64url-decoding
   each `body.data`; the raw-`gws` recipe is in the bundled `google-workspace` skill). Each message dates
   one stage, and the asks inside them say how far the process really is — a request for legal name,
   address, rate and start date means an offer is being prepared, and those are the numbers he will be
   held to. The JobOps DB is the faster first look when this host has it
   (`~/Desktop/Projects/oss/job-ops/data/jobs.db`, tables `jobs` and `job_notes`); resolve that path per
   host rather than assuming it exists on the machine you are on.
3. **Locate the prep material before saying it is missing.** He tidies up on the morning of a round:
   repos go private, the remote gets deleted, the working clone is trashed. The bare mirror survives as
   `~/Desktop/Projects/_archives/github-repo-archive/<repo>.git.<date>.tar.gz`. Untar it, `git clone`
   the bare repo, check out the branch `git symbolic-ref --short HEAD` names (not necessarily `main`),
   copy the tree back to its original path, and say exactly what you restored. Restore locally only —
   never recreate the GitHub remote unless asked.
4. **Report as current state, then dated stage list, then asset paths.** One line for what is happening
   right now, the stages with dates and the decision still pending, then the handful of files worth
   having open with their line counts. No document dump: he reads this with one eye on a call.

## Recording a completed round (intel + pipeline state)

After a round ends he asks two things in one breath: update jobops, and what to make ready next. Do both
from the artifacts, not from memory.

1. **Update the prep markdown in place.** The per-employer prep file lives at
   `~/Desktop/job-ops/strategy/<employer>-prep-<date>.md`. Rewrite the pipeline table's rows rather than
   appending a contradicting "update" section: a table still saying "booked" next to an appended "done"
   note is a tracker that lies. Then append the outcome plus company intel as its own section.
2. **Record what the round revealed about the company**, not just that it happened: funding/age stage,
   who the senior hires came from and why they moved, headcount trajectory, how projects are staffed,
   what is explicitly NOT in scope for them ("platform agnostic", "expanding outside Foundry"), and the
   interviewer's own location/style note. Each item becomes a constraint on the next round's prep.
3. **Publish to Notion under the exact project title.** `notion-publish doc "Job Ops" <file.md>` then
   `notion-publish log "Job Ops" <file.md>`. The project lookup is an exact title match against the
   Projects data source, so a guess like `jobops` returns `0 matches` and reads like a silent success.
   Copy the file out of `~/Desktop` first, since the publisher has no Desktop access; run it from a local
   shell because the token comes from the OS keychain.
4. **Verify the publish by reading the page back**, not by trusting the command's exit status: fetch the
   created page id's children and count blocks, and say the block count plus where the new sections landed.
5. **Then say what it means for the next round** in three or four lines, keyed to whatever the recruiter
   wrote about the loop (see the attribution rule in Pitfalls).

## Post-interview follow-up sweep ("how do I follow up", "was this followed up")

The ask is usually pipeline-wide: one round just happened and he wants to know who to nudge and what to
say. The deliverable is a ranked list plus ready drafts, never a single email.

1. **Date-stamp the ask against the calendar first.** `date`, then primary-calendar events for today
   through +3 days. A round inside the current hour outranks every other follow-up in the list, and it
   changes the top draft: a round that just ended wants a same-day note, a month-old thread wants a
   status nudge. Lead the reply with which round is live, or with when the next one is.
2. **Enumerate the pipeline from inbound mail, not from memory.** Batch the metadata reads
   (`gws gmail users messages list --params '{"userId":"me","q":"<query>","maxResults":40}'`, then
   `... messages get --params '{"userId":"me","id":"<id>","format":"metadata","metadataHeaders":["From","Subject","Date"]}'`).
   Three query sets between them cover a pipeline: the employer names he mentions, the ATS senders
   (`icims OR greenhouse OR lever OR ashby OR workable OR smartrecruiters OR myworkday OR "your application"`),
   and the stage language (`"next steps" OR interview OR referral OR "offer letter" OR rate OR availability`).
   `scripts/gmail_job_sweep.py` runs all of it and prints the table; every employer it prints belongs in
   the reply, including the ones that turn out to be dead.
3. **Stage each thread by its newest inbound, then check whether he answered it.**
   `in:sent (<company> OR <recruiter domain>) newer_than:45d`. Absence of a sent message IS the answer to
   "was this followed up?", which is the question he asks most often — and an auto-ack from a no-reply ATS
   address looks like correspondence without being any.
4. **Split the channels.** Auto-generated mail (USA Staffing and friends, "PLEASE DO NOT RESPOND") has no
   reply channel; the human address is the one its own footer publishes (`USTFapplicantinquiries@opm.gov`
   for US Tech Force). Send there once, short, confirming referral status and stating availability, then
   stop. Rejections, "position filled", and ATS acks are closed — say so and spend no draft on them.
5. **One employer is not one requisition.** A company can run two reqs with different humans attached, and
   a reply on one thread does not touch the other — he will ask. Track per-req rows (company, req title,
   req id, human owner, last inbound, last outbound) and follow up per req.
6. **Draft numbered, send only the numbers he names.** He authorizes by number and he vetoes entries
   ("don't send 1") — never treat a blanket "send" as authorization for a draft he has not seen, and never
   send a same-day thank-you note unasked. Voice: 3 to 5 lines, one ask per note, ending on the single next
   step wanted from them, `Best, Max` plus the normal signature; federal mail is plain name/phone/email
   with no company signature. After sending, read each id back and report To/Subject/In-Reply-To — never
   report a send on the strength of the API's success alone.
7. **His own submissions outrank your inference.** The offer-prep block a recruiter collects (legal name,
   address, phone, rate, start date) is what the offer letter is built from; if he typed a stale year or a
   wrong date, correct it in one line in the first post-round message, no apology paragraph.
8. **Rank the output.** Live round today, then offers in motion, then recruiters awaiting his answer, then
   live threads silent past two weeks, then closed. Close with the single biggest miss as a one-line
   call-out — that is the part he acts on.
9. **A rejection that names a completion gate is a live thread, not a closed one.** "We moved forward with
   another candidate ... reach out when you finish X" carries one deliverable, and it is the only follow-up
   worth drafting. Read the rejection body first — that mail states the reason ON RECORD, and the reason on
   record is what the reply answers. He will often have his own theory about which moment cost him; drafting
   against that theory invents a problem the company never raised and invites the recruiter to re-litigate a
   moment nobody scored. Name the recorded reason back in one line, no defence, no apology paragraph.
   Reply in-thread to the recruiter (cc the coordinator who owned the calendar), and never put an unverified
   date in the mail: if the completion step is still gated by an unbooked purchase, account or seat, promise
   the window and the credential, and let the follow-up carry the date.

10. **Verify "nobody got back to me" against the INBOX before drafting anything.** He asks this about programs and
   fellowships as often as employers, and the reply is usually already there — ATS and program mail arrives from
   `no-reply@` addresses (greenhouse-mail.io and friends), reads like a receipt rather than a verdict, and sits
   unread or flagged-important while he believes the silence is on their side. Read the thread first: a nudge built
   on a silence that did not happen tells the reader he never opened their mail, which is the one impression a
   re-application cannot survive. Then treat a **program** decline as a different object from an employer
   rejection: a program has cohorts, an intake window, an eligibility bar, a published contact address, and a
   landing page that outlives the posting. Gather that state before writing — next intake and whether applications
   are open now (`curl -s https://boards-api.greenhouse.io/v1/boards/<board>/jobs`, `jobs: 0` means nothing is
   open regardless of the marketing page), the specific bar he misses, and what changed on his side since he
   applied. Send ONE forward-looking note to the address the program publishes (the application thread itself is
   unrepliable): is the next intake open and when, and is there a better-fit route given the bar. Never reopen or
   argue the outcome. If he sits outside a stated requirement — an experience ceiling, a relocation or work-
   authorization term — name it plainly and ask to be pointed elsewhere; a second application into a documented
   mismatch spends the referral he is trying to earn. Draft to a file, print the path, and send only on explicit
   approval.

## Comp replies to a staffing vendor / agency recruiter

An agency req is not an employer req. "Position: Full-Time" plus a monthly rate, a request for a legal
business name, an exclusivity ask, or several metros on one posting means a vendor is placing him, and the
vendor will bounce "what salary are you looking for?" straight back instead of quoting a band.

- Name ONE target plus a stated floor. A range whose bottom is under his floor becomes the offer, because the
  vendor submits at the bottom.
- Ask the structure questions in the same mail: end client, client payroll vs W2 through the vendor vs 1099,
  hybrid cadence and which site, bonus and benefits, process steps and timeline.
- Use his own previously confirmed rate for that metro and stack as the anchor (it is what a vendor will hold
  him to), then the vendor's own earlier quote, then LCA disclosure data, then base-salary guides. Never quote
  a total-pay figure as base.
- Once a number is confirmed in writing, do not re-open it unprompted; carry the condition instead (W2 with
  benefits it stands, 1099/C2C it needs the uplift).
- Check dual submission and never grant exclusivity on request.
- Full playbook, source hierarchy, and conversion math: `references/vendor-comp-replies.md`.

## Hard constraints to weigh in fit advice (Max-specific)

- Family in Fort Lauderdale / Miami (ET). Remote or hybrid strongly preferred.
- Bali trip(s) booked — check dates; a trip weeks out makes a "start in week 1" founding role a non-starter.
- Wants small senior teams, Seed–Series B, own the messy middle (evals, tracing, agent debugging).
- Already has pipeline: remote senior roles in flight (OpenRouter FDE, Benchling, Decagon/Kong etc.) — don't let a bad-fit role crowd those out.

## Workflow

1. **Identify WHO/WHERE fast.** The interview almost always traces to a session already in the DB: `session_search(query="interview", sort="newest")` for threads mentioning the company/time, or search the specific company name. Cross-check JobOps DB (`~/Desktop/Projects/oss/job-ops/data/jobs.db`, table `jobs` — employer, title, status, applied_at) for the applied role. Gmail threads via gws confirm bookings, meet links, and who booked (the cal.com/Calendly sender is usually the interviewer).
2. **Pull company + comp from the YC board** (for YC companies): `browser_navigate` to `https://www.workatastartup.com/companies/<slug>` — the page is JS-rendered (curl returns a 404 shell; the `/api/companies/...` endpoints also 404). The company snapshot gives: tagline, batch (e.g. S26), team size, founder bios, about/tech paragraphs, AND each job card shows salary range + equity % + location + visa policy directly. Comp is visible WITHOUT opening the job detail (e.g. Locke Founding MTS: `$100K - $200K`, `0.50% - 3.00%`, SF, "US Citizenship/Visa Not Required").
3. **Build the 30-second spoken pitch.** Ground it in HIS shipped work mapped to THEIR stated problem: production RAG/agent systems (CollabBoard AI plan→execute), verification gates/evals (Shipyard Agent), triage systems with numbers (ICANotes PRS cut missed updates 600-1000/day → 100-200/day). If the call already happened, echo their own described stack back at them ("the ingestion pipeline → LLM triage → Slack agents workflow you described is exactly what I've built").
4. **What to ask** (pick 2-3 for a 15-min intro): what they're building for whom + buyer; why now / traction; hardest technical problem today; team size/autonomy; what the rest of the process looks like.
5. **Comp anchoring.** Posted range is a band, not an offer. For senior (7+ yrs, founding-level slot): anchor mid-to-upper band; equity is the real upside — don't trade 2%+ equity for $20K salary. New-grad "Any (New Grads Ok)" means the low end is for juniors, not him.
6. **Fit reality-check post-call.** When the founder wants SF + long hours + total commitment and Max has family/Miami/remote/Bali constraints, the honest move is usually a clean decline, not over-promising. "Didn't sound committed" is a delivery-model mismatch, not a phrasing problem — no amount of re-wording fixes a model that doesn't fit. Offer to draft the 4-line warm decline note (no over-explaining, keeps door open).

## Interviewer research (do this every time, it is often the whole edge)

Before prepping content, spend two lookups on the person who is running the round. Their public
writing is usually the rubric.

- Find them by name plus the company. GitHub bio lines often name the exact role and any acquisition
  (e.g. "GM of Terminal AI @ Terminal (acq. Stationed)"). Medium/blog archives give their vocabulary.
  When the name is common, the email local-part plus domain is the identifier that resolves: search
  `<localpart> <domain>` and accept only the profile tied to it.
- A name-only search returns strangers. Confirm the hit against the address the mail came from before using
  anything about the person, in either direction: an unrelated same-name director is noise, while a
  local-part match who publishes on the exact work being interviewed is the rubric.
- Extract their **vocabulary and mental models**, not just their job title, then use those words as
  reasons for design choices. A hiring manager who has published on "context engineering," "work
  abstraction," and "the translation tax" is telling you what he will score.
- Check their repos. A hiring manager with a public agent-orchestration repo will recognise Max's own
  stack (Hermes, skills, subagent fan-out, verification gates) as the exact shape of the work. Lead
  with it.
- Write the findings to a sibling file next to the practice material with sources, and separate
  verified from unverified. Never state recruiter or comp details as verified when they came from a
  recruiter thread.
- Worked example: `~/Desktop/parking-lot-interview/interviews/interviewer-brief.md`, and the
  practice repo it lives in.

A hiring manager who publishes on a topic will score you on that topic. If their writing names
mental models, quote the models back as reasons for design choices rather than as flattery.

## Live proctored rounds: read the assessment's own policy BEFORE assisting

A live round on a company-hosted platform has its own rules file, its own clock, and is usually recorded. It
is not a prep session. Establish policy first — answering first is how he fails.

- **Read the rules the moment he says the round has started.** The interview repo on his machine carries them:
  `RULES.md`, `README.md`, `docs/<TRACK>.md`, an in-app banner (`AI coding tools: OFF`), and often a state file
  (`.interview_state.json`) naming the current phase. Between them they state which phases permit AI tools,
  whether the session is screen-shared and recorded, the stage clock, and what is an automatic fail. Read them;
  never infer policy from the recruiting email.
- **When AI tools are OFF, go dark on the problem.** Say so plainly and stop: no design, no code, no answers for
  that phase. Multi-stage rounds gate AI on for one bounded window (a ~35-minute block mid-interview is typical);
  one assisted answer outside it is a critical fail *and* it is on the recording. The refusal IS the deliverable —
  do not deliver it as a preamble to helping anyway.
- **Name the exposure: the agent's own window is on his screen.** If he is sharing the desktop, his terminal and
  this conversation are being recorded too. Tell him to share the single working window (the editor), not the full
  desktop, and to confirm the share setting before continuing.
- **The clean unlock is the interviewer's own words.** Treat the platform's status command (`./interview status`)
  as the source of truth for clock and policy, and use the escape hatch those docs normally state — ask the
  interviewer if anything disagrees. Getting the interviewer to confirm on the record that the AI window is open
  converts assistance from a violation into the intended exercise.
- **Spend the OFF phases getting pre-warmed, not idle.** Read the installed scaffold, the model-gateway client, and
  the test harness so that the instant AI turns on the output is drop-in code rather than orientation. Say what
  you prepped, so the round's dark period still reads as work.
- **Read-only means read-only.** When he asks you to read his screen, read the DOM of the active tab with
  `readpage` (`references/live-page-reading.md`) or capture a window image (`macos-screenshot-ocr`), and nothing
  else — no synthesised input, no focus changes, no resizing. DOM text beats OCR every time: a screen-read
  transcript loses the line-number gutter and drifts by lines.
- **A page reader is a read tool, not a way around the policy gate.** Reading the round's own prompt, rules file or
  docs is always fine. Feeding him answers while the phase has AI tools off is the violation, no matter how the text
  arrived — so never reword, rename or re-scope the extractor to get past another agent's refusal. A refusal aimed at
  the graded use is usually the gate working correctly.
- **The capture decides whether a round is on the record.** A window image that includes his webcam tile or the
  interviewer's presenting screen means it is recorded and watched, whatever the platform policy says. Then the
  deliverable is the review method and the debrief after the call, not the defect list he asked for mid-call;
  feeding the answer belongs to a phase the rules open.
- **In-round, answer in code with zero preamble.** He states the expectation up front ("reply fast to my
  questions, don't think too much ahead of time"): drop-in snippets, exact commands, the next action. Keep every mid-round reply to a few scannable lines or a bare snippet — no headings,
  no status narration, no essay — because he reads them in the gap between questions, not after the call.
  Analysis is for the debrief.

## Reply skeletons: the fixed order for each round class

He asks "what structure will you have for me for replies" — that is a standing ask, not a one-off. Answer
with the order, name each section aloud as you move through it (a stated transition is a free point), and
give ONE worked example rather than a lecture on theory.

| Round | Fixed order |
| --- | --- |
| System design (HLD) | restate in a line + the three assumption numbers → FR 4-6 bullets then out-of-scope 3 → entities and cardinality, 4-6 tables, no columns yet → API table (method, path, auth, success, failure) → happy path write-then-read naming the store at every hop → ONE bottleneck with ONE fix → 2-3 failure modes → SLO and what breaks first at 10x |
| Debug / find-the-bugs | read the prompt aloud FIRST (it states the invariants the code violates) → rank by user-visible wrongness → per bug: line ref, mechanism in one line, the fix → name the ceilings before they ask → run the fix before handing it over |
| Coding challenge | in/out plus the four edge classes in 60 seconds → brute force in words → name the pattern and why its mechanism holds → code → edges → one timed large input → complexity and the one trap |

- Never open with a diagram, and never open with sharding. One bottleneck named with its fix scores higher
  than five bottlenecks mentioned.
- Reasoning belongs after the whole skeleton, never wedged between its sections — he reads the reply mid-round
  in the gaps between questions.
- Full HLD skeleton, the assumption math, and the canonical URL-shortener answer with executed DDL:
  `references/system-design-rounds.md`.

## Practical rounds (live coding / system design under interruption)

- Deliver a **git repo**, not a folder of markdown. `git init`, one real initial commit, tests green,
  and a README that says how to run every entry point. A docs-only "practice kit" directory is not
  what he asked for.
- When Max pastes his own outline — file layout, phase timings, tool names, function signatures —
  follow HIS naming and structure exactly. Do not invent a parallel structure, even a tidier one.
  He supplies the spec because it matches the round he is about to walk into; a renamed equivalent
  of it is a regression.
- Use the layout the round expects: `models.py`, `<domain>.py`, `tools.py`, `agent.py`, `main.py`,
  `tests/`. Keep the domain free of any provider import so the money and state tests run with no
  model in the process. That separation is itself a scored point, not just hygiene.
- The round is won in the first five minutes by scoping, not typing: ask the two or three questions
  whose answers FORK THE ARCHITECTURE, then state every remaining assumption out loud in one breath so
  the interviewer can correct you. Asking twenty-five questions burns the clock and reads as paralysis.
  Give him both lists: the questions that fork, and the assumptions to state. Full protocol in the
  reference below.
- Deliver prep material in the shape he asks for: **dense tables plus a flow diagram plus the
  function list, with a numbered top-N of lines to say at the end.** Tables beat prose, the flow beats a
  paragraph, and the ranked list is what he actually reads two minutes before the call. He asks for this
  shape explicitly ("table view? functions and flow?"). One-page battle card, not a report.
- **An "architecture image" means a file he can open, not ASCII art.** When he asks for the image, render
  one and give the absolute path; keep ASCII for inside a chat reply only. Recipe in the LLD reference.
  Load the render with vision and ask about clipping and overlap before handing it over.
- **Keep AI tells out of the docs.** No meta-commentary about how valuable an answer is, no coaching
  asides, no essay paragraph inside a table cell, no hedging preamble. He will name it directly: "this is
  too AI." Dense rows, imperative lines, and a number or a source beside every claim. If a cell needs a
  paragraph, it is not a table. A doc that grew while he was asking for less is the same failure as a
  pointer instead of an answer.
- **Put the content in the CHAT MESSAGE. A pointer to a file is not a deliverable.** He cannot read a
  repo path from a terminal reply, so answering a direct question with "see section 5 of
  REQUIREMENTS.md" reads as evasion and he will re-ask with visible irritation ("AGAIN show me X
  inline"). Write the architecture diagram, the FR table, and the NFR table out in the reply itself; the
  repo is what persists them, not the medium that delivers them. Same rule for any doc he asks about:
  quote the actual rows, do not cite the location.
- Verify every claim in a prep doc against the real code before handing it over. Where a doc and the
  code disagree, FIX THE CODE and re-verify — never let the doc canonicalize the discrepancy. When a
  worker writes docs against a repo, ask it to report the disagreements it found rather than silently
  picking one side; that list is the highest-value part of its output.
- **When you claim a spec or reference contradicts itself, prove it by EXECUTION.** Run the reference's
  own formula in a throwaway script and show the number. Asserting a contradiction from reading is an
  opinion; running it is evidence, and the executed number is a talking point he can repeat under
  pressure.
- **Verify delegated research before it enters a doc, and correct your own earlier claims out loud.**
  Subagent research is a self-report. Spot-check the sharpest and most perishable claim (statute
  numbers, prices, retention caps, accuracy figures). If the research contradicts something you already
  wrote or already told him, amend it with an explicit stated correction — never quietly patch the file.
  He recites these numbers under pressure and a silent edit leaves him quoting the wrong version. In a
  client-facing FDE round, naming the weakness of your own recommendation scores higher than defending
  it; the same move works in prep, because it models the behaviour being scored.
- **When he says "just give me the most important things to talk about", or notes the session has run
  long, that is the stop signal.** Hand him the ranked list of lines to say and stop generating new
  documents. More artifacts at that point read as not listening, and he will say so.
- **Deliver TWO folders, not one: a ready solution and a stubs-only practice copy.** He asks for
  exactly this — "1 solution ready and 1 with just tips on what to solve" — because he wants to TYPE the
  answer himself with Cursor/Copilot, not read yours. `solution/` holds the small answer, its tests, and a
  README; `practice/` holds the same tests byte-identical (they ARE the spec, so green means the same thing
  on both sides), a stub whose functions raise `NotImplementedError`, and a `TIPS.md` of numbered hints
  with no code in it. Keep the ready answer SMALL — it is what he retypes from memory. If the repo also
  carries an extended version, keep it in its own folder and say which one to lead with. Recipe,
  harness rules and the verification triple: `references/lld-canonical-problems.md`.
- Build a rehearsal harness as well as the code: spoken lines, a rubric, a runnable drill.
- Turn Max's mock-interviewer prompt into a runnable `interviewer.py` rather than a doc he has to
  paste into a chat window. Timed interruptions, the design challenges verbatim, numeric scorecard
  at the end. He often supplies the interviewer prompt himself, in full.
- Always include the ambiguity injections and the latency-hostile pushback. Those are scored harder
  than the code and are the easiest to fumble live.
- Verify by running every artifact, including the offline/no-key path. Open one generated trace file
  and confirm the loop actually turned over. An unrun practice script trains the wrong reflexes.
- **Identify the round class before building, because there are two and they want opposite things.** The
  underspecified round above has the interviewer inventing requirements live, so you negotiate scope. The
  CANONICAL round hands over a published problem with fixed numbered requirements and an explicit
  out-of-scope list — there the published scope IS the answer, and inventing extra domain (chargers, caps,
  cameras, gates) is a defect he will call out as "lots of assumptions, we need basics". If the problem has
  a name that appears on a prep site, find the canonical statement first and build to it.
- Full recipe for this class of round: `references/live-coding-systems-interview.md`.
- Published-spec/canonical LLD rounds, with the entity filter, the per-level grading, and the
  rendered-diagram recipe: `references/lld-canonical-problems.md`.

## Data-model / schema-design rounds ("designing DB for a supermarket POS")

He pastes a domain sentence or his own table list ending in "this?". The ask is a data model, then
the branches: discount, refund, tax placement, expansion.

- **Verdict first, ranked by what breaks the books, then the corrected model in HIS notation.**
  Keep the names he typed and show the fix inside them; a full rename hides the lesson.
- **A many-to-many with attributes is the line table.** `Product_Sale` is redundant the moment the
  relation carries qty/price/tax, and `id_product` on the header or receipt cannot hold a basket.
  These two corrections are usually the whole review.
- **Every schema answer is verified by execution.** Local Postgres, a scratch database, an invariant
  view (`sum(line.net) = subtotal - discount`, `sum(tender - change) = total`) that must return zero
  rows, plus `DO` blocks that assert the unique and check constraints actually reject. Quote the run.
- **Money is integer cents, quantity `numeric(12,3)`, and the line snapshots description, price, tax
  rate, tax amount and promo id.** A receipt reprints from the snapshot, never from a join to live tables.
- **Discount is two objects:** the catalog offer, and the `sale_discount` row that records the cents
  granted. Multi-buy keeps the real shelf price and stores `groups * (unit*threshold - group_price)`;
  never invent $3.33. Refunds recompute what the customer keeps (`paid - worth(remaining qty)`) instead
  of allocating a per-unit price, post an adjustment when a group breaks, and never edit the sale.
- **Tax lives in three places:** category on the product, a dated rate table (with a `daterange`
  exclusion constraint, or two open-ended rows both resolve), rate + amount frozen on the line.
- **Expansion is rows and columns, never new tables.** Departments are inserts; services/fees are
  products with `kind`; only serialization (`item_unit`, qty 1 per line) and locations add structure.
- **Cut to the slice when he says "simpler" / "shortly" / "only refund talk".** The four-table floor
  version plus one line on what it costs is a real answer, and every schema talk ends with the 3-4
  sentences he can say out loud in the round.
- Full procedure, invariant harness, the recurring corrections and the worked multi-buy/refund numbers:
  `references/data-model-schema-drills.md`.

## Debug-and-fix exercise rounds ("find the bugs in this service")

A code snippet pasted from a shared editor (codeshare.io, CoderPad) with a prompt in a docstring and one
buggy class below it. The ask is diagnose-and-fix, not build. Full checklist, bug taxonomy and walkthrough
format: `references/code-review-exercise-rounds.md`.

- **Transcribe the entire prompt before judging any line.** The docstring states the invariants the bugs
  violate (amounts always positive, webhook invalidates, multi-threaded, DB 200-500ms). Screenshot crops cut
  the docstring off at the fold; a bug list written before reading it argues with requirements the interviewer
  wrote down. Read the prompt first, the code second.
- **Rank findings by user-visible wrongness, not by file order.** Money printed wrong, then stale-after-refund,
  then races, then leaks, then style. Each entry: original line ref, one-line mechanism, the fix. A severity
  order is itself the answer to "how do you triage".
- **Write the fix to a file, add a self-test in the same file, and run it before answering.** The test proves
  the exact claims being made: refund subtraction, rounding at the half-cent, per-user isolation, LRU cap, N
  threads producing exactly one source pass, and the invalidate-mid-compute race leaving the cache empty. Quote
  the run's output line. Never hand over unrun code in this round type.
- **The paste-ready snippet must be the code that ran** — same logic, same names, trimmed only of the test block
  and comments. Never a tidied rewrite you did not execute.
- **Name the ceiling before they ask.** An in-process cache under gunicorn/uvicorn is per-worker, so the webhook
  reaches one cache and the rest stay stale until TTL. Say the in-process fix is correct under the stated
  single-worker assumption, then name the real fix (shared store plus pub/sub, or version-keyed entries).
  Volunteering the design smell (caching a value derived from a caller-supplied list) scores better than
  defending the polish.
- **Do not over-engineer the answer.** A 40-line exercise does not want Redis, an async lock, or prefix-sum
  indexing. Those belong in the "known ceilings" paragraph, not in the diff.
- His follow-ups arrive in a fixed order and each wants a different shape: "walk through line by line" =
  line ranges with what each does plus the sentence to say out loud; "what lock do here" = the exact object
  protected, the sites that take it, the races it kills, and what it does not cover; "possible issues" =
  ranked remaining defects with the one you would volunteer unprompted. Answer in that shape directly; he is
  rehearsing phrasing for the room, not asking for more prose.

## Algorithmic challenge drills (LC-style questions, and the platforms that serve them)

He drills stand-alone algorithm questions between rounds (windows, trees, lists, design patterns) and
pastes assessments from training-data vendors. Same deliverable shape every time.

- **One fixed block per problem, same order, no prose inside it**: GIVEN/RETURN (two lines), WHY THE
  PATTERN (the mechanism, one or two lines), PLAN (the comment the grader actually reads), CODE (indented
  four spaces, never triple-backtick fences — markdown does not render in his CLI), COMPLEX, VERIFIED (the
  numbers from a real run), TRAP (one or two lines). Long explanation goes AFTER all the blocks, never
  between them. He asks for this in exactly these words when it is missing: "format reply please".
- **Never hand over an unrun solution, and keep the oracle in the file.** Samples, then the edges (empty,
  single element, no-answer, all-answer), then a differential leg of 2-5k random small inputs against a
  `*_bruteforce` function living in the same file, then one large-input timing leg. The VERIFIED line
  quotes those numbers, so "O(n^2) times out" is demonstrated instead of asserted.
- **When he pastes another agent's answer and asks "what's the solution for X", the ask is verification.**
  Run it, say pass/fail with numbers, then name only what is actually wrong or merely unproven, one line
  each. Do not re-explain the problem back to him.
- **Prove a stated precondition by search, not by assertion.** When an answer says "this works because the
  values are positive", run a random search over small inputs that VIOLATE the precondition, print
  `fast says X, truth is Y`, and assert both the wrong answer and the truth in the drill file. A hand-wave
  about monotonicity becomes a sentence he can repeat to the interviewer.
- **A fixed stub on screen overrides your preferred language.** Turing-style platforms pin the signature
  (`int solution(vector<int>&, vector<int>&, int)`) and ship a grader block that must not be edited. Answer
  in the language he asks for AND translate to the one on screen, verifying both. Accumulate in a wider
  type than the signature returns: a count can reach n(n+1)/2, which passes int32 at n >= 65536.
- The drill deck is `/Users/maxpetrusenko/work/coding-prep/` — self-testing files (`trees.py`, `lists.py`,
  `window.py`, `design.py`, `dungeon_reward.js`) plus `README.md` (attack loop, trigger table, complexity
  sheet, 12-point code-review checklist). Add a new problem as a file there, never a new folder; each
  prints "N checks passed" when run.
- **Turing's vetting engine is FUNCTION-form in JS.** Its JS stub is
  `var solution = function(drains, threshold, energy) { ... }` with a `/* @param ... */` grader block below the
  closing brace. Ship the body in exactly that form — never a `function solution(...)` declaration, which
  collides with their stub — never touch the block below, and do NOT reach for the stdin-program variant: that
  template is function-call, so a stdin program prints nothing and reports "Failed to execute test case".
- **A failing run mid-assessment gets one line of answer, not a fix plan.** He is still on the clock with the
  error in front of him, so the reply is "line N: change `x` to `y`", plus the wrong token vs the right token.
  A ranked cause list, a check-this-first order, or a VERIFIED block appended to the fix reads as refusing the
  question and he comes back with "i ask which line to edit". When the editor shows a mangled token
  (`const = drains.length`), say the paste ate a variable name and tell him to reselect the whole function and
  repaste once, not to repair tokens one at a time. Only ask for the raw error text if it still fails after that. Runs are rate-limited (roughly one per 45 seconds on
  this platform), so a token-by-token repair costs a full wait per attempt while one reselect-and-repaste costs none.
  **Quote the gutter line number AND the token.** Take the number from a full-resolution read that includes the
  line-number column, and always print the token text too (`v[i]=prefix[i]s`): a number read off a scraped screen
  description has already been off by one, and the token is what he can actually locate and replace in the editor.
- **When the platform shows expected vs actual, the NUMBER is the diagnosis.** You can name the broken line without
  ever seeing his file: rebuild one candidate variant per plausible bug in a scratch script and see which one
  reproduces the actual output exactly. Signatures worth recognising on sight: an actual equal to n(n+1)/2 means
  every (start, room) pair was counted, so the guard never rejects; an actual equal to the sum of the loop index
  (1+2+...+n) means the accumulator adds `i` while dropping its subtraction term; a wrong-but-close number means an
  index shift, e.g. a lookup array built one element off (`v[s] = prefix[s+1]` for `v[s] = prefix[s]`). He cannot
  audit your reasoning on the clock, so lead with the line and the token replacement, then the one-number proof.
- **When the screenshot path he sent will not open, find the readable route instead of announcing a limitation.**
  Usual cause is the FILENAME, not permissions: macOS writes U+202F before AM/PM, so the plain-space path names a file
  that does not exist. Prove it with `python3 -c "import glob;print([repr(p) for p in glob.glob('<dir>/*<stamp>*.png')])"`
  and copy to ASCII names (`~/work/shots/shot01.png` and up). Desktop TCC also flips mid-session: a grant he already
  had sat behind a cached deny inside a long-running Terminal and began working with no restart, so re-test
  (`ls ~/Desktop >/dev/null && echo OK`) rather than telling him a checkbox he ticked is wrong. Never stop at the
  harness's description of the attachment; it covers only part of an editor. `screencapture -x ~/work/shots/now.png`
  runs from your own shell and `vision_analyze` reads that path fine, but the grab is the FRONTMOST window, so when it
  returns a different app than the one under discussion, name what you saw and ask him to bring the assessment up
  rather than transcribing the wrong document. Recipe: `macos-screenshot-ocr`.
- Attack loop, trigger table, the per-topic templates with their traps, the design-prompt table, the
  differential harness and the review-half rubric: `references/algorithm-pattern-drills.md`.

## Single-function API exercises (paginated JSON endpoints)

One statement, one signature, a public paginated API, a formula per record, a single return value. The
code is short, so the round is won or lost on shape and on not returning a plausible wrong answer.

- **Hand over the statement as text plus the starter code exactly as the page shows it, body empty.** He
  asks for the task and the code; a filled-in function is the wrong deliverable and he will say so ("i asked
  task and code only not solution"). "Just the main function" means only the harness — the stdin/`readLine`
  plumbing and the output-path write, no helper and no algorithm.
- **A practice copy may anonymize the host**, `const BASE_URL = process.env.BASE_URL || 'https://api.example.com/...'`,
  but say which copy is which: the graded submission must hardcode the real host, because nothing sets that env
  var in the grader. The failure then surfaces as an HTTP-status error inside the helper's own status check, one
  line away from the real cause, not as a DNS error.
- **Paginate on `total_pages` from the first response**, and put `page++` after the record loop — inside it
  skips records and exits early.
- **`?? 0` turns a misspelled field into a silent zero**, so the formula quietly drops a term. Copy field names
  from the example payload character for character; a null guard is not a spell check. Trim the string argument,
  because CRLF input lands in the query as `%0D` and returns an empty page.
- **Ties are usually unspecified**: keep the first maximum in API order and say so rather than inventing a
  tie-break.
- **Verify against a local two-page mock when the host is anonymized**, using two weights that flip the winner;
  when the real endpoint is reachable, run it and quote one record's score. Recipe and fixture sketch:
  `references/api-task-exercises.md`.

## Vendor platform certification capstones (Academy tracks + defense interviews)

A paid-contract platform (Mercor and similar) ships its own certification: video lessons, knowledge checks,
then a capstone of Preparation plus two AI defense interviews. This is not a hiring round and the rules are
the platform's, so treat it as a scored management exercise rather than an interview.

- **Tell him to use work he already ran an agent on.** The capstone asks for a real multi-step task with a
  reviewable artifact, real context, a standard he already holds, and no confidential data. His own products
  qualify; a project with a live run history (failures included) scores better than a clean new one because
  the diagnosis is evidence, not reconstruction.
- **The defense is graded on setup, review, diagnosis and iteration — not on the artifact.** Answer in the
  fixed order: task as an outcome → the four-part setup (goal, sources by name and what was excluded, output
  format and destination, accept/reject standard, plus "document your path") → run-1 defects in the output
  AND one trajectory observation → a named lever per defect → the change made → run-2 measured improvement →
  the raised-bar run. Quote specific numbers and name one contradiction found in the same batch.
- **Never upload the repository.** Contractor agreements carry a CIIAA whose background-IP clause can grant a
  perpetual licence over prior IP once it is "incorporated" into work for them. Narrate the project, quote
  redacted evidence, keep public identifiers public, and if a fresh unowned artifact is wanted, run the
  formal capstone on synthetic inputs with the real rules. Clause analysis and boundary checklist:
  `references/platform-certification-capstones.md`.
- **Grade-time artifacts go to the `Job Ops` Notion project** (`notion-publish doc`, then `log`), with a
  working copy under `<job-ops dir>/mercor/`; Desktop is TCC-blocked for the shell, so transfer with
  `ssh 127.0.0.1 'cat > <path>' < local.md`.
- **Answer knowledge checks in the chat as you click them**, and hold the final submit until he says go — a
  half-finished check restarts on reload without burning an attempt, a submission burns one. Driving the
  course UI itself belongs to `macos-computer-use`.

## No-req, no-call rule for recruiter discovery calls

Max's policy: an intro/discovery call with a recruiter or agency only earns calendar time when a
specific job exists. A recruiter who wants 25 minutes to "explore fit" without stating a req is a
pressure artifact, not a lead — cancel it and free the slot.

- **Clear job = all of: employer or end client, title, level, remote/hybrid + location, comp band, and
  where he sits in that req's process.** Anything missing in writing is not a clear job. "The opportunity
  we discussed" with no client, no title and a "submission window closes in 3 days" line is the classic
  fail — urgency in place of information.
- **Check the booking, not the title.** Calendly shows the host's name in the event title and
  `noreply@calendly.com` as organizer, so a self-booked slot looks like it was scheduled on him. Read the
  event's `creator` field: `max.petrusenko@gmail.com` means HE booked it off the recruiter's link. The
  recruiter's own note lands in the "Please share anything that will help prepare" answer field of the
  Calendly confirmation email, so a host reply lives in mail, not in the calendar.
- **Cancel from the event's Calendly cancellation URL, not by deleting the calendar entry.** The delete
  link is in the event description (`https://calendly.com/cancellations/<id>`); open it, type the reason in
  `textarea[name=cancel_reason]`, click the `Cancel Event` button, and wait for `Cancellation Confirmed`.
  Deleting the Google Calendar copy alone never tells the host, so they still expect the call.
- **Calendly does not always remove the synced Google Calendar event.** After `Cancellation Confirmed`,
  re-read the calendar; if the entry is still there it is stale, so delete it explicitly with
  `gws calendar events delete --params '{"calendarId":"primary","eventId":"<eventId>"}'` and re-list the
  day to prove only the busy blocks remain. Two verifications, not one: the Calendly confirmation AND the
  empty calendar slot.
- **Sweep the rest of the pipeline with the same rule.** Search `(discovery call OR intro call OR "quick chat"
  OR "brief call" OR "screening call") newer_than:21d`, then read each upcoming event's organizer and
  attendee domains. Named-req threads keep their slot; unnamed ones get cancelled; emails that never became
  events get no reply at all.
- **Do not send the "send me the reqs first" note instead of cancelling.** That was the earlier proposal and
  he rejected it: the reply is what invites more recruiter process. Cancelling is the action.

## Pitfalls

- JobOps DB is the first lookup for a role that already exists in the pipeline:
  `sqlite3 ~/Desktop/Projects/oss/job-ops/data/jobs.db`, table `jobs` by fuzzy employer match, then
  table `job_notes` for `job_id`. The notes carry the full recruiter history, prior prep, and the
  resume path. `*.bak` filenames in `data/` are a useful index of what happened and when.
  **The path moves between hosts and mirrors.** One `find` for `jobs.db` under `~/Desktop/Projects`
  settles it in a single call; when no copy exists, stop hunting and use the tracker that does: the
  prep markdown under `~/Desktop/job-ops/strategy/`, the resume builders under `~/Desktop/job-ops/resume/`,
  and the Notion `Job Ops` project. Four failed `ls` calls on a stale path cost the same time as the
  whole prep.
- Record a new round as a `job_notes` row plus a `stage_events` row so the tracker matches reality.
  Note-but-do-not-answer: never schedule, accept terms, or resend a resume from a prep session.
- Max usually already had a spec in mind. If he sends an outline or a file layout, build that; do not
  improvise a differently-organised equivalent and present it as the deliverable.
- Don't stop at the research. For a practical round he wants the artifact: the repo, the runnable
  interviewer, the drill harness. A brief alone leaves him doing the build himself.
- Scope creep at the end of a long prep session: he asks for the short version and receives another
  document. When he signals turn fatigue or asks for "the most important things", collapse to the
  ranked list — no new files, no new sections. A prep repo that keeps growing past his interest is
  worse than a short one he actually rereads.
- After a bulk restructure of a grown repo, verify the real tree before committing. `git add -A`
  happily stages an unintended sweep of root files into a subfolder, and `git show --stat` renders the
  result as tidy renames (`X => docs/X`), so the damage reads as deliberate. List the root and each folder
  directly and read `git status --short` before trusting a move — a grouped `ls` output can hide the very
  files you were checking for.
- Prep docs are multi-section numbered markdown, and sections get inserted after the fact. A `patch`
  whose `old_string` is a heading and whose `new_string` does not re-include that heading DELETES the
  heading — it will look like the section merged into its neighbour. After any insert or renumber,
  re-grep `^## ` to confirm the sequence is intact and unbroken, then grep the doc for cross-references
  ("section N", "see NFR-X") and fix them: an inserted section silently shifts every number below it.
- **Cap what a page read returns.** A whole-page dump into a calling agent's context is refused as "too much
  context passed"; `readpage --max 1200` plus a prompt that asks for the block only is the shape that works.
- Don't guess who the interview is with — one `session_search` + DB check beats assumptions. Sessions mention calendar stubs that LOOK like interviews but are self-created placeholders.
- Don't spend 10 tool calls when the call starts in 1 minute. Two parallel lookups (session_search + WAS browser) is usually enough; deliver the tight version and offer a deep-dive for round two.
- WAS company pages are JS-rendered: curl gives a 404 page, API endpoints 404 — use the browser. Job card comp is on the listing page itself.
- Don't coach him to fake commitment to fit a founding role. Fit advice must be honest against his hard constraints, even when the company is good.
- **A recruiting email that tells him to use Cursor / Copilot / Devin describes the ROLE, not that round's policy.**
  The same interview that urges him to code AI-natively can restrict AI tools to one mid-round window and record the
  rest — so "we expect you to use AI tools" is never blanket permission. The platform's own `RULES.md` and the live
  phase banner override the recruiting copy, and the banner is the authority in the moment. Read the repo's rules
  before producing anything.
- Do NOT re-apply or mention comp bands on the call itself — comp anchoring is for the negotiation conversation, not the intro. During a technical round, do not re-anchor rate at all: get scope, end customer, and written terms first.

- **Check the clock and the calendar before writing any process brief.** He asks for the job-op context
  in the same minute a round begins; a tidily reconstructed pipeline handed over after the call is wasted
  work, and live mode is a different answer (policy gate, fast snippets). One calendar read plus the
  browser-history join timestamp settles which mode you are in.
- **`gws` send: `threadId` belongs in the JSON body.** `--json '{"raw":"<base64url>","threadId":"<tid>"}'`.
  A `threadId` passed through `--params` sends the mail fine but returns a NEW thread id, so his own copy
  lands in a separate thread instead of the conversation. Set `In-Reply-To` and `References` from the
  parent's headers as well — that is what threads it in the recipient's client — then read the sent id
  back before reporting the send.
- **Answer "was this followed up?" only from the sent folder.** An inbound ack, a recruiter check-in, and
  a status notice all read as progress; the `in:sent` query is the evidence. A sweep that skips it reports
  the wrong pipeline state back to him.
- **Answer "based on the recruiter's reply" from the recruiter's newest message, then separate what is
  written from what he inferred.** Query the sender's mail (`from:<addr>`) and read the newest body before
  saying anything about sequencing. Often there is no new mail at all and the most recent message is the
  invite for the round just finished; then the honest line is "nothing new from her since <date>, '2 of 4'
  means two rounds remain, and the lead-then-VP order is your note, not her email". Attributing a round
  order to a mail that does not state it makes him prepare for the wrong round.
- **Resolve the person before researching them.** His pipeline carries several recruiters whose short names
  collide across companies, so a request to research "Raj" can be a different human than the one you find
  first. Search the threads for the short name, then echo the full name plus address you are about to
  research before spending lookups. Guessing wrong burns the entire research pass and the reply built from it.
- **A vendor req's employer-of-record is in the mail, not in the title.** Vendor threads ask for a legal
  business name, a monthly rate and exclusivity because they are placing him with a client. Read the JD for
  the industry organ it names, price to that industry, and answer the comp question as a rate reply rather
  than a salary reply (`references/vendor-comp-replies.md`).

## Related

- `references/live-coding-systems-interview.md` — the build-under-interruption round: scoping protocol, FR/NFR discipline, hardware access models, debug narration, the local scaffold recipe, and the scoring dimensions.
- `references/system-design-rounds.md` — HLD round shape: the eight-block skeleton, the three assumption
  numbers, the entity filter, and the canonical URL-shortener answer with its DDL, API table, verified
  constraint evidence and closing lines.
- `references/data-model-schema-drills.md` — schema/data-model rounds: the recurring entity corrections,
  the money/snapshot/immutability rules, discount vs promo modeling, multi-buy and refund arithmetic,
  tax placement with dated rates, serialization and locations, offsite stock and the fulfillment ladder,
  and the local-Postgres invariant harness.
- `references/code-review-exercise-rounds.md` — the "fix this buggy service" round: transcription order, the money/cache/concurrency bug taxonomy with the line-level signature of each, the self-test harness that proves a fix, the line-by-line walkthrough format, and the ceiling paragraph.
- `references/lld-canonical-problems.md` — published-spec LLD rounds: the entity filter that is actually scored, the decisions worth defending, complexity, the scenario trace, edge cases, the extensions they ask for, per-level grading expectations, how to document deviations from the reference, the HTML-to-PNG diagram recipe with vision verification, and the two-folder ready/practice deliverable with its verification triple.
- `references/locke-2026-08-07-worked-example.md` — full arc of a time-boxed "prep me for my 2:15" ask: two-call discovery, WAS comp extraction, comp anchoring, the "why you" pitch, and the post-call fit reality-check.
- `references/follow-up-sweep.md` — the sweep in depth: the query sets that cover a whole pipeline, the
  `gws` send recipe with the threadId body field, the channel table (federal notice vs ATS vs recruiter),
  and the ranked follow-up ladder.
- `references/vendor-comp-replies.md` — comp replies to agency/hiring-platform recruiters: recognizing the
  placement model, the anchor source hierarchy (his own confirmed rate, the vendor's own band, LCA data,
  base guides), W2 vs 1099 conversion, the question list to send with the number, dual-submission and
  exclusivity rules.
- `references/algorithm-pattern-drills.md` — LC-style drill deck: attack loop, trigger table, the
  sliding-window / tree / linked-list templates with their traps, design-prompt table, the differential
  verification harness, and the 12-point code-review checklist for the review half of an assessment.
- `references/api-task-exercises.md` — single-function API exercises: the handoff format (statement plus
  starter code, never a solution), host anonymization vs the graded copy, the pagination recipe, and the
  pitfalls that cost points (`?? 0` hiding a misspelled field, `page++` inside the loop, CRLF input, ties).
- `scripts/gmail_job_sweep.py` — runs the inbound stage queries plus the per-employer sent check in one
  call and prints a date/from/subject table.
- `ats-job-application-automation` (user-owned) — job discovery/submission side of the same pipeline.
- `career-application-negotiation` (user-owned) — offer/step negotiation and resume evidence packets.
- `references/platform-certification-capstones.md` — vendor certification capstones (Mercor Academy and
  similar): assessment shape, the defense answer order, concept one-liners, the CIIAA background-IP
  boundary, and where the grade-time artifacts live.
- `references/live-page-reading.md` — reading the tab he already has open: the two transports, the
  `readpage` command and its flags, why DOM beats OCR, the multi-display capture fallback, and the
  boundary that keeps a read tool from becoming a mid-round answer feed.
- `references/coding-round-style.md` — the code he types in a round: contract first, units in names,
  guard clauses, explicit boundaries, integer-cent money, and the closing line that names what he did
  not handle.
