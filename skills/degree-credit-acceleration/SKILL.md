---
name: degree-credit-acceleration
description: Use when finishing a degree faster via transfer credit.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [education, transfer-credit, wgu, competency-based, degree-planning]
    related_skills: [credential-evaluation-applications, google-workspace, notion]
---

# Degree Credit Acceleration

## When to use

Max asks how to finish a degree faster, how many credits he still needs, whether Study.com / Sophia / StraighterLine / Coursera will count, whether a certification he could earn replaces a course, or what a shortcut actually saves in money and terms. Also use when he forwards an influencer video about a "degree in 6 months" and wants it turned into a plan.

## Rule 0 — the official transfer evaluation is the only source of truth

The evaluation is normally a PDF attached to an email. Pull it before advising:

1. Search Gmail for `transfer evaluation`, `degree plan`, `academic evaluation`, plus the school name.
2. Fetch the message with `format=full`, walk `payload.parts` recursively for the part carrying `filename` + `body.attachmentId`.
3. Download with `gws gmail users messages attachments get --params '{"userId":"me","messageId":"MSG","id":"ATTACHMENT_ID"}' --format json`, base64url-decode `.data`, write the PDF, then `read_file` it — the PDF text layer extracts cleanly.

Extract into a table before saying anything about the plan: total CUs, awarded, remaining, percent complete, evaluation date, anticipated start date, and **each course row with its verbatim "Requirement for transfer" wording**. That wording is the whole plan; paraphrase it and you lose the constraints.

Never infer credit from a degree name or from the school's marketing catalogue. A conferred bachelor's may satisfy admissions and award **zero** course credit — those are different things and the evaluation is the only place the difference is written down.

## Rule 0b — establish enrollment status, never infer it

Whether the first term has started decides everything downstream: before a term opens, transfer
credit is still buyable and a program switch is cheap; after it, the transfer window is closed and
a switch means restarting the evaluation. Establish the fact explicitly and branch the advice on
it — do not reason it out from artefacts.

Weak signals coexist with "not started" and must never be read as enrollment: an *anticipated
start date* printed on the evaluation, a **booked proctoring appointment** (Meazure/ProctorU
notices go to prospects and to cancelled terms alike), program newsletters, and the existence of
a student ID. All four were present in a case where no term had ever run. Ask one direct question
— "has a term actually run, or are you still pre-registration?" — and name which signal made you
want to ask.

If you asserted enrollment and the user corrects it, retract in the **first paragraph**, say what
the earlier advice assumed, then rebuild the plan against the open window. A correction buried
underneath the new plan reads as though the stale advice still stands, and the plan's cost figures
will have been computed under the wrong regime.

## Rule 0c — an admission gate is not a credit decision

"Zero transfer credit" and "you must pass a course before we admit you" are separate findings and
must be reported separately. A school can evaluate every transcript it holds, award 0 of N CUs,
**and** simultaneously require a specific preparatory course as an admissions condition. Reading
the zero as "they never looked at my credentials" is the wrong conclusion and it sends the user
toward re-sending documents that were already processed.

Find the admissions letter before theorising: search Gmail for `from:<school>.edu` and read every
message from the *enrollment* team (not the marketing list, not the course instructor's
newsletters). It states the gate explicitly and usually names the course and what satisfying it
buys — at WGU, a non-CS bachelor's triggers a required `Foundations of Computer Science` course at
WGU Academy, which "when paired with an accredited bachelor's degree, guarantees admission" to the
CS master's. A foreign, non-CS, or nationally-accredited degree is the common trigger; the gate is
about *admission*, and passing it converts an application into an offer rather than awarding CU.

Consequences that change the whole plan:

- **A gate course is not a term.** It is bought separately, is not one of the program's CUs, and
does not start the transfer clock. Do not report it as the first term, and do not tell the user
their transfer window has closed because they are "in a course".
- **Gate courses are usually subscription access.** Overrun bills monthly and cancellation
  deadlines can fall days after the required exam — read the access/cancellation emails and warn
  before the exam date, not after.
- **Order matters at the boundary.** Passing the gate and *then* asking "can external credit still
  be added?" is free. Asking after a program term begins is not. Put that sequencing in the plan
  as a hard step, not a suggestion.

