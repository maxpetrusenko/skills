# Editorial Strategy Stage — Frozen Artifacts (brief / stance / outline / decisions)

How to execute the Editorial Strategist stage of the source-of-truth pipeline:
select ONE reader job / mode / purpose / angle and freeze it before drafting.
This fills the gap between the research pack (lane manifests + claim-ledger.yaml)
and the draft. The user-owned `source-of-truth-editorial-strategist` skill defines
the role contract; this file records the working artifact formats and editorial
moves proven in runs (want-management 2026-08-14, hermes-analyst 2026-08-14).

## Execution sequence

1. Load the strategy role contract AND Max's writing contract (story-first
   opening, hook-only titles, no 'Direct answer:' blocks, no 'honest' framing,
   source decentering, exemplar architectures) before touching artifacts.
2. Read the full input package: `sources/source-001.md`,
   `research/lane{1,2,3}-manifest.md`, `research/claim-ledger.yaml`, `run.yaml`,
   `state.json`. The claim ledger's `usable_as` phrases and `risk` levels drive
   the stance calibration; the lane-3 challenge claims drive the argument shape.
3. Match format conventions from a PRIOR frozen run before writing anything:
   read an older completed run's `brief.yaml`, `editorial-stance.yaml`,
   `outline.yaml`, `artifacts/strategy-hashes.txt` (e.g.
   `articles/youtube-want-management-modern-life-iyuw2gmnvi/`). Format drift
   across runs costs the writer and reviewer time.
4. Decide one reader job, one primary mode (+ optional secondary with its exact
   permitted sections), one controlling purpose (one sentence), excluded scope,
   and the exemplar architecture.
5. Write the four artifacts (schemas below) plus the hash freeze.
6. Return the JSON summary contract to the orchestrator (below).

## Artifact schemas (field-for-field)

### brief.yaml
- `readerJob`: one specific reader with a felt problem and a decision they need
  to make; never a demographic bucket.
- `primaryMode` + `secondaryMode` + `secondaryModeFunction`: the secondary must
  serve the same reader job; name its exact sections (e.g. progressive_explanation
  restricted to the two mechanism sections).
- `controllingPurpose`: ONE sentence.
- `excludedScope`: list. Two good articles combined is still a failed brief
  (no tutorial, no source profile, no press release, no niche framing).
- `stance`: relationshipToReader, certainty (per-claim calibration), 
  technicalDensity, emotionalTemperature, voiceSignals.
- `angleSelection`: selected + rationale + rejected[] (each angle with reason).
- `exemplarArchitecture` / `exemplarUrl` / `exemplarLessons` (2 transferable) /
  `exemplarAntiCopy` (1 pattern that must NOT be copied).
- `titleDirection` + `titleCandidates`: 3-5 hook-only candidates, each with
  `title`, `subtitle`, `why`; one marked RECOMMENDED.

### editorial-stance.yaml
- `mode`, `reader`, `coreThesis`.
- `keyEvidence`: every entry tagged with claim-ledger ids and attribution
  (`[CLM-005 verified]`, `[CLM-013]`, `[CLM-010, vendor-contested]`).
- `calibrationRules`: how to handle every soft/contested/attributed claim.
- `limitsToShow` (what the article admits it cannot claim), `forbiddenMoves`
  (mirror Max's anti-abuse contract + the article-specific bans).

### outline.yaml
- `title` + `subtitle` (recommended hook-only title).
- `storyClock` / `argumentClock` / `tensionClock` / `midpointReversal` (the
  section where the reader realizes the problem is theirs).
- `section1..N`: `name`, `function` (what the reader learns + what NEW work the
  section does — cumulative, never a list of related facts), `claims` (ledger
  ids), `wordGuidance` (~150-300 words each; sum to the 1,500-1,900 target).
- `endingImage` (concrete image closing the loop to the opening, no aphorism),
  `readerPayoff`.

### strategy-decisions.md
- Decisions (reader job / mode / purpose / architecture), rejected-angles
  table (angle | rejected because), challenge-package shaping section (how the
  challenge claims shaped the stance), freeze note.

### Freeze
- `shasum -a 256 brief.yaml editorial-stance.yaml outline.yaml strategy-decisions.md > artifacts/strategy-hashes.txt`
- Any material change to mode, purpose, scope, or angle requires a new frozen
  hash set and invalidates downstream draft review.

## Proven editorial moves

- **Challenge package as load-bearing wall.** Challenge/context claims
  (orchestration costs, compounding errors, frontier failure rates, vendor
  caveats) are NOT a concession paragraph: they convert the source's optimism
  into a defensible conditional thesis. The article survives the challenge
  package; it does not collapse into it — and the debunk angle is rejected,
  not adopted.
- **Never adopt the source's superlative** (0xJeff's '10x'). Attribute it as
  the practitioner's firsthand impression or replace it with the concrete
  before/after (pipeline skipped tools -> delegated pipeline synthesized
  richer output). The concrete delta carries more weight than the number.
- **Attribute every benchmark to its publisher**; vendor benchmarks are
  contested and parity claims belong to their publishers. Present cost/failure
  arithmetic as arithmetic about any system (token multipliers, compounding
  percentages), then ground it in tool-specific community reports.
- **Architecture hybrid.** Pick one primary exemplar (knowledge test /
  documented case / object under pressure) but borrow structure from the
  others: e.g. knowledge-test spine (misconception reversal + human-scale
  numbers) + documented-case opening scene + object-under-pressure discipline
  in the challenge section. Reject an exemplar as PRIMARY when it would center
  the source person (decentering contract).
- **Source decentering:** one provenance mention in the opening, then the
  mechanism/idea is the protagonist; no recap phrasing as the engine.
- **Title:** hook only, never thesis; curiosity + personal relevance + paradox;
  no product names unless they earn the hook; literary line goes in the
  subtitle. Reader-addressed shapes ('Your Research Agent...') beat
  third-person ones.

## JSON return contract (to orchestrator)

`reader_job`, `mode`, `purpose`, `angle`, `recommended_title`,
`titleCandidates` (list), `literary_subtitle`,
`how_challenges_shaped_stance`.
