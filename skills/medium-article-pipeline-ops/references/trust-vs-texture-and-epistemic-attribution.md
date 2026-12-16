# Trust vs. Texture in Sourced Medium Articles (2026-08-22, government-scam v15→v17)

## The class problem
When a source-based article is rewritten to be *interesting* (story-first, concrete transcript scenes), it gets far more memorable but the honest adversarial rating drops, because the vivid specifics are single-source. The conservative abstraction scores higher on trust (well-cited spine) but reads flat. The two are in tension by design. "Make it read like the transcript" and "make the trust rater happy" pull against each other; Max resolves it by keeping the texture and making the epistemic status visible.

## The observed arc (government-scam / Modern Wisdom #1004 — Sam Corcos on DOGE/IRS)
- Conservative draft: **9.2/10**. Cites the GAO/TaxNotes spine, talks *about* the interview, abstract open.
- Vivid rewrite (v15): **7.2/10** (writing 7.8, trust 6.8). Opens on a fax scene; carries the fax figures, $2M→$100M pilot-pricing, 8(a) graft, 60 non-communicating systems — all pulled from one interview.
- Narrow trust-fix pass (v16: corrected 1880→1883, inline attribution, role-described source): **7.7/10**.
- Max's read on v16: "traded trust score for texture"; he would have given it **8.8–9.0 editorially**. He declined naming the source to game the score, and declined reverting.

## The three rater blockers (archetypes that recur)
1. **Single-source dependency** — the vivid figures rest on one interview; the external citations corroborate the spine, not the specifics. Inherent to the "interesting like the transcript" ask.
2. **Unnamed-source verifiability** — withholding a real person's name who makes $30–80B graft claims costs trust. Clashes with the no-author-name rule for guests.
3. **"Sounds settled when it isn't"** — declarative framing of interview-only figures. This is the one that is genuinely fixable, and the one Max endorsed fixing.

## The fix Max endorsed: make epistemic status visible, do not game the score
Keep the vivid version. Do NOT name the source to satisfy the rater, and do NOT revert. For each explosive claim, make clear whether it is:
    independently corroborated  |  firsthand account  |  secondhand allegation

Patterns that work (verbatim from the pass, all still vivid):
- "In the interview, the Treasury executive says the agency takes in about sixty million faxes a year across roughly fifty thousand active fax lines."
- "He says he counted at least sixty systems in one compliance facility that did not communicate with one another."
- "He described one vendor that took the government for a ride on cost, and a contract that went from about two million dollars a year to about a hundred million dollars a year at renewal, all under a label of pilot pricing."
- "The interview also describes abuse around contracting pathways, including the SBA's 8(a) program and other nonstandard procurement routes. Those programs have legitimate policy purposes, and skipping open competition by itself is evidence of a fast lane, not proof of fraud. He says one person investigating procurement abuse estimated losses as high as eighty billion dollars a year, while his own estimate ran closer to thirty billion. Those figures are source claims, not independently established totals."
- "A 2025 Tax Notes report, citing Treasury officials, described the modernization effort as roughly fifteen billion dollars over budget and decades behind schedule." (avoids false convergence — do not make two sources appear to agree when one is citing the other)
- Replace the editorial-process leak: "That pattern comes from the interview rather than an independent audit, so it should be treated as an allegation rather than a settled finding." (NOT "He flagged that as a claim from the interview...")

## Provenance without breaking the no-name voice
Name the source once in Sources for provenance ("Sam Corcos interview: Inside DOGE, The IRS & How to Scam the US Government (Modern Wisdom #1004)") and keep the body anonymous. Reads as provenance, not authorship. (This is a per-piece editorial grant from Max, not a license to name guests in the body.)

## The pipeline consequence
Any content touch after the last rating invalidates the rated-hash == exported-hash contract. Re-run the structure gate + craft-gate lint + anti-slop on the exact final file, re-hash, re-rate honestly (Opus), then export/deploy. The `## Sources` heading is NO LONGER required (2026-09-04): the structure gate now anchors on `## About the author` directly, and sources are inline hyperlinks — no `## Sources` section.

## Balance thresholds
Keep sentences ~12–25 words and ≤3 commas — the craft-gate lint flags both a >10% short-sentence ratio and 4+-comma cascades, and over-merging to hide short sentences just swaps one tell for the other. Allow only a couple of earned short punches.
