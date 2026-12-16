# Work at a Startup (YC job board) — apply flow (validated 2026-08-06)

## Board discovery
- a16z portfolio jobs: `https://jobs.a16z.com/jobs` — Consider-powered board (product.consider.com), ~789 companies / 16k jobs, tabs ALL PORTFOLIO JOBS / JOBS BY COMPANY / A16Z JOBS / A16Z TALENTPLACE. Search by title (e.g. "AI Engineer"), filter for Remote; salary + remote are visible in results. Job cards link to each company's own ATS — most resolve to Ashby (`jobs.ashbyhq.com/<org>`), which is automatable via the ashby recipe. Treat the a16z board as a DISCOVERY surface, not an ATS. JobOps rows for these roles use job_urls shaped like `https://speedrun-talent-network.com/jobs/<role>-<org>-<ashby-id>` (the Consider URL shape).
- YC board: `https://www.workatastartup.com/` — "Apply now" on any job routes to `account.ycombinator.com` SSO. There is NO public apply API; it is a web-form flow.

## YC login — email magic link (VALIDATED)
1. On the TARGET browser (mini for apply work): open the job's Apply URL, or directly
   `https://account.ycombinator.com/authenticate?continue=<urlencoded WAS application URL>`.
2. "Log in with email magic link" → submit `max.petrusenko@gmail.com` (or Username or email → Continue).
3. Email from `no-reply@ycombinator.com`, subject "Y Combinator Login", arrives in Gmail within ~30–60s and contains BOTH an `authenticate_token` link (continue param preserved) and a 6-digit code. Valid 10 minutes.
4. Read it with gws: `gws gmail users messages list --params '{"userId":"me","q":"ycombinator newer_than:30m"}'` then fetch the message body for the URL/code.
5. Open the token link ON THE TARGET BROWSER → lands on `/application/personal` (profile editor), logged in.

- NO password is involved. The account exists under max.petrusenko@gmail.com (Startup School profile pre-existing). Do NOT attempt signup: automated browsers get the generic "Validation required. Contact workatastartup@ycombinator.com" (YC bot protection) and the username "maxpetrusenko" is taken.

## Account-existence tells
- "If an account exists, we've sent a link." is anti-enumeration — it shows either way. Real tells: "That username is taken" at signup; old "Startup School Invite" emails from no-reply@ycombinator.com; or the startupschool.org profile page loading pre-filled (https://startupschool.org/users/edit_sign_up).

## WAS profile — 6 steps and what each asks (2026-08-06)
1. Personal Info: first/last, email, LinkedIn URL, phone country-code combobox (US/Canada (+1) is first option), phone number, job-seeking radio (actively looking / open / hide), YC affiliation (No affiliation).
2. Location: city search combobox (type "Fort Lauderdale" → pick "Fort Lauderdale, FL, USA"), "legally authorized to work in the US" (Yes), visa sponsorship (No), remote openness (I'm open to working remotely), willing to relocate (No).
3. Role: function radio = Engineering; engineering sub-roles MULTISELECT (choose up to 4; Max's fit: Backend, Machine learning, Full stack, Devops); GitHub URL; full-time student (No); job-type checkboxes (Full-time employee); experience years (7).
4. Experience: work-history entries (Employer, Title, Location, From month/year, "I currently work here", Summary) + education entries (School, Field, Degree, dates). Max's profile was already populated with Gauntlet/ICANotes/Beezwax/42 work entries plus education, with detailed summaries.
5. Skills. 6. Career. 7. Share.

## agent-browser (mini) quirks — applies run on MINI
- Max's routing preference (2026-08-06): application SUBMISSIONS run on mini (maxsmacmini) via the agent-browser CLI, not the local Mac browser or the remote browser.
- `ssh mini "export PATH=$HOME/.local/bin:$PATH; agent-browser ..."` — the binary is NOT on the default SSH PATH.
- Multi-select dropdowns (engineering sub-roles) CLOSE after each option click → click one option, re-open the combobox, click the next, repeat.
- An OPEN month/year dropdown blocks the Continue button (click lands on the overlay). Close the dropdown before clicking Continue.
- Refs invalidate after every interaction — re-snapshot before each click. `agent-browser find text 'Continue' click` works when refs are stale (but fails if a dropdown overlay is up).
- Resume: `scp /Users/maxpetrusenko/Desktop/max_petrusenko_private_ai_systems_resume.pdf mini:/tmp/` first; upload via the profile's "click here to upload a resume" path or the job form.
- KNOWN SNAG (unresolved 2026-08-06): Experience → Continue did not advance with no visible errors; suspected missing required Month/Year on the "42 Silicon Valley" education entry (its date dropdowns showed unselected). Before blaming the button, check required inputs:
  `document.querySelectorAll('input[required], select[required]')` and inspect empty values.
- Synthetic clicks on the WAS Continue button did NOT fire the React handler (no error, no network call, form complete) — if a real human click also fails, dig server-side; otherwise hand the click to Max in his LOCAL browser (see "Mini screen locked" below — mini's agent-browser is HEADLESS, so there is NO visible mini window to click). Don't loop the same automated click.
- Do not retry the magic-link login more than ~2× in a row (rate limiting / stale tokens).

## WEEKLY CAP — 5 applications (CRITICAL, verified 2026-08-06)

- WAS allows **5 applications per week** per account. The 6th POST `/apply` returns `{"success":false,"limit":true,"reason":"You've reached your limit of 5 applications per week."}` — the Send click LOOKS like it works (the request fires) but the button never flips to "Applied" and the modal stays open.
- Therefore: **capture the /apply response** (hook fetch in the page or watch the network) to distinguish success from limit/error, and **verify the job page flips "Apply" → "Applied"** after every send (reload if unsure).
- Plan the 5 highest-fit companies first; queue the rest for the weekly reset. Applied count resets weekly — track it (JobOps rows with source=`yc-was`).
- 2026-08-06 run: 5 applied (AgentPhone 98603, CharacterQuilt 100470, Ardent 102418, Locke 98294, Superset 91489); Sitefire 98761 queued; Lab0 102876 skipped (Bengaluru-only, $40–120K below Max's floor).

## Mini screen locked → user visibility routing (verified 2026-08-06)

- mini's screen can be LOCKED (Screen Sharing then shows "… – Locked"). The agent-browser automation STILL WORKS (browser runs in the console session; the lock only blocks visibility/input, not agent-browser over SSH) — so run apply automation on mini regardless of lock state.
- If the USER needs to click/see (e.g. a React button that ignores synthetic clicks), do NOT fight the lock — open the same page in the user's LOCAL browser (their Mac) with a fresh magic link. WAS profile data is server-side, so the page looks identical in any logged-in browser; a human click there works.
- Tell the user where the page is instead of assuming they can see mini's display.

## Proof
- Screenshot the in-app confirmation with `agent-browser screenshot <path>` on mini, then scp it back to `~/Desktop/Projects/job-applications/proofs/`.