## Rule 0d — answer what is documented before drafting a question to a human

A question list addressed to the school is the **last resort**, not the first deliverable. Every
"does X count / can I still / how much is Y" question has a documented home, and shipping it to a
counselor instead of reading that page wastes a week and makes the agent look like it cannot read:
program and catalog pages, the admissions/transfers policy pages, the credit-by-exam page, the
scholarship and financial-aid pages, the provider's own pricing and ACE-credit pages, and state or
agency program pages (workforce grants, free-tuition schemes, employer benefits).

So run the research first, then split the list in two and present it that way:

- **Answered** — the finding plus the exact URL, one line each. These never go in the email.
- **Genuinely unanswerable** — the questions a document cannot settle because they turn on *this
  student's record*: whether a specific foreign transcript was received, what a particular course
  will be recognised as, whether a deadline can be extended for this individual. Those are the
  only ones a human has to answer, and they are what the email contains.

Deliver the residual list **numbered and paste-ready as an email**, so the user can forward it
without rewriting it, and say plainly which questions you resolved yourself. Never hand over a list
of questions that a public page already answers — the user asked for the answer, not a research
assignment.

## Rule 1 — classify the program level before recommending any provider

- **Undergraduate / competency-based** (WGU BS, similar): ACE-recommended providers (Study.com, Sophia, StraighterLine, Coursera) legitimately fill gen-ed and lower-division courses. One course per week is realistic, many in a day.
- **Graduate (any master's)**: ACE providers do **not** apply. ACE credit recommendations are issued at undergraduate level. Graduate transfer rows name graduate-level coursework from a USDE-recognized institutional accreditor (official transcript straight from the registrar, completed within the last five years) and/or specific industry certifications.

State which regime applies in the first paragraph of the answer. Getting this backwards produces a confident plan that wastes the user's money.

### The per-program certification list outranks the marketing page

Before promising any certification, open
`https://www.wgu.edu/admissions/transfers/transcript-request/transferable-certifications.html`
and expand the accordion for **the exact program**. Each program has its own panel and the
panels differ violently: a bachelor's lists 60+ certifications (Cisco, CIW, CompTIA, EC Council,
GIAC, ISACA, (ISC)², ITIL, LPI including LPIC-1/2/3, Linux Foundation, Microsoft, Oracle, PMI,
Red Hat, Scrum, WGU Academy) while a graduate panel can be **empty — nothing transfers at all**.
Applying the bachelor's list to a master's is how "LPIC-1 buys 3 CUs" becomes a purchase that
moves nothing.

Read the panel by clicking its accordion button and reading the `aria-controls` element's
`innerText` — collapsed panels return an empty string, and some keep their content only inside
the `data-cmp-data-layer` JSON attribute on the wrapper div.

## Rule 1b — what actually converts "my work and knowledge" into credit

