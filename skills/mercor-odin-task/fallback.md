---
name: mercor-odin-task
description: Prepare a Mercor Project Odin (Mac screen-recording) task end to end — pick an idea, fill the 5-heading idea box, write the narration script, build the starting files, and draft Metadata.rtf + upload checklist. Use for "mercor idea", "odin task", "odin recording", "metadata.rtf".
---

# Mercor Odin task prep

This skill covers prep only. The recording itself is Max working live, because no AI is allowed while recording.

Rule sources, read 2026-10-31:
- the orientation video and the idea-submission video (transcripts are in the session scratchpad)
- the Studio task page and the offer page in Brave
- the Slack cache

The Writer Handbook was not read (it needs Google auth). Confirm against it, and check the restricted list at:
`#odin--announcements` → Project Odin Resources → Odin Writer Guidelines → Overview → "Restricted app list".

## Idea rules

- The idea is something Max knows well, uses apps on the Mac, and would be hard for an AI model to already know. Complexity comes from decisions, not from extra steps or extra apps.
- Length (#odin--ideation canvas, 10-31): plan 15:00–50:59 including intro and epilogue. Reviewers accept up to 54:59.
- Epilogue (ideas approved on or after Oct 19, 6 PM PT): a 3–4 min narrated epilogue covering how you verified the result, your approach, challenges and quality.
- It must be your actual professional work, not a demo of an app. "How to use VS Code / Notion" tours get rejected.
- Loki is deprecated: tag @Maven in #odin--ideation. The canonical app policy is https://odin-mercor1.vercel.app/validated-apps (login required).
- Prefer 3 apps that each contribute meaningfully. One app is fine if the task is complex enough.
- App rules:
  - Don't use banned apps.
  - Limited-use apps must stay under the "20%" rule plus their own conditions.
  - Chrome and Safari are allowed, though Firefox is preferred.
  - TextEdit is banned except for creating Metadata.rtf.
  - Avoid desktop Excel because it breaks TaskRecorder. Google Sheets or Excel in a browser work, and Numbers is fine.
  - If an app isn't listed, choose "Other" and enter its exact name.
- Input files are optional and must be prepared before recording.
  - Use only CC0 or public-domain files, or files Max makes himself.
  - No proprietary information and no PII.
  - Gemini-prepared inputs are allowed if disclosed; the Gemini watermark is OK, other watermarks are not.
- The automated Idea Check takes about a minute and checks:
  - completeness
  - **uniqueness against other submissions** (common task types get bounced)
  - requirements
  
  If it's sent back, refine the text in the same box and resubmit. Material plan changes after approval need re-approval.
- Help: tag @Loki in #odin-ideation and give your profession, daily work and the apps you know. Technical problems go to #odin--helpdesk. Ask Maven first, then escalate with the task link, current step, expected result, actual result and a screenshot.

## Idea box template (all five headings required)

```
Domain / Role: <field> — <who does this professionally>
Goal: <one concrete outcome, with numbers>
Starting materials: <from scratch | named CC0/public-domain/self-made files and what's in them>
Steps (with the apps for each):
1. <App>: <expert action + the decision involved>
2. ...
Deliverable: <exact file names + formats>
```
Apps field: type every app named in Steps, pressing Enter after each, and no other apps.

## After approval: prep

1. Keep working in the same Studio task (status "In progress"). Copy **only the Goal section, verbatim**, into three places:
   - TaskRecorder
   - an opening "goal document"
   - the "request" section of Metadata.rtf
2. Write Metadata.rtf in TextEdit:
   - the approved goal
   - the task steps
   - Topology: apps in the order you use them, repeating an app each time you return to it, e.g. `Safari (LOOKUP) -> Numbers (CREATE) -> Calendar (CREATE) -> Numbers (EXPORT)`
3. Prepare the screen:
   - launch every app, sign in, open the files, then minimize them
   - hide the approval ID
   - close personal tabs, email and notifications
   - only the goal document is visible behind TaskRecorder

## Recording rules

- Do the whole task in one take. Never edit the production recording.
- **Intro, under 20 s:**
  1. Start recording and minimize TaskRecorder.
  2. Say: "I will be beginning my task soon. Here is the workflow I have in mind." Then give one sentence of plan.
  3. Close the goal document, bring the apps forward and start.
- **Narration matters most.** Say what, where and why, like teaching a colleague. Name the controls ("the blue Export button, top right"). Give the decision behind each meaningful step. Point with the cursor and move deliberately. Keep it under about 220 words a minute.
- **The 45-second rule:** no continuous typing, mouse inactivity or audio silence longer than 45 s. Break long data entry into chunks, and between chunks review, point or explain.
- **Screen:**
  - Keep one clear active window, or arrange windows side by side.
  - Keep the menu bar, clock and dock visible.
  - Avoid full screen and stacked windows.
  - Dialogs inside the same app may overlap briefly; close them after use.
  - Use one display.
  - No AI anywhere on screen: Copilot off, no Safari summaries.

## Upload and submit

Upload 4 files in Studio:
1. Video.mp4
2. the TaskRecorder zip, unmodified
3. Deliverables.zip
4. Metadata.rtf, in its own field

Then:
1. Run both AutoQC checks. Fix or dispute every **major** flag; a dispute explains why and gives timestamps. Minor flags are advice only.
2. If the problem is a file, upload a corrected file. If it's the recording, re-record in the same task.
3. Rerun the checks, complete the checklists honestly and click "Submit for review". Saving a draft is not submitting.

Each task gets at most 3 reviews.

## Pay (from the offer page and Studio)

- The contract is $60/hr with weekly Stripe payouts, tracked by Insightful (signed in with @mercor.expert).
- Task 1 isn't paid hourly: $50 on submit and $100 on approval.
- Group awards for tasks 2–4: $100 when all three are submitted and $150 when all three are approved.
- Trial: 12 paid hours for 3 tasks, plus 3 hours per approved task. This conflicts with the offer page's 3 hrs/week cap; the Payments tab of the Handbook should settle it.
- Payment issues go through the "Payment & bonus dispute form".

## Automation boundary

The skill generates:
- the idea text
- a timed narration script, with a talking point at least every 45 s
- synthetic starting data
- the Metadata.rtf draft
- the checklists

It never drives the recording, never produces the deliverable, and runs no visible AI during the take.

## Idea bank (ranked for Max)

### 1. STR host: monthly Florida rental tax reconciliation (recommended)

This is Max's real work: DR-15 plus Broward TDT for 917 SW 18th. It's niche, which helps it pass the uniqueness check, and it's decision-heavy:
- what's taxable: cleaning fees count
- exempt stays: over 6 months
- what the platform already remitted versus what's owed for direct bookings

```
Domain / Role: Short-term rental host / bookkeeper in Florida filing monthly transient rental taxes.
Goal: Reconcile one month of bookings (12 stays, Airbnb + direct) and compute the Florida state sales tax + county surtax and Broward County Tourist Development Tax still owed after platform-remitted amounts, ready to enter on the DR-15 and county return.
Starting materials: A self-made synthetic booking log CSV (12 rows: dates, channel, nights, rent, cleaning fee, platform-remitted Y/N). No real guest data.
Steps (with the apps for each):
1. Safari: look up the current Florida transient rental rate, Broward surtax and Broward TDT rate on the official FL DOR and Broward County sites.
2. Numbers: import the booking log, add a rates table, flag exempt long stays and which channel already remitted tax.
3. Numbers: formulas for taxable receipts (rent + cleaning), tax per jurisdiction, minus platform-remitted; SUMIFS by channel; tie-out check row.
4. Numbers: summary sheet mapped to DR-15 lines (gross, exempt, taxable, tax due) plus a revenue-by-channel chart; export to PDF.
5. Calendar: create filing-deadline events (due the 1st, late after the 20th) with reminders and export the .ics.
Deliverable: STR_Tax_Oct2026.numbers, STR_Tax_Oct2026_Summary.pdf, STR_Tax_Deadlines.ics.
Apps: Safari, Numbers, Calendar
```

### 2. Data analyst: NOAA weather vs Miami event attendance

NOAA data is public domain. The flow is Safari, then Numbers, then Keynote, and the deliverable is a .numbers file plus a Keynote PDF.

### 3. Software engineer: small Python CLI with tests

The flow is Terminal, then VS Code with AI off, then Terminal. Watch the 45 s typing rule, which makes this one risky.

### 4. Community event organizer: workshop budget + run-of-show

Numbers, Keynote and Calendar. It's easy to record, but it may read as too simple.

## Output when invoked

Pick an idea, or take one from Max, and produce:
1. the idea box text
2. the Apps list
3. a timed script (intro under 20 s, talking points at least every 45 s)
4. the starting data
5. a Metadata.rtf draft
6. the prep, recording and upload checklists

Save everything to `~/Desktop/mercor-odin/<task-slug>/`.
