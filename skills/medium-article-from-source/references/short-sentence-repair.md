# Short-Sentence Repair Reference

## Lint gate

Run the storytelling abuse lint after every article edit:

```bash
python3 /Users/maxsmacmini/Desktop/Projects/skills/skills/medium-writing/scripts/storytelling_abuse_lint.py <article-path>
```

**Passing thresholds:**
- `shortSentenceRatio` < 0.10 (10%)
- `shortSentenceRuns` = 0 (no 2+ adjacent short sentences)
- `shortSentences` = 0 (ideally — any short sentence is a repair target)

## What counts as a short sentence

Fewer than 10 words. The linter counts words by splitting on whitespace after stripping markdown syntax.

## Repair patterns

### 1. Orphaned fragment sentence
**Pattern:** A proper noun or name sits alone as a sentence (often after a period following a long sentence).
**Example:** `Health Secretary Robert Kennedy Jr.` — 5 words, orphaned fragment.
**Fix:** Merge into the preceding or following sentence as an appositive or subordinate clause.
```
# Before
Matt Zorn helped draft the order. Health Secretary Robert Kennedy Jr. was shown saying...

# After
Matt Zorn helped draft the order. The report also showed Health Secretary Robert Kennedy Jr. saying...
```

### 2. Two-sentence run (short + short)
**Pattern:** Two adjacent sentences, each under 10 words, separated by a period.
**Example:** `One man says he is back in life again.` / `Another describes it as a rebirth of sorts.`
**Fix:** Join into one compound sentence with a comma or conjunction.
```
# Before
One man says he is back in life again. Another describes it as a rebirth of sorts.

# After
One man says he is back in life again, another describes it as a rebirth of sorts.
```

### 3. Three-sentence testimonial run
**Pattern:** Three adjacent one-liner testimonial fragments.
**Fix:** Merge into a flowing list sentence using commas and "and".
```
# Before
One man says he is back in life again. Another describes it as a rebirth of sorts. A third says he feels incredible, not on the medicine, just back.

# After
One man says he is back in life again, another describes it as a rebirth of sorts, and a third says he feels incredible, not on the medicine, just back.
```

### 4. Standalone topic-sentence under 10 words
**Pattern:** A short declarative sentence that opens a paragraph and stands alone, followed by longer explanatory sentences.
**Fix:** Merge it into the following sentence as a subordinate clause or parenthetical.
```
# Before
Spravato made supervised dissociation administratively normal. Johnson & Johnson's esketamine nasal spray is given under medical supervision, with patients coming in, receiving a dose, being monitored, and leaving later.

# After
Johnson & Johnson's esketamine nasal spray, sold as SPRAVATO, made supervised dissociation administratively normal by putting patients in a clinic, giving them a dose under medical supervision, monitoring them, and sending them home later.
```

### 5. Parallel short statements (A. B.)
**Pattern:** Two short sentences with a "but" contrast relationship.
**Fix:** Join with "but" into one compound sentence.
```
# Before
Current mental-health tools help many people. They leave too many others outside the success curve...

# After
Current mental-health tools reach many people but leave too many others outside the success curve...
```

## Diagnostics to watch

The lint also flags `negation_marker_density` (12+ negation markers per 1000 words is a concern — `not`, `no`, `never`, `without`, `cannot`, etc.). When fixing short sentences, avoid introducing extra negation to compensate.

## Example full lint output (passing)

```json
{
  "passed": true,
  "shortSentenceRatio": 0.0,
  "shortSentenceRuns": 0,
  "shortSentences": 0,
  "adjacentOneSentenceRuns": 0,
  "blockers": []
}
```
