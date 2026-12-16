# Evaluating a third-party SEO/growth claim

## Trigger

Max pastes an SEO/growth thread (usually X), or a tactic he read about, and asks some
version of "does this work for our context?" / "let me know if this works."

He is asking for a judgement on HIS properties, not a summary of the post. He wants a
grounded verdict, pushback where warranted, and the thing that is actually worth doing.

## Procedure

1. **Read the source properly before judging it.** For an X link that is
   `bird thread '<url>' --plain` (see `x-social-media-ops`). Never evaluate a claim from
   a paraphrase of it, and never report back before the full thread is read.
2. **Establish whether a METHOD exists at all.** A large share of these posts are
   results-flexes: a dashboard screenshot plus a promise. Check the post text against its
   own `display_text_range` to see whether it was truncated, then actually look at the
   attached media. If the video is 20 seconds of the Search Console Performance report with
   an arrow drawn on it, the "how" is not in the post — it is a funnel to a paid product.
   Say that plainly rather than reverse-engineering a method that was never stated. Download
   and frame-sample the video (`ffmpeg -i v.mp4 -vf fps=1 frames/f%02d.png`) before claiming
   a technique was described; a flex video and a walkthrough look identical from the caption.
3. **Sanity-check the headline metric against its companion metrics** (see next section).
4. **Separate the true parts from the load-bearing false part**, and name the false one
   explicitly. Naming it is the value; most of these threads are 80% real technique wrapped
   around one false premise that makes the technique look bigger than it is.
5. **Decide applicability by STAGE, not by taste** — does the property have the
   precondition the tactic requires?
6. **Name what is true and doable regardless**, and offer to do it.

## The branded-impression tell (CTR arithmetic)

A CTR figure is meaningless without average position and impression volume. Always
reconstruct all three.

- Verify `clicks / impressions = stated CTR`. If it does not, the framing is wrong.
- Rough CTR by position: #1 ~25-30%, #2 ~15%, #3 ~10%, #6 ~4%, #8 ~2.5%.
- So a high CTR at a mediocre average position is not skill. ~30% CTR at average position
  ~6.8 cannot happen on a broad query set; it means most impressions are
  **branded/navigational**, where the searcher already wants that site and CTR approaches
  100%. The metric is real and it is not evidence of a repeatable tactic.
- Cross-check volume: impressions over the period → per day. A few hundred per day is a
  small, narrow query footprint — i.e. a branded profile, not a content engine.
- Always restate the absolute: a spectacular CTR on a small base is a small number of
  visits. High CTR is not traffic; impressions are the multiplicand.

## Claims that are false no matter who says them

- **"More clicks than the higher-ranked results makes Google move you up."** CTR is not a
  ranking factor; Google has stated this directly and repeatedly, most explicitly via Danny
  Sullivan. A tactic sold on this premise buys the trust cost of clickbait titles and
  nothing else. This is usually the load-bearing claim in the thread — kill it first.
- **"Up to N%" uplift figures** in a funnel post are unverifiable marketing. The underlying
  effect is real but modest and entirely query-dependent.
- **You do not fully control the SERP title.** Google rewrites title links frequently, and
  hype-y bracketed strings are precisely the pattern those systems replace. A click recorded
  in Search Console does not tell you your title was even used, so title changes cannot be
  attributed cleanly from GSC alone.
- Treat any post's closing pitch (a paid database, a consultation) as the reason the thread
  exists. That is not disqualifying — but it is why the framing is inflated.

## The stage test before recommending anything

CTR/title tactics are **stage two**. They require (a) an existing impression base and
(b) pages already sitting at positions ~3-7. A freshly launched domain has neither, so the
thread's own step "find pages ranking 3 to 7" has an **empty result set** and the tactic
changes literally nothing. Say so instead of producing a plan that cannot execute.

Prerequisite for both properties: Search Console verified and the query export readable.
Without that, "we should improve CTR" is unfalsifiable and the useful question — which
queries do we get impressions for, and at what position — cannot be answered.

## Title-level checks worth doing anyway

- **Length.** Flag titles that will truncate on desktop (~580px; use
  `scripts/title-length-audit.py`). This is a real defect independent of any CTR theory —
  fix it without ceremony.
- **Brackets and parentheticals are legitimate** and are an old, real pattern. The constraint
  is that **every bracket must be TRUE and checkable**. `(Verified Listings)` only where the
  listings are actually verified and dated; `(Beginners Welcome)` only where the page says so.
  Reject `(100% Free)` whenever the property does not control the price, and reject `[Hack]` /
  `[Secret]` framing anywhere.
- **Never put a marketing bracket on a safety/consent page.** Trust surfaces are not CTR
  surfaces, and the register is wrong on a property whose whole value is candour.

## Fit by property type

- **Local community/resource site with thin competition** — a reasonable fit, but treat any
  early high CTR as a small-number artifact rather than a win. Chase the handful of local
  queries properly (dated `Event`/`Course` schema, IndexNow, local entity signals) rather
  than the ratio.
- **Intimate/wellness service site** — poor fit. Hype-bracket register is wrong for the
  category, and the conversion is a booked conversation, not a click. Also check whether the
  tactic increases *indexable surface*: where a brand carries a no-trace constraint, surface
  growth is a decision about that constraint, not an SEO call. Never quietly expand such a
  footprint because a thread promised a number.
