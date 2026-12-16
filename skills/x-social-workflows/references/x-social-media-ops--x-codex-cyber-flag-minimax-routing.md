# X Cron Provider Safety and MiniMax Routing

Session lesson from 2026-05-02: recurring X browser/outreach jobs can trip OpenAI Codex `cyber_policy`/"possible cybersecurity risk" false positives even when the task is social posting, not cyber work.

## Observed failure mode

- Job: `x-lets-connect-browser-hourly-work-hours` / `66246e4c03ad` on mini/maxiclaw.
- Provider/model in flagged runs: `openai-codex` / `gpt-5.5`.
- 2026-04-30 run completed 6 browser replies/follows, then final summarization was blocked. The job looked failed despite successful actions because final LLM response was treated as the user-visible proof.
- 2026-05-02 run executed partially: gstack/X Search/Latest inspection, DOM extraction, bird help/check, scrolling, and `x_reply_preflight allowed=true`; it did **not** reach `x_post_guard`, browser submit, bird follow, verification, or continuity logging.
- Request payloads were large (`~49k` and `~75k` tokens) and included high-agency browser/social automation terms: X/Twitter, follow, reply, Search/Latest, DOM, browser, gstack, script, cron, bird, preflight/post_guard.

## What likely changed

The strongest explanation is provider-side classifier tightening in Codex/gpt-5.5 around late April 2026, not an X-side breakage. Public reports around the same window describe false positives on normal docs/devops/Docker/date-command work and `Trusted Access for Cyber` prompts.

Useful public sources to re-check:

- `https://developers.openai.com/codex/concepts/cyber-safety`
- `https://github.com/openai/codex/issues/19403`
- `https://github.com/openai/codex/issues/19738`
- `https://github.com/openai/codex/issues/19313`
- `https://github.com/openai/codex/issues/19601`
- `https://github.com/openai/codex/issues/20497`
- `https://github.com/UKGovernmentBEIS/inspect_ai/pull/3607`

## Verified MiniMax escape hatch

On mini/maxiclaw during the session:

- `MINIMAX_API_KEY` existed in `~/.hermes/.env` and looked usable without printing the secret.
- Hermes supported `--provider minimax`.
- Smoke test succeeded:

```bash
hermes chat -q 'Reply with exactly OK_MINIMAX' --provider minimax -m MiniMax-M2.7 -Q
```

Expected output included `OK_MINIMAX`.

## Recommended X cron architecture

1. Do not route long X browser/outreach transcripts through `openai-codex/gpt-5.5` by default.
2. Prefer explicit provider/model on the X cron job, e.g. `provider=minimax`, `model=MiniMax-M2.7`, after smoke-testing the exact host.
3. Keep cron prompts no-skill and compact. Avoid injecting long reference files or old browser/tool histories.
4. Split deterministic execution from LLM reasoning:
   - scripts handle Search/Latest, freshness, duplicate checks, browser submit, follow, verification, and continuity rows;
   - LLM only drafts from tiny per-target context.
5. Write local run-result JSON/MD during execution. Treat those files and continuity rows as the source of truth; cron delivery/final LLM summarization can fail after successful writes.
6. For public posting/following jobs, do not run the job as a verification step unless Max explicitly asks. Verify routing by inspecting `jobs.json` and running a tiny model smoke test instead.

## Safe reroute checklist

- Inspect `~/.hermes/cron/jobs.json` for the job record. Cron records may use `id`, not `job_id`.
- Back up `jobs.json` before editing.
- Patch only the intended job (`66246e4c03ad`).
- Set explicit provider/model to a smoke-tested non-Codex provider.
- Preserve `skills: []` and compact prompt.
- Do not print secrets.
- Do not resume/pause/remove the job unless required to prevent an accidental run during edit; restore prior state if changed.
- Do not run the X job just to test config, because it may post publicly.
- Verify by re-reading the job record and running a tiny model-only smoke test.

## Trusted Access note

Trusted Access for Cyber may be worth applying for if Max wants to keep using Codex/gpt-5.5 for devops, infra, browser automation, and security-adjacent agent work. It is not a replacement for the architecture above and public reports suggest it is not a guaranteed cure for all false positives.
