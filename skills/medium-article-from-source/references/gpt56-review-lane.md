# GPT-5.6 High-Reasoning Review Lane (Max's primary editorial reviewer)

Established 2026-08-16. Max explicitly requested this reviewer: "who is reviewer? id like gpt5.6 sol high. in the same way i rated articles before. give me articles + links + rating. ill review again."

## When to run

Run this lane for ANY article before presenting links + ratings to Max, in ADDITION to the mini Opus gate. Opus is the craft gate; GPT-5.6 high is the editorial/evidence gate Max actually reads.

## Calibration (critical)

GPT-5.6 grades materially HARDER than Opus on the same set. Measured 2026-08-16 across 9 articles:
- Opus ratings: 8.5-9.6 (mostly pass, clickability high)
- GPT-5.6 ratings: 6.4-8.2, ALL verdict=revise
- Pattern: hooks/structure/endings score 8.5-9.5; evidenceDiscipline and scientificRestraint score 3.5-6.5

Treat its evidence flags as binding must-fixes, not noise. Its flags were all real and confirmed:
- Iran: "killed hundreds of lawmakers" (1908 Majlis) wrong; Mosaddegh "life under house arrest" wrong (3 years prison)
- Sam Altman: "board authority massively weakened" contradicted by OpenAI's Oct-2025 structure (Foundation still appoints board); SSC "halt" vs documented "delay"
- Gaming: DRAM/HBM/NAND conflation; video-creator claims taken as fact; correlation-as-causation
- Tap Water: unattributed $200 purchase/experts; "same water in most bottles" unsourced
- Phone Dreams: dream-gap as proof not hypothesis; pop-neuroscience (dopamine/red-badge/typing-dots)
- Lorem Ipsum: title overstates page 36; "English-looking" imprecise
- Think Clearly: Cynefin attribution; Tylenol sequence; cobra-effect history

## Command (direct API — do NOT use codex CLI)

Codex is NOT the path:
- codex on the main Mac: dyld error, node linked against missing icu4c (`/usr/local/opt/icu4c/lib/libicui18n.73.dylib`)
- codex on the mini: `codex exec` exists but auth is dead ("refresh token was already used", 401 on wss://chatgpt.com/backend-api/codex/responses)

Working path — OpenAI Responses API with the Doppler key:

```bash
KEY=$(doppler secrets get OPENAI_API_KEY --plain -p api_keys -c dev)
curl -s https://api.openai.com/v1/responses \
  -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
  -d '{"model":"gpt-5.6","reasoning":{"effort":"high"},"input":"<prompt>","max_output_tokens":6000}'
```

Result JSON: read `output[].content[].text` (array of content blocks; concatenate).

## Scorecard JSON shape (return this from the prompt)

```json
{"overallRating":0,"verdict":"pass|revise|fail","titleClickability":0,"subtitleClickability":0,"titleSpoilsTwist":false,"scores":{"title":0,"subtitle":0,"hook":0,"coreIdea":0,"structure":0,"prose":0,"originalSynthesis":0,"evidenceDiscipline":0,"shareability":0,"ending":0},"bestStrengths":[],"remainingIssues":[],"mustFixBeforeMedium":[],"titleCandidates":[],"whatMakes10":""}
```

For science-heavy articles use `scientificRestraint` instead of `shareability` in the scores map (the 2026-08-16 Not Possible pass used evidenceDiscipline + scientificRestraint + hook + coreIdea + structure + prose + shareability + ending).

## Key checks the lane performs

1. **titleSpoilsTwist** — Max: "make sure titles dont give out the story." Titles that reveal the mechanism/twist get flagged. Examples: Tap Water old title "You're Paying 2,000x More for Water You Already Have" spoiled the tap-water twist (GPT rated 6.5, spoilsTwist true); "Why Are You Paying 2,000x More for This?" fixed it (9.5, false).
2. **evidenceDiscipline** — unresolved litigation must say alleges/according to the complaint/California says. Amazon went 5.8 → 8.7 on this fix alone.
3. **scientificRestraint** — no fake precision, no overclaims ("a grain of dust strikes with the force of a grenade", "the not knowing is the drug", "red dwarf planets are deadly").
4. **Concrete factual errors** — verify each flagged claim against primary sources; they are binding.

## Prompt structure

Rate per Max's standards (his best ~9.3-9.6: 'The Body Knows' ~9.3, 'You Can Be Completely Right' ~9.5). Be honest/strict, flag overclaiming, do not inflate. Reference the article title + full body (truncate to ~22k chars for the API). Return ONLY the JSON.

## Pitfall: python .format() vs JSON braces

`"{}".format()` on a prompt that EMBEDS the JSON return schema throws `KeyError: '"overallRating"'` (the JSON braces are parsed as format fields). Fix: use `.replace("{title}", title).replace("{body}", body)` for placeholders, never `.format()`.

## Full runnable pattern

2026-08-16 script: `/tmp/gpt56-review-all.py` — fetches article-vN.md from each mini package via `ssh mini 'cat ...'`, builds the scorecard prompt, calls the API, saves per-article JSON to /tmp/gpt56-reviews/<slug>.json, prints a sorted summary table. Reproduce from this reference for future review rounds.
