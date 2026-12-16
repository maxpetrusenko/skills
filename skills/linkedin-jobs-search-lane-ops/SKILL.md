---
name: linkedin-jobs-search-lane-ops
description: "Use when running the linkedin-jobs-search-daily lane."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [linkedin, jobs, cron, easy-apply, jobops, mini]
    related_skills: [ats-apply-daily-lane-ops, waas-apply-daily-lane-ops]
---

# LinkedIn Jobs Search Lane (linkedin-jobs-search-daily)

## When to Use
- You are the agent for a cron run of `linkedin-jobs-search-daily` (11:00 ET weekdays on the mini), or
- A run reported fewer submits than the floor of 5 and you need to find out where the budget went, or
- You are changing the lane's prompt, shortlist, or ledger behaviour.

## Lane facts
- Prompt is generated, not hand-written: `~/.hermes/scripts/linkedin_jobs_search_apply.py prompt` (builder `linkedin_jobs_search_prompt.py`, rules `linkedin_jobs_search_core.py`). Never edit a prompt by hand; edit the builder and re-emit.
- Config: `~/.hermes/scripts/linkedin_jobs_search.json` — `session: li-p3`, `cdp_port: 9334`, `tab_label: jobs-search`, `floor: 5`, `daily_cap: 30`, `easy_apply_daily_cap: 25` (counted separately), `pause_seconds: [120,300]`.
- Lane code and prompt builder: `maxpetrusenko/manager` -> `job-ops/scripts` on `origin/main` (a local checkout's `main` can lag; create the fix worktree from `origin/main`). `job-ops/deploy-mini.sh` deploys the live copies. `li_easy_modal.py` is a live-only ad hoc helper, not deployed by that script.
- Ledger (source of truth): `~/.hermes/scripts/state/apply/applications.jsonl`; seen store `state/apply/linkedin_jobs_seen.json`; events `state/linkedin-jobs/events.jsonl`.
- Stops: `state/linkedin-lane.STOP` (global) and `state/linkedin-jobs-search.STOP` (lane). Check both before every action.
- Helper subcommands, one JSON line each: `prompt plan collect status filter-seen claim fit dedupe classify record blocker-check blocker blocker-clear`.

## The failure shape to design against
Six consecutive runs submitted zero against a floor of five. The cause was never LinkedIn auth and never the fit gate: every run spent its whole tool-iteration budget inside the first or second Easy Apply modal, then died before writing a ledger row. A filled modal plus a missing row is the expensive combination — the work gets paid for, the evidence does not.

Rules that follow:
- **Shortlist first, discovery never.** `collect` (api mode, concurrency 4) already produced the shortlist; the agent reads it and applies. Do not run new searches to "find better jobs" while the shortlist has unprocessed rows. If the shortlist is empty, report a shortfall — that is a discovery problem for the script, not an agent problem.
- **Submit before you browse.** Process rows in order; when two are otherwise equal, take the cheaper apply path first (Easy Apply ~12-15 calls, an external ATS ~20-30).
- **Reserve the last quarter of the run.** `open` + `wait` + `blocker-check` + `snapshot` + `click` is ~5 calls before the modal opens, and each modal step is 2-3. At ~75% of budget stop opening new jobs: finish the one in flight, then record and close.
- **Record at the instant of confirmation**, before any pause or `wait`. `record --status submitted` requires `--confirmed true` plus an existing receipt file, so screenshot first and write the row second, in the same step.
- **Never leave a modal open at the end of a run.** Dismiss → Discard, then `record --status failed --easy-apply --reason "budget: <step>"`. A modal abandoned at 3/4 pages strands the next run on a tab it cannot use.
- **A zero is not an auth failure.** Probe `/feed` fresh before reporting auth trouble. Authenticated lanes produce zeros too, from surface or budget failure.

## Direct-employer and parser safety
- Treat the helper's positive fit result as necessary, not sufficient: inspect the pane's company/description for third-party hiring. Its staffing check uses displayed company-name regexes, and card collection has no description. Publishers such as TaskVerse (Capital One), Torentify (Outlier), Haystack (partner roles), ITMC Systems, PTR Global, Reuben Cooley, Teamware, Mindlance, IDR, and Mercor can pass despite agency/aggregator evidence. Reject evidenced intermediaries; never relabel them as the client to bypass the gate.
- Do not use broad substring matching such as `for our client` to classify intermediaries: it also matches a direct employer's generic `for our clients` company copy. Require explicit third-party hiring evidence or the company industry `Staffing and Recruiting`; manually review ambiguous consultancy descriptions before calling `record`, because a mistaken skip enters seen/dedupe and prevents a clean retry.
- Do not override negative fit decisions. Log parser defects separately: company-history phrases like IDR's “25+ Years of Proven Industry Experience” and Wimmer's “past 20+ years” can be misread as candidate experience. A parser rejection is not proof the role actually requires that tenure.
- If a pane read yields only “About the job”, wait and retry the same pane once; if still empty, record unverifiable/unavailable detail, not a security or authentication blocker.
- Scope Apply control discovery with `[aria-label="Apply on company website"]`, not `button[...]`: it may be either an anchor or a button. After a click yielding no visible new tab, inspect both tab list and CDP page targets before recording failure. Delayed new external tabs can appear after the originating tab is closed; close only targets proven to belong to this run.
- Ashby `skipped_unanswered` can expose a missing helper mapping even for known facts (e.g. “Do you have a college degree?” with a verified bachelor's). Record its exact result; do not claim the candidate lacks the qualification or bypass the approved submit helper.

## Reading the detail pane
- Use the durable probe `~/.hermes/scripts/li_step1_pane_probe_20261024.py`. It takes its browser command from `AB_LANE_CMD` (default `~/.agent-fleet/bin/ab-lane linkedin-jobs-search`) so it obeys the ab-lane rule; pass `noopen` as the 4th arg when the tab is already on the job. It anchors on "About the job", walks up to the smallest pane containing the apply button, and parses `$170K/yr` and `$120K-$150K` correctly (top of range, int).
- Do not hand-roll new pane JS per run. If the probe breaks, fix the probe and keep the fix in `~/.hermes/scripts/`, never `/tmp` — `/tmp` copies have been lost mid-week before.
- After clicking a card: wait for the pane, write the page text, run `blocker-check --url "<tab url>" --html <file> --apply`. A blocker writes the 24h blocker state and the Notion "Pending on me" card itself; when it fires, close your tab and finish.

## Recording and dedupe
1. `filter-seen --ids <id,id,...>` → click only ids in `unseen`.
2. `claim --id <id>` before clicking; `"claimed": false` means another run owns it, skip.
3. `fit --job /tmp/li-job-<id>.json --track <track>` after reading the pane; `"ok": false` = `record --status skipped --reason "..."`. Never override the fit gate.
4. `dedupe --id --company --role` (and again with `--url` after classify). `duplicate` or `unverified` = skip.
5. Confirmation seen + receipt saved = `record --status submitted`; no confirmation = `submit_unverified` (never retried); unanswerable required question = `failed` with the exact question.

## External Apply button: the observed failure mode
- On the `/jobs/search-results/?currentJobId=` view the pane's "Apply on company website" anchor can fire a `Clicked apply` notification, set the job to In progress, and open **no** window or tab. CDP `/json/list` then shows no ATS target at all. This happened on 9 distinct direct employers in one run (2026-11-06), so treat it as a lane-level surface defect, not a per-job quirk or an auth problem.
- A "Preferences match" dialog frequently covers the pane after the click. `press Escape` restores the Apply link; without that the selector reports no accessibility node and looks like a vanished button.
- Procedure per job: fresh scoped snapshot, read the apply control's href, one trusted click, then poll `tab list` and CDP `/json/list` for up to 15 s (a delayed target is normal; one early check is not evidence). If nothing appears and the href is an absolute non-LinkedIn URL, open it in a new tab yourself. Escape, re-snapshot for the new ref, and click once more only when there is no usable href. Still nothing = `record --status failed --reason "External Apply no-op: <elapsed>s, href=<href|none>"` plus `jobops_escalation.py error`. Do not spend more clicks or start guessing ATS URLs.
- Budget consequence: when this fails, only Easy Apply rows can produce submits. Reorder the run toward `easy` rows early instead of walking external rows in list order.

## Modal page-advance safety
- Do not chain `Next` clicks blind. On a 7-9 page Easy Apply modal (Coinbase 7, Kobie 9), a chained click silently skips the Resume page, leaving a previous employer's resume selected. Click once, read the page number, then decide.
- The Resume page must be re-uploaded per job even when a same-day tailored resume is already selected for another company; check the filename matches this job's slug.
- On a 40-minute jitter budget, budget one Easy Apply job for the whole run: contact -> resume upload -> 6+ question pages -> review -> submit is ~15 calls and 8+ minutes.
- `Dismiss` in the modal header can be a no-op on the Resume page (aria-label button present, click does nothing, Escape does nothing). Recover by navigating the `jobs-search` tab back to the search URL, which clears the modal without a Discard confirmation. Never leave the tab sitting on an open modal.

## Easy Apply required cover letter
the cover-letter step can dead-end. Prefer the write-in text area when the step offers one; that route avoids the file picker entirely. "Upload cover letter" opens a chooser, but both body-level `input[type=file]` elements route the file into the **resume** slot, replacing the selected resume, and the cover-letter field stays empty (2026-11-06, Coworked Harmony). Detect it: after upload the modal text shows the cover-letter filename under `Resume*` and still says a cover letter is required. Do not resubmit repeatedly; re-upload the tailored resume once, then escalate, Dismiss, Discard, record `failed` with the exact behaviour.
- The resume itself must still be a fresh tailored upload: click "Upload resume", then upload to the body-level input that exists at that moment, and confirm `checked=true` on today's date before advancing.

## Submit-side failures the modal shows
- Clicking `Submit application` can produce an in-modal alert `We couldn't submit your application. Please try again.` with the modal still on review and nothing in the ledger. Retry exactly once (it repeated on both attempts for one job); if it repeats, that is a LinkedIn-side refusal, not `submit_unverified` — record `--status failed --easy-apply --reason "LinkedIn: We couldn't submit your application. Please try again. (2 attempts)"`, then navigate the tab to the next job URL, which clears the modal without a Discard prompt.
- `Dismiss` in the header can be a no-op on the Review page too; navigating the `jobs-search` tab to the next job's search URL is the reliable close.

## Fit gate cases the helper passes
- Total-years phrasing inside prose is not parsed: `Min - 12+ IT Exp` returned `"ok": true` while the gate caps total years at 8. Read the first lines of the description yourself and skip (record `skipped` with the exact phrase) when a stated total requirement exceeds 8.
- Numeric per-technology year questions (`How many years ... with FastAPI?*`) have no truthful answer for frameworks: Max has Python 8 / Node 8 / TypeScript 5 / 8 total, never an invented framework tenure. Record `failed` naming the exact questions rather than typing a number.

## Skills and prompt drift
- The prompt names the `resume-tailor` skill, but it is **not** in the Hermes skills tree; the working copy is `~/.claude/skills/resume-tailor/SKILL.md`. Read that file when the tailor's output needs interpreting.
- The helper script is the authority: `~/.hermes/scripts/resume/tailor_resume.py --job /tmp/li-job-<id>.json` (add `url` to the fit json first). `skill_view('resume-tailor')` will fail on this host.
- Config caps (40 external / 40 Easy Apply) differ from older skill text (30/25); trust `linkedin_jobs_search_apply.py status` and `linkedin_jobs_search.json`.

## Pitfalls
- **`@refs` do not survive between `ab-lane` invocations.** A snapshot and the click that uses its ref must be one shell command, or the click fails with `Unknown ref: eN` even though the snapshot a moment earlier printed that exact ref. Since snapshot+parse+click in one command still loses the ref whenever the page re-renders, prefer: `eval` that tags the target with a stable id (`el.id='li-next'`), then `click '#li-next'` or `select '#li-x'`. Tag by exact `innerText` match; hashed class names (gvylw7...) are useless as selectors and `name="_r_8m_"`-style React ids do not resolve as `dialog[open] select[name=...]`.
- **Inside the native `dialog`, `click <sel>` can report "Element not found" for every CSS/XPath/`@ref` form** because the top-layer dialog's children report `offsetParent` null while `eval` sees them fine. Workaround that always works: read `getBoundingClientRect()` via `eval`, then `mouse move <cx> <cy>` + `mouse down` + `mouse up`. Long modals put footer buttons below the viewport (y>1500): scroll the dialog's own overflow container to the bottom first, then re-measure.
- **Hidden `input[type=file]` only exists after clicking "Upload resume".** Click it first (same mouse-coordinate path), then `upload "input[type=file]" <tailored pdf>` and confirm the job-slug filename shows `checked=true` before advancing.
- **Footer button order is Back then Next.** `click 'dialog[open] footer button'` hits **Back** and silently returns you to page 1. Always tag the button by its text (`Next`, `Review`, `Submit application`) instead of relying on position.
- Refs on a native `dialog[open]` reset on every modal step; re-tag each step.
- Easy Apply can use native `dialog[open]`, not `[role="dialog"]`; inspect both. LinkedIn may automatically change the URL to `/jobs/view/` when its approved modal opens; do not navigate there independently.
- Scoped agent-browser snapshots can duplicate descendants and expand long select options. Use shallow interactive snapshots, filter/dedupe their stdout, and read only the modal's relevant fields. If dialog scoping reports no accessibility node while a visible Discard button exists, recover its ref with a compact interactive-only snapshot and finish Dismiss → Discard.
- A trusted Apply/Easy Apply click can be a no-op without any auth/security warning. Refresh the reference and retry once, then record the exact UI failure; do not label it an auth failure. Inspect page targets for delayed external tabs.
- The pane probe's pay parser may mistake fund AUM (e.g. `$700M AUM`) for salary. Never report that as compensation; use the explicit compensation section and log the parser defect.
- The shared browser is shared: `--session` does not isolate tabs. Count targets first (`curl -s http://127.0.0.1:9334/json/list`), work in your own `jobs-search` tab, close it at the end.
- `record submitted` rejects without `--confirmed true` and an existing receipt path; a run that "submitted" without either is a phantom, not a win.
- Account-creation ATS (Workday, iCIMS, Taleo, SuccessFactors, Oracle, ADP, and careers portals such as apply.deloitte.com): Max approved account creation and Google sign-in. Follow the current generated prompt: prefer Google with the approved account, otherwise create the account with the approved email and the password from Doppler `api_keys/prd:MY_PW` loaded in-script (never printed, never on argv, never in the vault-empty excuse). Never expose passwords or codes in tools, logs, or argv. SMS/phone 2FA, ID upload, or unknown required questions remain manual blockers; never skip or card a job solely because an account password is required.
- Easy Apply cap (25) and external cap (30) are separate pools; report them separately so a cap never looks like a shortfall.
- Report shape: verified submits vs floor, per-job one-liners, skips, then cap/budget notes. State the shortfall explicitly; never round up.
