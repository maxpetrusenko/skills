---
name: research-lane-execution
description: Use when running a research lane with classified sources.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [research, lanes, delegation, article-source-research, manifests, web-search]
    related_skills: [multi-lane-research-orchestration, web-search-stack, research-source-operations]
---

# Research Lane Execution

## When to Use

A delegated lane brief that looks like: "Run LANE N (<role>) of article source research. Inspect at least K unique external sources about <topic> + challenges. Produce a structured manifest. Write files to disk. Respond with a JSON summary." — with an output contract (JSON Schema) and explicit output file paths.

This is the WORKER side of multi-lane research. The parent/controller side (lane briefs, observer sidecar, source review) is `multi-lane-research-orchestration`; the search/extract mechanics are `web-search-stack`. This skill is the execution recipe: brief parsing → parallel search → full-page extraction → claim verification → classification → manifest/notes files → schema-validated JSON.

## Recipe (proven end to end 2026-08-14, article challenge/context lane)

1. **Parse the brief into hard numbers first**: min unique sources, required topic categories, min challenge sources, exact output paths, JSON contract fields. These drive the search plan and the final counts.
2. **Confirm/create the output directory** (check the research/ dir with `search_files (target='files')`; `mkdir -p` if missing) BEFORE researching. Files are the deliverable, not the JSON.
3. **Batch searches in parallel** — one terminal call per topic area via `search.sh` (Brave, DDG fallback). 4-way parallel is fine for direct-HTTP lanes. Shortlist 2-3 candidates per category from titles + snippets.
4. **Open pages, don't trust snippets.** `extract.sh '{"urls": [...]}'` → JSON with `raw_content`. Save each page's raw to `/tmp/laneN/raw_<md5-of-url>.md` (hash names = re-greppable without re-extracting). Sanity check `len(raw_content)` > ~5k chars; escalate to `stealthy-fetch` or swap URL on short results. PDFs fail scrapling — use the arXiv abs page for abstracts; PDF-snippet numbers flagged "PDF/vendor-reported" in the manifest.
5. **Pull exact claims with context windows, not eyeballing**: python heredoc (`python3 << 'PYEOF'`), `re.search(kw, raw, re.I)` then print `raw[max(0,start-400):end+400]` per keyword. Produces quotable sentences verified in body text.
6. **Classify every source**: CHALLENGE / SUPPORT / SUPPORT-WITH-CAVEATS / COMPLICATES / CONTEXT. "Challenging" = counter-evidence or arithmetic against the thesis (cost blowup, error compounding, benchmark degradation, access risk), not neutral background. Tag vendor/blog marketing numbers as vendor-reported.
7. **Write deliverable files BEFORE the final summary** (context-cap survival — the summary is what gets lost):
   - `laneN-manifest.md` — source table: URL | title | publisher | date | what it establishes | classification; then classification summary + top-N challenge package.
   - `laneN-notes.md` — per-source notes with exact quotes + synthesis: what the article must concede (honesty framing) + leverage points that support the thesis while staying honest.
8. **Return ONLY the schema-validated JSON**, no prose wrapper. Counts must match the manifest (sources_inspected = rows, challenging_count = CHALLENGE-classified rows). `blockers` = real failures encountered (none → `[]`).

## Claim-ledger lane (one supplied source instead of a topic survey)

A different lane shape: the brief hands you ONE source (a video, article, or paper) and
asks what in it is actually true. The deliverable is not a manifest of sources, it is a
verification table another writer will build an article on.

1. **One row per claim**, with: claim | source URL | source type (primary / reputable
   secondary / tabloid or aggregator) | confidence (`verified` = 2+ independent reputable
   sources or 1 primary; `likely` = 1 reputable source or strong inference; `disputed` =
   sources conflict; `unverified` = none found) | the exact quote or a note on what
   settles it. Publish the legend in the file so the confidence labels cannot be
   re-read loosely.
2. **Record the source's own metadata** (exact title, channel or outlet, upload or
   publication date, duration) from the watch page or oEmbed, not from the retelling.
   The article needs it to attribute the source as opinion rather than as a source of
   record.
3. **Add a dedicated "where the supplied source is wrong or overstates" section.** This
   is the highest-value output of the lane: it turns the article from a retelling into a
   correction, which is what makes the piece worth publishing at all. Table the video's
   claim beside the sourced reality and a verdict (error / opinion presented as fact /
   unverified quotation / omission).
4. **List what the source omits**, not just what it gets wrong. Omissions are where the
   article finds its own material, and they are cheap to miss because nothing in the
   transcript flags them.
5. **Mark unverified items as open questions and name what would settle each one** — a
   specific book and its archive item, an institutional record, a named archive. That
   list becomes the article's honest-limits section instead of an unexplained gap.
6. **Never carry a quotation that exists only in the supplied retelling.** Auto-captions
   and secondary write-ups garble names and can invent phrasing; a quote needs the
   primary text or it gets paraphrased with attribution, or dropped.
7. **Hold the boundaries of your own evidence**: when the lane's sources stop, say so
   in the file. A future writer cannot tell an unsourced gap from an uninteresting one.

## Worked example + knowledge bank

`references/agent-orchestration-challenges-source-bank.md` — the full lane-3 output for a Hermes Agent review article (10 sources: MAST, DeepSearchQA, OpenRouter Fusion, Fable 5 ban, etc.) as a condensed knowledge bank. Reusable directly for any agent-orchestration topic; doubles as a format example for laneN-manifest/notes files.

## Pitfalls

1. Pipes into `python3` trip the terminal security scanner but auto-approve — cosmetic; don't restructure commands to dodge it.
2. Boilerplate-heavy pages (PRNewswire, vendor blogs) bury substance 2-3k chars in — anchor-grep (`raw.find('SINGAPORE')`) past nav chrome, don't read linearly.
3. Verify claim arithmetic in text (e.g. 0.95^20 = 35.8% success → "fails nearly two-thirds") before putting numbers in the manifest — the article will quote them.
4. User-owned umbrella skills refuse curator writes — host lane recipes in curator-managed skills; if the natural umbrella refuses, create a worker-side skill like this one and note the relationship.
5. Strong challenge sourcing needs deliberate query design: don't search "what's good about X" — search "X failures", "X limits", "benchmark degradation", "cost" per category the brief names.

## Verification checklist

- [ ] Brief numbers parsed (min sources, min challenges, categories, paths, JSON contract).
- [ ] Output dir exists.
- [ ] Every source opened (raw_content saved), claims verified in body text not snippets.
- [ ] ≥ required challenge sources classified CHALLENGE.
- [ ] Both files written before final summary.
- [ ] Final JSON counts match the manifest rows.
