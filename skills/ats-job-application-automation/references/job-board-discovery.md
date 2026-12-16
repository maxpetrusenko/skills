# Job Board Discovery — a16z portfolio board + YC Work at a Startup (verified 2026-08-06)

How to find best-fit roles on the two big startup-job surfaces Max cares about, and how to record
applications in JobOps without duplicates.

## a16z portfolio jobs — jobs.a16z.com

- Powered by **Consider** (product.consider.com; "Powered by Consider" footer). Title filter bar at
  `/jobs`: search by title, filter roles/skills/location/company stage/industry/salary, remote options.
- Scale: 789 companies / 16,129 jobs (2026-08-06). Landing header: "789 companies. 16,129 jobs."
- Tabs: ALL PORTFOLIO JOBS / JOBS BY COMPANY / A16Z JOBS / A16Z TALENTPLACE (talentplace.a16z.com).
- Search tip: type in the "Search by title" box and press Enter; results show salary ranges, remote flag,
  posted date, and skill chips. `AI Engineer` search returned 79 jobs; `Forward Deployed` / `Agent` are
  good second searches.
- Underlying job URLs recorded by JobOps use `speedrun-talent-network.com/jobs/<role>-<org>-<jobId>`
  (the Consider board's canonical job slug domain). The "Apply" button routes to the company's own ATS
  (e.g. OpenRouter → jobs.ashbyhq.com/openrouter/...). Always follow through to the company ATS — the
  Consider page itself is discovery, not submission.
- a16z board roles seen as strong remote-US fits (2026-08-06): OpenRouter Applied AI Engineer ($215-280K),
  ClickUp Staff/Senior AI Engineer - Multi-Agent Frameworks ($250-300K), EigenLayer Senior Agentic AI
  Engineer ($187-253K, crypto). DC-area: Databricks Sr AI Engineer FDE Federal.

## Y Combinator — workatastartup.com

- Official YC job board: "Apply to top YC startup jobs with a single profile." WAS-side applications go
  through ONE candidate profile (signup required) — founders also reach out to you. Many listings link
  out to the company's own ATS instead.
- Search URL: `https://www.workatastartup.com/jobs?query=<q>&remote=true`. Company pages:
  `https://www.workatastartup.com/companies/<slug>` → "Jobs at <Company>" list → "View job".
- Curl is bot-blocked (0 bytes); use the browser.
- Tiny new batches (P26/W26/S26) often have NO careers page on their own site — the WAS listing is the
  only apply surface (e.g. AgentPhone's agentphone.ai has no /careers content). Before assuming a
  company has an ATS board, check `api.ashbyhq.com/posting-api/job-board/<slug>` and their site.
- Remote/US-friendly agent-infra fits seen (2026-08-06): AgentPhone (Founding Engineer), CharacterQuilt
  (MTS Agent Infrastructure & Reliability), Lab0 (AI FDE Founding Engineer), Locke (gov-AI MTS), Ardent
  (Founding Engineer - Infrastructure), Sitefire (Founding Product Engineer).

## Fit triage for Max (Fort Lauderdale, remote-only unless stated)

Match to shipped artifacts: Shipyard Agent (evals/verifier gates → agent harness roles), Deterministic
LLM Service (gateway/reliability → inference/platform roles), ICANotes EHR delivery (300+ servers,
100K events/day, HIPAA → forward-deployed/health), LegacyLens RAG (retrieval roles). Skip SF-hybrid /
DC-required unless Max opts in.

## Recording in JobOps — update, don't duplicate

- The daily scout often PRE-CREATES JobOps rows for boards it watches (e.g. `a16z-openrouter-applied-ai-engineer-407f71b5`,
  status `in_progress`, `job_url` = speedrun-talent-network.com slug).
- On submission: UPDATE that existing row instead of INSERTing a new one:
  `UPDATE jobs SET status='applied', applied_at=datetime('now'), pdf_path='<resume>', updated_at=datetime('now') WHERE id='<existing-id>';`
  (jobs table has a unique index on `(tenant_id, user_id, job_url)`; a fresh INSERT with a different
  job_url creates a visible duplicate.)
- Record file: `~/Desktop/Projects/job-applications/YYYY-MM-DD-company-role.md` (role, date, resume,
  proof: FormSubmitSuccess + Gmail message id, answer copy path).
- Brain page: `applications/warm-referrals/queue/<company>-<role>/applied-YYYY-MM-DD` via
  `gbrain put <slug> < file.md` (note: `write_through` may report `no_repo_configured` — the page still
  lands in the DB; verify with `gbrain get`).