Users reasonably ask to turn their experience into credits. The legitimate surface is narrow:
industry certifications (per the program panel), military training and ACE-evaluated corporate
training (via an ACE transcript), credit by exam (CLEP and the school's own assessments), and
official transcripts from an institutionally accredited school. A portfolio, a GitHub history, or
years of shipping software is **not** ACE-evaluated and produces no credit anywhere — WGU's
transfer pages carry no work-experience category at all. Say that plainly, then point at what
experience does buy: it is why the user can clear competency-based assessments in weeks rather
than a term.

## Rule 1c — never automate enrollment, coursework, assessments, or a signature

When asked to register an account at a credit provider and "watch the tests" or sit them, decline
the exam half and deliver the study plan instead. The ACE transcript those assessments produce is
a representation that the named person did the work, and it gets sent to a university as evidence
of competency — automating it fabricates an academic record. The providers also front their
portals with bot detection, so the account on the line is the user's own.

The same line covers the **application itself**. Creating the account, accepting the enrollment
agreement, and submitting an admissions form or a FAFSA are attestations made under the
applicant's identity: citizenship and aid status, income, criminal-history and selective-service
answers, and an electronic signature. Driving the user's own Google session does not change who
signed, and a wrong answer there is the user's exposure alone — aid clawback, a rescinded
admission, a false-certification finding that follows them into every later federal loan.

Split the work at the signature:

- **Do:** read the form, resolve every field to a documented answer, assemble the document
  checklist, draft the essays in the user's voice, sequence the clicks, and name the few fields
  that only the user can answer.
- **Do not:** log in as them, type their password, accept an agreement, or click submit.
- **Say it once, short, then pivot.** One or two sentences on what you will not do and a clause on
  why, then spend the rest of the message on the packet you *did* build. Repeating the risk across
  several paragraphs reads as lecturing, and it buries the deliverable the user actually asked
  for — they came for the plan, not the warning.

## Rule 2 — verify the influencer's method against the actual course list

When the user sends a video, a spreadsheet, or a thread about a shortcut:

1. Pull the video's `--write-info-json` metadata and read the description and chapters. The description usually names the intended audience and the first sentence often disqualifies itself ("this is about the Bachelors degree").
2. Download the linked mapping spreadsheet (Google Sheets: `.../export?format=csv&gid=<gid>`) and diff its course IDs against the evaluation's course IDs.
3. If the intersection is empty, say so with the count, and do not recommend the method. "Zero of the mapped courses appear in your program" is the most useful sentence in the answer.
4. Reconstruct the arithmetic: transfers claimed + classes remaining should equal the catalog's course total. When they do not sum, the video is tracking a different catalog year — flag the drift and verify the exact list against the school's current program guide before planning around it. A short talking-head video is a hypothesis about structure, not a course list.

## Rule 3 — price per CU, then compare against the flat-rate term

**Rank every route by out-of-pocket cost first, elapsed time second.** Max optimises for cheap, not
fast: when he says he wants a degree "as fast as I can and as cheap as I can", the operative half
is cheap, and a plan that shaves months for thousands of dollars is the wrong plan. A costed table
of alternatives is the deliverable; speed is the tiebreaker line under it, never the headline.

**The first lever is institutional money, not credit.** Before pricing a single provider, open the
school's scholarship index and filter for the exact program code. A per-term award usually exceeds
the value of every transferable certification combined, and it is the only lever that reduces a
flat-rate term without changing what the student has to learn. Optimise scholarships first and
credits second — the other order produces a good plan with the wrong total.

**First stop is the school's own single-course catalogue, not a third-party provider.**
Competency-based universities sell individual self-paced courses far below ACE-provider
subscriptions — WGU's Single Courses page advertises "starting at $25, most courses cost $25 each",
2–3 months self-paced, with overrun billed at $99/month, undergraduate level, and "the credits you
earn from your course can apply toward a WGU degree". That is roughly a twentieth of a Study.com
month for the same undergraduate credit. Check it before quoting Sophia or Study.com, and confirm
two things in writing: the CU value of each course, and whether a course bought to satisfy an
**admission gate** also posts degree credit (a gate course and a credit course can be different
products at the same price).

Build a table of item, cost, CUs recovered. Then apply the break-even rule: a flat-rate term buys unlimited CUs, so buying an individual transfer course is rational only when it eliminates an entire term — normally the final one. Certs are worth buying early because they are cheap, fast, and unambiguous.

Rank the routes in this order: named certification (cheapest and fastest) → single small graduate course if a row needs only 2 units → graduate coursework for the rest. Never lead with the expensive tier because it recovers more units.

## Rule 3b — check for an accelerated combined pathway before pricing two degrees

"Bachelor's first, then a master's" is frequently sold by the school itself as one combined
program, with graduate bridge courses that count toward both degrees. Search the department's path
for `accelerated`, `combined`, `4+1`, or `bridge` before quoting the sum of two separate degrees.
WGU's lives at `/online-it-degrees/computer-science/accelerated.html`: 39 courses, an ABET-
accredited BSCS plus **three graduate courses taken during the bachelor's**, then one of three
master's specializations (AI & ML, Computing Systems, Human-Computer Interaction). Pricing two
full degrees when a combined path exists overstates the cost by a term or more, and misses the
fact that three graduate courses are then not paid for twice.

## Rule 4 — the deadlines that void the work

- Transfer credit is typically **not awarded after the first term start date**. Everything must be submitted before a term opens.
- An evaluation older than ~30 days may have to be **re-run under newer policy**. Re-confirm currency in writing before paying for anything.
- Certifications usually must be **current or completed within five years, whichever is lesser** — prefer a non-expiring cert over a shorter-lived one even at higher price.
- **Unit counts must match.** A 2-unit row is not filled by a 3-unit course. Read the unit figure, not just the subject.

## Rule 5 — deliverable shape

Write into the **existing** Notion page for the school, never a new database. Three layers work well:

- **Dashboard page** — shortcut table (program code, course-code families, cert acronyms), a hard-state table (credits awarded / remaining / % complete), and the key links. Preserve any child pages already under it.
- **Plan page** — phases with checkboxes, a cost table, a risk register, and an open-items list.
- **Evidence pages** — verbatim transcription of the evaluation, plus the video write-up with chapters and links.

Never state tuition you did not read from an official page. Program pages 404 or sit behind Cloudflare more often than not; mark the figure unverified and name what is missing instead of guessing.

Build each page as a markdown file, then publish it:

```bash
ntn pages create --parent "page:<parent-id>" --content "$(cat /tmp/page.md)" --json
ntn pages edit "<page-id>" --content "$(cat /tmp/page.md)" --allow-deleting-content --json
```

`--allow-deleting-content` is required when the rewrite drops blocks. A rewrite also drops child
pages unless they are re-listed as index lines in the replacement body — enumerate them first with
`ntn api "/v1/blocks/<id>/children?page_size=100"`. Nothing is written until the command returns a
page id; put that id in the reply.

## Rule 6 — route "should I switch degrees" through the job ledger, not vibes

A degree question is usually a job question, and the user will notice if the advice ignores the
market evidence. Before recommending a program change, count what they are actually applying to:
JobOps keeps every attempt at `~/.hermes/scripts/state/apply/applications.jsonl` on mini, with
`status`, `lane`, `role`, `company`, `url`, `reason`. Bucket the `submitted` rows by `lane` and
by `role` and state which degree those titles match. The ledger stores no job-description text,
so never claim it proves a degree requirement — say what it does show (the target market) and
mark the requirement itself unverified.

Then cost every option side by side — stay, switch, or both — on path length, out-of-pocket per
term, and the credential at the end. A second bachelor's stacked under a conferred bachelor's is
almost always the worst of the three. Recommend the option the evidence supports and name the
single fact that would flip the decision (usually: did the first term actually start yet).

## Pitfalls

1. **Answering from the video instead of the evaluation.** The evaluation decides; the video is a hypothesis to test against it.
2. **Calling a certification "accepted" without checking the exact cert name in the evaluation row.** Rows name one or two specific certs, not a family.
3. **Assuming a counselor email exists.** Search before referencing one; a program can be handled entirely by phone. Say "no thread found" rather than inventing a correspondent.
4. **Buried deadline.** Re-evaluation windows and the first-term-start cutoff kill more plans than price does; lead the plan with them.
5. **Cert version drift.** Vendor exams get versioned and retired; confirm the current exam code before telling the user to book.
6. **Reading the general "certifications we accept" page and calling it done.** It is a per-program accordion; the panel for the user's own program is the only one that counts, and it is sometimes empty.
7. **Pricing a provider from memory.** Study.com / Sophia / StraighterLine monthly prices move; re-read the pricing page the same day you quote it, and say which day that was.
8. **Inferring enrollment from a proctoring email, an anticipated start date, or a student ID.** All three survive into the not-yet-started state; ask before advising on the transfer deadline, and treat the answer as the pivot of the entire plan (Rule 0b).
9. **Accepting a pasted recommendation without checking which program it names.** Users paste answers from other assistants, forums, and videos that are correct for a *different* degree — the tell is usually in the first sentence ("WGU's Bachelor of Science in Computer Science program"). Quote that line back, name the program the user is actually in, then say which parts of the pasted advice do and do not survive. Agreeing because the advice sounds confident is how a plan gets built around the wrong transfer table (Rule 2).
10. **Reporting "they ignored my credits" when the evaluation did run.** A 0-award evaluation plus an admissions gate is the evaluated result, not a skipped one. Lead with what they concluded, then the gate (Rule 0c).

## Reference

- `references/wgu-mscsaiml.md` — WGU specifics: 31-CU structure, the nine transfer rows, cert options and prices, the WGU Academy admission gate and its $25 single-course catalogue, policy quotes, and the BSCS-vs-master's-vs-accelerated cost matrix.
