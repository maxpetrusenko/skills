---
name: resume-tailor
description: Tailor Max Petrusenko's resume to one job (company, role, description) from the newest master and get a validated PDF to upload. Use for any job application upload, "tailor resume", "resume for <company>", ATS apply lane, or when a resume upload is needed.
---

# Resume tailor

One validated, job-specific PDF per application, built from the frozen master (`master.json`, v17 of the builder at `~/Desktop/job-ops/resume/build_private_ai_systems_resume.py`). Reorder and re-emphasize only. Bullets, employers, titles, dates, degrees and metrics are copied verbatim; only the headline and summary are rewritten, then checked by a deterministic validator.

## Run (on mini; up to ~2 min, foreground)
```
PY=~/.hermes/scripts/resume/.venv/bin/python
T=~/.hermes/scripts/resume/tailor_resume.py
$PY $T --url <greenhouse or lever job url> --company "<Company>"     # fetches the JD from the ATS API
$PY $T --job /tmp/ats-<slug>-job.json                                  # {company, role, description, url}
```
Prints one JSON line: `status`, `upload_path`, `pages`, `omitted`, `ledger`, `diff_md`. Output goes to `~/.hermes/scripts/state/apply/uploads/tailored/<company>-<role>.{pdf,md,ledger.json}`.

## Status values (all are validated PDFs, upload `upload_path`)
- `tailored-llm`: model-chosen order + rewritten headline/summary (`claude -p` on subscription, else Hermes one-shot; never an API key; `--llm auto|claude|hermes|none`) passed the validator.
- `tailored-deterministic`: model draft failed twice or was unavailable; keyword reorder only, master headline/summary.
- `master-fallback`: plain render of the master.
Exit code 3 / status `error` (should not happen): upload `~/.hermes/scripts/state/apply/uploads/Max_Petrusenko_Resume.pdf` and note `resume_fallback` in the ledger row.

## Rules
- Never hand-edit a tailored PDF and never upload an unvalidated one. Never invent or add experience to make a job fit; if the JD needs something Max lacks, apply anyway with the honest resume or skip the job.
- Never claim: six-link RL (only one-link swing-up via evolutionary search), AV or perception validation, professional ROS or C++, Kubernetes, Kafka, Datadog, gRPC. The validator rejects these.
- The pendulum project (`extra.cartpole`) appears only for robotics/RL/simulation roles; the validator enforces the gate.
- Removal ledger: if a tailored resume omits a master bullet for length, it is listed in `<slug>.ledger.json` under `omitted_master_items`. Zero is normal. Nothing disappears silently; the validator fails if the ledger and the output disagree.
- The ATS shows the upload filename. If the form displays it, copy to `/tmp/ats-<slug>/Max_Petrusenko_Resume.pdf` and upload that copy.
- Add `resume` (status) and `resume_pdf` (path) to the applications ledger row.

## Maintenance
- Untailored fallback PDF: `deploy-mini.sh` re-renders the master (`tailor_resume.py --master-only`) into `uploads/master/` and copies it to `uploads/Max_Petrusenko_Resume.pdf` (old file kept as `.bak`). Run the deploy after every master change so fallbacks are never stale.
- `master.json` is the structured copy of the builder. After Max edits the builder: `python3 extract_master.py <builder.py> --check` (exit 1 = stale), then run it without `--check`, review the diff, commit, deploy (`job-ops/deploy-mini.sh`).
- Extras (existing public projects for relevant roles: six-pendulum-cartpole-rl, chinola-yolo-detector, RoboLucas PiCrawler) live in `master.json` under `extras`, each with a `gate` regex and a GBrain source.
- Tests: `python3 -m unittest job-ops/scripts/resume/test_resume_tailor.py` (needs reportlab).
- Source of facts: GBrain `max-private/career/resume-master-template-2026-10-08`.
