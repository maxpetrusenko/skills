# X-Article Pipeline Run Notes — 2026-08-14 (Hermes Analyst / @0xJeff)

Full source-of-truth pipeline run from an X long-form article. Slug:
`x-hermes-analyst-2066883577141428563` (source: x.com/0xJeff/status/2066883577141428563).

## What worked

1. Source capture: `bird read <status-id>` returns full X-article text + metrics.
   Saved to `sources/source-001.md` with author/date/metrics/notes header.
2. Three parallel research lanes (delegate_task batch, 3 leaf agents):
   - lane1 verification (official/primary + independent): 17 sources, 11 claims all verified
   - lane2 community (X/Reddit/LinkedIn/forums): 12 sources, 7 challenging
   - lane3 challenge/context (arXiv MAST, Zartis, TDS, DeepSearchQA, Anthropic, OpenRouter): 10 sources, 6 challenging
   - Total 37 unique inspected sources, comfortably over the 20 floor.
3. LinkedIn class minimum (2) was authwall-blocked in lane2 — existence+title
   verified via search, content unreadable. Recorded exception per the
   source-research gate: manifest records `linkedin_access_blocked`, state.json
   records the exception, pipeline proceeds. Do NOT silently substitute classes;
   record the exception and continue (Max's literal mode default).
4. Claim ledger with `usable_as` phrases per claim (15 claims) — this is the
   ONLY fact source for the writer; numbers must be written as the ledger says
   (e.g. "within about one percent of Fable 5 at roughly half the cost" not
   "beats"). Risk fields flag which claims need attribution (OpenRouter parity
   is vendor-contested; Fable-ban dates are medium risk).
5. Story-first drafting: open on the source's concrete scene (pipeline that
   skipped its tools), decenter the source entirely (one provenance sentence,
   no handle, no brand name, no "10x" claim as own). Knowledge-test architecture.
6. Review loop: adversarial v1 → revise/9 minors → writer v2 (all fixed) →
   adversarial v2 PASS + cross-model (file PASS but JSON HIGH thesis
   overconfidence) → writer v3 final hedge → lint pass 1682 words.
7. Images: baoyu-image-gen (gemini-3-pro-image-preview), 16:9, documentary
   editorial prompts with "no text" clause. Vision-verify EVERY image with
   vision_analyze + zoomed crops + macOS Vision OCR cross-check; the price-of-fix
   image failed first pass (readable "GAS METER" text + Cyrillic receipt words)
   and was regenerated with a stronger "absolutely no text, no letters, no
   numbers" prompt → passed.

## Doppler key for image generation

`baoyu-image-gen` requires GOOGLE_API_KEY or GEMINI_API_KEY in env. The
working key on Max's machine: `doppler secrets get MEDIUM_AUTOMATION_GOOGLE_AI_API_KEY
--plain -p api_keys -c dev`. Run image-gen with the key exported inline:
`export GOOGLE_API_KEY="$(doppler secrets get MEDIUM_AUTOMATION_GOOGLE_AI_API_KEY --plain -p api_keys -c dev)"`.
The plain `GOOGLE_API_KEY` / `GEMINI_API_KEY` secrets do NOT exist in the
api_keys project — the medium-automation-prefixed key is the one that works.

## Pitfalls hit

- `npx -y bun ... --provider google` without the key fails with
  "GOOGLE_API_KEY or GEMINI_API_KEY is required" — export before running; the
  failed background processes still notify on exit later (stale notifications),
  ignore them if the retry already produced the file.
- Vision-verification subagent found a pre-existing config issue
  (~/.hermes/config.yaml YAML parse error lines 365-377) — noted, not touched
  in that run; hermes CLI falls back to defaults when present.
- OpenAI key in medium-automation/.env was invalid (401) and Anthropic had no
  credit — Gemini was the only working vision provider that session.
