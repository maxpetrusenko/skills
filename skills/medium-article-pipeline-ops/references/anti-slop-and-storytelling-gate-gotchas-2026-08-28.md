# Anti-Slop + Storytelling + Structure gate gotchas (2026-08-28, not-ready-for-biocomputing)

The three executable gates are the enforcement trio. Run ALL THREE on the exact final article file
before export, and fix their SPECIFIC triggering forms — several trip on phrasing that looks clean.

Run:
```bash
python3 ~/.hermes/skills/content-publishing/medium-article-pipeline-ops/scripts/medium-structure-gate.py <article.md>
python3 ~/.hermes/skills/content-publishing/anti-slop-prose-check/scripts/anti_slop_check.py <article.md>
python3 /Users/maxpetrusenko/Desktop/Projects/skills/skills/medium-writing/scripts/storytelling_abuse_lint.py <article.md>
```
Expected clean output: structure `PASS` exit 0; anti-slop `"issues": []`; storytelling `"passed": true, "blockers": []`.

## anti_slop_check.py gotchas

- **`em_dashes` counts across the WHOLE file, including the `## Sources` list separators and link text.**
  `- [Cortical Labs](https://corticallabs.com/) — the company ...` and `[IEEE Spectrum — biological
  computer for sale](...)` each add an em dash, so a clean body can still report `em_dashes: 9` and
  an `issues: ["decorative_em_dash"]`. Contract is ZERO. Fix: separate Sources list items with a colon
  (`[Cortical Labs](url): the company ...`) and write link text without an em dash
  (`[IEEE Spectrum: biological computer for sale]`). Same for the hero alt/caption — `alt="Hero — a
  dish"` trips it; use `alt="Hero: a dish"`.
- **`source_framing_refs` / `interview_refs` regex matches the literal phrase `the source`.**
  "the developer behind the demo released the source" (meaning source CODE) trips source-artifact
  framing. Write "released the code." The no-source-framing rule greps the WHOLE file (body + subtitle
  + Sources), and the triggers are `the source` / `this source` / `this video` / `in the video` /
  `the interview` / `the presenter` / `the creator` / `the channel` / the channel's name. Decenter:
  the idea is the protagonist; provenance is an inline link only.
- **No-author-names rule (Max 2026-08-21)**: don't name the source channel/presenter/host/guest in
  body or Sources. Scientific/historical figures who are SUBJECTS of the narrative are the exception
  (Yamanaka, Solms, Owen, Chalmers, Kagan stay). Someone like a demo's code author is a borderline
  "guest" — drop the name from prose and keep the handle only in the URL
  (`the developer behind the demo [released the code](https://github.com/<handle>/...)`).
- Feed it the FINAL file; the report also carries `antithesis_beats` (cap 8) and `stacked_aphorisms`
  (cap 3). If it emits a `what changed` / changes output, write it to evals, never into the article.

## storytelling_abuse_lint.py gotchas

- **`GLUE_LIMIT = 2`** — the executable fails at >2 essay-glue pivots (`That is` / `This is` /
  `This is why` / `The point is` / `The real question` / `The real work` / `The real engine` /
  `The real primitive`), even though the medium-writing skill text says ">6". The executable is
  authoritative. "That is the trap." / "This is where the honest middle is ..." / "That is the hard
  problem" all count; rewrite to avoid the pivot.
- **`SHORT_SENTENCE_RATIO_LIMIT = 0.10`** — more than 10% of body sentences <= 8 words fails.
  Punched-up short lines ("The device is real." "The game is real." "That is the trap.") stack fast;
  this draft started at 0.234, and merging them into flowing sentences got it to 0.071. Merge, don't
  delete the content.
- **`NEGATION_PER_1000_LIMIT = 3` is a BLOCKER (>=3.00 fails); 2 is the diagnostic threshold.** Many
  negations are legitimate ("no test", "nothing detects"). The gate is cadence-based, not a raw quota,
  so reduce obviously avoidable ones ("did not care about winning" -> "cared little about winning")
  without distorting facts. Target getting 5-6/1000 or lower; it is a diagnostic, not a hard refuse
  unless the cadence is a repeated not-X-but-Y turn.
- It counts only BODY paragraphs (not headings, lists, images, blockquote), so `## Sources` and image
  alts don't inflate it.

## medium-structure-gate.py gotchas

- **The NEG_ANTITHESIS regex matches `not ... yet` anywhere.** A heading like "The rules are not there
  yet" scores a corrective-negation/antithesis hit. Reword to avoid the "not ... yet/because" adjacency
  ("Where the rules trail the science").
- **A PASS with NO version.json is LENIENT, not gate-ready.** `read_version_json()` returns `{}` when
  version.json is absent, so the hero-overlay check (rule 3) is skipped and a video-source article is
  treated as non-video (real-frame requirement not enforced). A genuinely ready video-source package
  declares `"youtubeId"` + `"heroOverlay": {"asset", "text", "position": "center"}` in version.json
  AND provides the composited overlay file (filename contains `overlay`) referenced by the article hero.
- **Read-next liveness: Medium URLs return 403 to curl.** Verify the read-next link with `web_extract`
  (returns content if live) or via the Medium RSS — never rely on a curl 200. A 403 to curl is not a
  dead link.
- Title/subtitle discipline is enforced (no explanatory connective, no frame-opener, no trailing `!`,
  no trailing parenthetical, no source tag; the italic subtitle must avoid an em-dash, the 'honest'/
  named-feeling frame, and a summary verb like "is about/explains/teaches/how to understand").

## Adversarial review fan-out (read-only reviewers) — pre-empt the recurring flags

3 independent reviewers (factual/trust, structure/reader-path, voice/anti-slop) catch what the
scripts miss. Items they flag most often, and the phrasing that survives:
- **Demo config vs product spec counts.** Label the demo's number explicitly (CL-1 Doom demo used
  ~200,000 neurons) and reconcile it with the platform spec (IEEE Spectrum pegs CL-1 at ~800,000/unit)
  so the two don't read as a contradiction.
- **Hedge "reported" claims.** "within a week the cells learned" -> "reportedly within about a week".
  "almost all the intelligence is on the chip" (interpretive) -> "the perception and the learning rule
  live on the silicon while the cells supply the live substrate that rule acts on" (architectural).
- **Attribute inferences.** "meaning she was awake and aware" -> "the research team concluded she was
  awake and aware". Add an evidence-vs-experience boundary so a learning demo isn't read as a
  consciousness claim ("Learning to keep a ball in play shows the cells reduce surprise; whether the
  reduction is felt is the unknown").
- **Qualify governance summaries.** "nothing that holistically addresses neural organoids" ->
  "few mechanisms that holistically address neural organoids".
- **Reframe vendor claims as marketing estimates.** A "million-fold energy advantage" -> "a marketing
  estimate, a wattage comparison rather than a measurement on the same workload".
- Keep the bounded revision contract: one pass addressing all legit findings, re-run ALL THREE gates,
  recompute the hash, and record the new hash in version.json (a passing review is bound to a hash;
  any content edit invalidates it).
