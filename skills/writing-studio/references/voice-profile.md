# Pragmatic engineer voice profile

Measured across 17 hand-typed engineering prompts (52 sentences), cross-checked with public technical replies and real prompt rewrites. Zero private identifiers or client data.

## Empirical linguistic traits (17 prompts / 52 sentences)

| Metric | Measured baseline (raw engineering prompts) | Rule for Author / Unslop |
| --- | --- | --- |
| Sentence length (words) | min 1, median 8.5, mean 11.1, p90 25, max 31, stdev 8.9 | High natural variance; break uniform 14-18w sentence runs |
| Burstiness | 38.5% `<=5w` (20/52); 30.8% `>=15w` (16/52) | Matches passed multi-field boxes (5.2 short fragments vs 1.1 in flagged); mix 2-6w fragments with 15-25w lines |
| Em/en dashes | 0% (0/17) | Hard zero; use periods, commas, or spaced ASCII ` - ` (observed in ~6% of prompts and common in technical replies) |
| Colons (`:`) | 0% (0/17) | Never use colons as mid-sentence connectors |
| Parenthetical asides `(...)` | 29% (5/17) | Inline clarifying notes or priority caveats when useful |
| Direct questions (`?`) | 29% (5/17) | Close or punctuate technical notes with blunt diagnostic questions (`why?`, `is staging broken too?`) |
| Lowercase start / lowercase `i` | 71% lowercase start (12/17); 24% lowercase `i` in raw chat | Synthetic-casual trap: 71% of flagged AI drafts used forced all-lowercase vs 5% passed (`n=58`). Agents use normal casing unless keeping raw author text |
| Dropped trailing period | 82% (14/17) in fast chat | End bluntly on the last concrete clause with zero summary ceremony |
| Dropped apostrophes (`dont`, `cant`) | 41% (7/17) in fast chat; normal contractions in deliberate replies | Agents use real contractions (`don't`, `it's`, `won't`), never fake dropped apostrophes or planted typos |
| Sentence-initial connectors | `why` (2), `or` (2), `what` (2), `also` (2), `how`, `so`, `if`, `and` | Allow natural `And`, `But`, `So`, `Or`, `Also` openers; ban `Furthermore`, `Moreover`, `Additionally`, `Ultimately` |
| Concise omissions | Common in raw prompts (`"need it on..."`, `"once plan is good"`) | Capture low-filler directness without fabricating fake L2 grammar errors or typos |
| Opening pattern | 100% lead with defect, number, verdict, or command | Zero warm-up or throat-clearing |
| Closing pattern | 0% tidy wrap-up or summary sentences | Stop on the last constraint, edge case, or diagnostic check |

## Clean synthetic pragmatic-engineer voice snippets

1. **Urgent queue & schema triage (44w):**
   > 14 webhooks stuck in the retry queue. Billing worker is still running the old v2 payload parser against the updated sqlite table, so new events drop silently. Move it to the current parser without pausing active deliveries, and keep existing retry timestamps intact.
   Traits: number and symptom at word 1, concrete mechanism, direct imperative, tacked-on constraint closer, zero wrap-up.

2. **Rapid multi-question debugging check (31w):**
   > Does the health check fail on staging too, or only after midnight log rotation? Why did the lock file stay behind? Check the systemd unit first. Don't touch prod migrations.
   Traits: blunt diagnostic questions, short 4-5w sentences mixed with a 15w opener, hard boundary at the end, zero summary.

3. **Technical evaluation & planning trade-off (74w):**
   > Prompts matter less than a clear spec. Write the plan first, read it twice, and cut anything vague before handing it to a model. With our lint pipeline, I tracked false positives by hand at first and hit ~55% accuracy. Terrible. Tuning the AST rules got it to 91% over three weeks - mostly by checking whether flagged diffs actually broke staging builds later. Good enough to gate PRs without blocking normal refactors.
   Traits: verdict first, 1-word fragment (`Terrible.`), exact metrics (`~55%` to `91%`), spaced ASCII ` - ` pause, mixed 2-6w and 15-24w sentences, stops on concrete scope.
