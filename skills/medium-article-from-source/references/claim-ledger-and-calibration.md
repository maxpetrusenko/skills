# Claim Ledger + Calibrated Phrasing (2026-08-14)

The lane-2 protocol produces per-claim verdicts. The claim-ledger step turns
those verdicts into a drafting contract so the article never restates a
speaker's exact figure as verified fact.

## Where it fits

Pipeline order: source capture -> parallel research lanes (each writes
`research/lane-N-*.md` with verdicts) -> **claim-ledger.yaml** -> strategy
(brief/stance/outline) -> article-vN.md -> no-ai-slop -> adversarial review ->
hosted preview.

## claim-ledger.yaml shape

```yaml
claims:
  - id: C001
    text: "Average American checks phone ~205 times per day"
    verdict: qualified
    note: "Widely cited 2024 figure, but methodological origin is a weak 2016 Asurion/BankMyCell survey; more rigorous data suggests 80-150 pickups/day."
    source: research/lane-2-stats-data-claims.md
    usable_as: "approx 200 times a day (popular figure), avoid hard precision"
```

The `usable_as` field is the drafting instruction: it tells the writer the
exact calibrated language allowed for that claim in the article. One claim
gets one usable phrasing, so the draft cannot silently restate the source's
number.

## Calibration examples that worked (Arthur Brooks / Modern Wisdom)

| Transcript claim | Verdict | usable_as used in article |
|---|---|---|
| 205 phone checks/day | qualified | "around two hundred times a day, a number that comes from survey research rather than a controlled study and that more careful recent measurements put lower, somewhere between eighty and one hundred fifty pickups a day" |
| Depression tripled / anxiety doubled since 2008 | qualified | "depression among young people has roughly doubled, and anxiety has followed the same curve" |
| 85% of porn consumed by men | qualified | "the large majority of pornography is consumed by men" |
| Meaninglessness = #1 predictor | qualified | "one of the strongest predictors of depression and anxiety" |
| 62% couples meet online | verified | "six in ten couples now meet online, a figure from a landmark 2019 study in PNAS" (with DOI link) |
| McGilchrist hemispheres = meaning/why | qualified | "The neuroscientist Iain McGilchrist reads this as two hemispheres asking different questions... a framing contested enough that it belongs in the category of useful lenses rather than settled fact" |

## Counter-thesis handling

The ledger also carries `counterThesis` entries (CT001-CT004) with a
`handling` instruction, e.g. "Do not claim screens directly cause misery;
frame as substitution of contact" (Orben & Przybylski), or "Do not promise
permanent happiness; frame as recovering contact" (hedonic adaptation). One
honest-limit paragraph in the article satisfies all of them at once.

## Pitfall from this session

Trying to "calibrate" by hand-editing the article after drafting (string
replacements, sentence merges) drifted the prose and nearly broke grammar
(duplicated sentences, broken clauses). Calibrate ONCE in the ledger before
drafting, then draft from the ledger. Use patch/write_file on the article
only for targeted reviewer findings, and re-run the metrics + re-hash after
every edit.

## Draft metrics that matched Max's "story in my voice"

- word count 1,500-1,900 (hard cap 2,000; review drafts can land at ~2,000)
- short sentences (<=8 words) under ~10% of body sentences
- zero runs of 3+ consecutive sentences at <=10 words
- zero em dashes
- hook-only title, no direct-answer block, no video-review framing as engine
