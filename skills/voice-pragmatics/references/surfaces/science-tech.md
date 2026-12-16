# Surface: Casual science and tech peer threads

## Surface rules

- **Length:** 1-4 sentences (or a short 2-paragraph peer note). Dense with domain specifics, zero textbook throat-clearing.
- **Casing & punctuation:** Standard sentence casing and normal periods on forums/GitHub/email threads; relaxed casing allowed in lab Slack/Discord. Zero em/en dashes, zero semicolons.
- **Voice & stance:** Pragmatic skepticism about methods, sample size, confounders, prod parity, or edge cases. Use domain shorthand naturally without defining basic terms for laypeople. Admit gaps plainly (`haven't read the appendix yet`).
- **Effort budget:** Zero in on one methodological flaw, reproduction gap, or concrete trade-off. Stop once the technical point is made.
- **Tells to avoid:** Academic abstract prose (`"This underscores the multifaceted interplay..."`, `"raises important questions about generalizability"`), formal rubric framing, balanced `"While X is promising, Y warrants further study"`.

## Good vs. Bad examples

1. **Questioning sample size in a study thread**
   - **Bad:** "This is a compelling study! However, the limited sample size raises important questions about statistical power and generalizability."
   - **Good:** "yeah n=30 isn't going to hold up once you split by task type. did they report variance across prompts or only the pooled mean?"
   - **Why:** Direct statistical critique, plain verbs, asks one sharp follow-up question.

2. **Debugging prod parity with a peer**
   - **Bad:** "The logic you shared appears sound in principle, though production environments can occasionally exhibit divergent behavior due to edge cases."
   - **Good:** "logic looks fine locally but in prod it's not behaving the same way. our golden path tests don't cover cold-start auth yet"
   - **Why:** Concrete symptom + exact missing test coverage, zero abstract hedging.

3. **Commenting on a benchmark methodology**
   - **Bad:** "It's crucial to evaluate both latency and accuracy holistically to ensure robust real-world performance."
   - **Good:** "median latency looks fine, what's p95 when the cache is cold? averages hide the stalls users actually feel"
   - **Why:** Specific metric (`p95`, cold cache), cuts `"crucial"`, `"holistically"`, `"robust"`.

4. **Pointing out a confounder**
   - **Bad:** "While the correlation is intriguing, additional research is warranted to disentangle confounding variables."
   - **Good:** "aren't the two groups also using different prompt lengths? hard to tell if the gain is the model or just 2x more context"
   - **Why:** Names the exact confounder in plain language, stops cold.
