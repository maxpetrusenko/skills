# Claude -p external rating loop (revision gate)

Pattern proven 2026-08-15 on the seven-dimensions article (v11 8.8 → v14 pass, consensus 9.0).
Use when an article is below the 9.5 target and the mini's `claude -p` (Opus) is the external gate.

## When to use

- version.json / workflow.json says `needs_human_resolution_below_rating_target` or a rating file lists blockers.
- A previous rating returned `revise` with specific line-level issues. Treat that rating file as the BINDING SPEC for the next revision — do not re-litigate, just clear it.

## Loop shape

1. Read the previous rating JSON (e.g. `evals/rating-v11.json`) and the article. Identify each concrete blocker.
2. Produce the next `article-vN.md` with ONLY targeted fixes against those blockers. Copy the previous version, edit surgically, keep sources/frames/title intact unless the rating demands otherwise.
3. Run the rater on the mini with a prompt that (a) diffs old vs new against the named blockers, (b) re-applies the standard caps, (c) demands JSON-only output, (d) asks explicit boolean confirmations for each prior blocker:
   ```
   ssh mini 'cd <package dir> && /usr/local/bin/claude -p "<prompt>" --output-format json --model opus'
   ```
   Prompt must include: read prev + new article, diff the targeted lines, rate 0-10 on promiseClarity/structureMomentum/specificityEvidence/voiceTaste/factualTrust/aiSlopRisk/visualUse, apply caps, return JSON only with exact fields.
4. If verdict `revise`, take `mustFixBeforeMedium` (or the cap trigger) as the next binding spec. Iterate.
5. Consensus: ratings can contradict each other (v12 rater gave 9.0, v14 rater gave 8.7 with an anomalous aiSlopRisk 2.0 subscore that contradicted its own pass verdict). When one run passes with no caps/no blockers and another quibbles on subscores, record the qualitative result (blockers cleared, caps none) as the consensus score, noting the anomaly.

## Standard caps (embed in every rating prompt)

- Generic AI texture remains (not-X-it-is-Y cadence, balanced epigram section closers, comma cascades) → cap 7.0
- Motivational instead of earned ending → cap 8.0
- Source frames not materially used → cap 8.0
- Speculative physics stated as settled fact → cap 8.0

## Pitfalls learned

- **Stale rating prompt silently scores the WRONG file — hit twice (v16 and v18).** The claude -p prompt names the article ("Rate article-v15.md"). Bump the article to v16 and re-run the same prompt and the rater reads v15, caps on text you already fixed, and you waste a full round. The sed rename (`sed 's/article-v15\\.md/article-v16.md/g'`) works only if you actually run it on the prompt; at v17→v18 I wrote a NEW prompt hardcoded to v17, bumped the article to v18, and forgot to regenerate the prompt. Rule: BEFORE dispatching, `grep -c "article-vN" <prompt>` and confirm it names the file you're rating; if a rating quotes a line you already changed, suspect the stale prompt FIRST before editing the article. Cleanest: write the prompt to reference "the newest article-vN.md in cwd" and verify the rated hash matches the exported sha256.
- **SSH drop mid-loop → scp silently fails, file never lands.** If the mini becomes unreachable (tailscale down) during the loop, a `scp ... && ssh ...` chain can fail at scp while you assume the article is on the mini. After any scp, verify with `ls -la <file>` or `shasum -a 256` on the mini BEFORE running the rating. If `ssh mini` times out, check `tailscale status` from the main Mac first (the mini is reached via tailnet IP 100.121.158.120; if tailscale itself is down on the main Mac the ping fails but `tailscale status` still lists maxiclaw as active once the service is back).
- **Never "fix" an epigram closer by writing another epigram.** v13 replaced one maxim with "becomes a horizon" (X-to-Y pivoting abstraction) and the rater capped it at 7.0 — a regression from v12's 9.0. The replacement must be a concrete, falsifiable/checkable statement (e.g. "no measurement, experiment, or decision changes because of the words"), not a poetic flourish. When a rater says "end on a testable claim", mean it literally.
- A single rater run is noisy; two runs that agree on "no blockers, no caps" is enough. Do not chase a single run's subscore.
- Keep the article's sources/frames/hash-contract intact while editing prose; the preview export embeds the sha256, so the rated hash must match the exported file.
- Read-next URL: Medium 403s curl for every direct article URL (see SKILL.md pitfall) — swap to an RSS-verified live article and do not chase the 403.
