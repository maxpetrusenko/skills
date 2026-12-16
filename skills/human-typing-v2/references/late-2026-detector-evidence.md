# Late-2026 AI Detector Evidence, Stylometry, Code-Review Examples & Dispute Protocol

Deep empirical reference backing `human-typing-v2`, `writing-studio`, and `unslop`. Synthesized from late-2026 detector benchmarks, Biber morphosyntactic stylometry, SAE feature audits, cognitive priming experiments, and institutional authorship-dispute precedents.

---

## 1. Vendor vs. Independent False-Positive Benchmarks (2025-2026)

Headline vendor error rates on long essays obscure sharp spikes on short, templated evaluative genres (80-150 words).

| Detector & Version | Benchmark / Study | Source Type | Text Type & Length | Reported False-Positive Rate (FPR) |
| --- | --- | --- | --- | --- |
| Pangram 4.0 (Jul 2026) | FineWeb English (1,000,000 docs) | Vendor | Mixed web prose | 0.0041% (~1 in 24,000) |
| Pangram 4.1 (Oct 2026) | Cleaned FineWeb English (781,981 docs) | Vendor | Mixed web prose | 0.0090% (~1 in 11,000) |
| Pangram 4.1 (Oct 2026) | English Academic (62,971) / Recipes (22,421) | Vendor | Domain-specific prose | 0.019% / 0.049% |
| Pangram 4.1 (Oct 2026) | EAL student essays (15,420 docs, 9 corpora) | Vendor | Undergrad/grad essays | 0.00% |
| GPTZero 5.0 (Nov 2026) | PERSUADE 2.0 (10,402) + 5 learner corpora (5,527 L2; 4,097 L1) | Vendor | Essays >=300 words & 91 TOEFL | 0.00% |
| Pangram vs. GPTZero (2025 builds) | UChicago Booth WP 2025-116 (Aug-Oct 2025; contested on recall) | Independent | Everyday passages & short consumer reviews | Pangram: 0-0.10% overall; **0.50% product / 0.75% restaurant reviews** (55x-83x FineWeb). GPTZero: ~0.70% overall; **2.38% Amazon reviews** (Originality.ai: 2.18%) |
| Pangram vs. GPTZero | University of Maryland / ACL (2025, n = 150 human) | Independent | American English non-fiction <1,000 words | Pangram: **2.0%** (3/150); GPTZero: **0.7%** |
| Pangram vs. GPTZero | Graphite web audit (May 2026, n = 15,700) | Independent | Public web articles | Pangram: **1.84%**; GPTZero: **1.36%** |
| Pangram vs. GPTZero | Vrije Universiteit Brussel (*Int. J. Educ. Integrity*, Jun 2026, peer-reviewed) | Independent | 40 long L2 graduate papers (>=4,000 words) | Pangram: **0%** (0/40); GPTZero: all scores <20% |
| Pangram vs. GPTZero | Epoch AI (Jun-Jul 2026, n = 495) | Independent | Human passages | Pangram: **0%** (0/495); GPTZero: **0%** (0/495) |
| Pangram 4 vs. GPTZero | Vals AI (Sep 2026; sample size undisclosed) | Independent | Human test set | Pangram 4: **0%-1.2%**; GPTZero: **0%** |
| Pangram 3.2 vs. GPTZero | Univ. of Notre Dame (Karr et al., Aug 2026 preprint, n = 642) | Independent | Pre-AI (2013-15) vs. Recent (2023-25) vs. Light Gemini edit | Pre-AI: 0% both. Recent (unverified ground truth): **14.9%** Pangram / **8.9%** GPTZero. Light AI edit: **64%-80%** Pangram / **38%-49%** GPTZero |

### Five Structural Failure Mechanisms for Short Code Evaluations (80-150 Words)
1. **Short-text certainty floor (<150 words):** Pangram enforces a 50-word minimum and **Pangram 4.1 lowers certainty / attaches an explicit short-text uncertainty caveat below 150 words**; GPTZero also degrades below 150 words. Where platform limits allow, target **~140-160+ words of concrete technical detail (never padding)**.
2. **Templated evaluative genres:** Short comparative reviews push writers into identical rubric slots (verdict, bug ID, test coverage, summary match, edge cases), concentrating false flags (Booth WP 2025-116: 0.50%-0.75% Pangram, 2.38% GPTZero; Pangram's own site lists 0.5% FPR on resumes and product reviews).
3. **EditLens & light AI-polish catastrophe:** Pangram 3.0+ integrates **EditLens** (`arXiv:2510.03154`, Thai, Emi, Masrour, & Iyyer, Oct 2025, co-authored by Pangram Labs) specifically to catch AI-assisted editing including Grammarly-style rewrites. Notre Dame (Aug 2026) showed light Gemini polish spiked flags from 0% to **64%-80% (Pangram 3.2)** and **38%-49% (GPTZero)**. Restrict to single-word red-squiggle spellcheck only.
4. **ESL short-text gap & irreducible FPR floor:** Earlier detectors flagged 61.3% of non-native TOEFL essays (Liang et al. 2023). Modern 0% ESL claims tested **300 to 4,000+ word essays**; near-zero ESL FPR on **80-150 word technical evaluations is UNVERIFIED**. A March 2026 mathematical proof (`arXiv:2603.20254`) proves that overlapping population distributions force a non-zero FPR floor for any text-only detector, making process evidence a mandatory backstop.
5. **Post-ChatGPT drift & active priming:** Reading model outputs continuously pulls human phrasing toward LLM norms, compounding baseline drift across recent corpora.

---

## 2. Stylometry, SAE Audits, Priming & Translationese

### Reinhart et al. (*PNAS*, Feb 2025, DOI `10.1073/pnas.2422455122`) - Biber 66-Feature Tagset
Across 66,320 HAP-E continuations and 76,920 CAP academic chunks, **instruction tuning** (not model scale) drives the AI signature. Llama 3 70B Base hugs ~91%-129% of human baselines, while instruction-tuned GPT-4o diverges sharply into an informationally dense, noun-heavy, formal, low-stance register:

| Biber Morphosyntactic Feature (Relative to Human = 100%) | GPT-4o | Llama 3 70B Instruct | Llama 3 70B Base | Stylistic Direction |
| --- | --- | --- | --- | --- |
| Present participial clauses | **527%** (5.3x, d = 1.38) | 261% | 102% | Heavily overused by instruction-tuned AI |
| `'That'` clauses as subject | **263%** | 173% | 68% | Heavily overused by instruction-tuned AI |
| Past participial postnominals | **235%** | 75% | 131% | Overused by GPT-4o |
| Nominalizations (`-tion`, `-ment`, `-ness`, `-ity`) | **214%** (2.1x, d = 1.23) | 151% | 91% | Dense, abstract, agentless packaging |
| Phrasal coordination (`A, B, and C`) | **194%** (1.9x) | 170% | 97% | Parallel lists replacing clausal hierarchy |
| Attributive adjectives | **150%** | 104% | 83% | Dense noun pre-modification |
| Plain hedges (`almost`, `something like`) | **63%** | 67% | 92% | Underused by instruction-tuned AI |
| First-person pronouns (`I`, `we`) | **62%** | 108% | 127% | Reduced personal stance in GPT-4o |
| Contractions (`don't`, `isn't`) | **60%** | 139% | 129% | Register formalization in GPT-4o |
| Clausal coordination (`so`, `and`, `but` linking clauses) | **59%** | 127% | 116% | Underused by GPT-4o (humans link clauses) |
| Second-person pronouns (`you`) | **52%** | 81% | 110% | Reduced interactive address |

*Note:* Per-model percentages are relayed via a secondary compilation of Reinhart et al. (*PNAS* 2025, Table 3), with headline GPT-4o multipliers and Cohen's d values confirmed in the *PNAS* text and Impagliazzo (2026).

### Key 2025-2026 Empirical Findings
- **SAE detector feature audit (Dugan et al., UPenn/DeepMind, EMNLP 2026, `arXiv:2610.30006`):** Extracted latent weights directly from a neural detector's residual stream: cliché phrases (`"delve into"`, `+2.5`), em dashes (`—`, `+1.5`), and negative parallelism (`"not X but Y"` / `"not just X but Y"`, `+0.4`).
- **Human copy-editing confound & universal triggers (Park, Jeong, & Kim, EMNLP 2026, `arXiv:2608.26710`, 135,389 matched non-native/human-edited pairs across 13 open detectors):** Even *human* native editing shifts scores. Statistical and open supervised classifiers moved oppositely on raw edit ratio (`rho = +0.286` vs `-0.089`), but **two shifts raised AI scores across every detector family**: higher **function-word ratio** (`rho = +0.064 to +0.071`) and lower **Type-Token Ratio / lexical diversity** (`rho = -0.063 to -0.073`).
- **Multi-model rewriting shifts (`arXiv:2604.22142`, Apr 2026):** Across three frontier model families, AI rewriting cut contractions **-31%** (`d = -0.48`) and 1st-person pronouns **-9%** (`d = -0.57`), while raising mean word length **+8.5%** (`d = +1.50`) and artificially inflating lexical diversity (**MTLD +53%**, **Honoré's R +33%**).
- **Episodic vs. semantic memory (Impagliazzo 2026):** Human prose averages `M = 2.81` first-person pronouns vs `M = 0.21` in ChatGPT. Humans anchor claims in lived testing actions; LLMs emit detached 3rd-person summaries.
- **Causal lexical priming (Yakura et al., ACM CHI 2026, `arXiv:2409.01754v4`):** Synthetic-control analysis of **737,083 hours of unscripted speech** (824,634 podcasts) plus a preregistered RCT (`N = 496`) proved brief LLM exposure shifts human lexical choice from **17% -> 61%** (`b = 0.44`, 95% CI `[0.42, 0.46]`, `p < .001`), persisting past a distractor task. Kobak et al. (*Science Advances* 2025) tracked **379 excess style words** across 15M abstracts; an online petition study (`arXiv:2511.13949v4`) measured **+23% textual homogeneity**; Agarwal et al. (CHI 2025, `arXiv:2409.11360`) documented Western stylistic flattening of L2 writers.
- **Translationese under cognitive load (Li et al. ACL 2025; Kunilovskaya, WMT at EMNLP 2026, `arXiv:2603.12050`):** Translating dense debugging logic from L1 (e.g. Ukrainian) into L2 English under time pressure triggers rational cognitive compression: simpler repeated words and extra connective scaffolding, raising function-word ratio and lowering TTR (the exact two universal detector triggers in Park et al.). Short concrete finite-verb clauses break that bottleneck.
- **PR review & microtiming parallels:** Real engineers achieve ~60% comment address rate vs 0.9%-19% for open-source AI reviewers, state uncertainty openly (`arXiv:2606.13175`), skip diff narration, and focus on production risks (`arXiv:2605.09059`; 82% vs 45% bug-fix success `arXiv:2501.16857`). In music perception, random timing jitter lowers groove (`d = 0.71`, Davies et al. 2013; Senn et al. 2016), mirroring why fake typos and forced lowercase fail while structural asymmetry works.
- **Wider transfer (hiring & web):** Freelancer.com saw cover-letter fit lose 51% predictive power after AI writers launched; 80%-88% of hiring managers claim to spot AI vs 33.5% real accuracy; 62% reject generic apps while only 14% run detectors; Pangram integrates into Gmail, Substack, and NewsGuard.

---

## 3. Seven Learnable Habits & De-Dashed Code-Review Examples

All seven invented code-review examples below have been stripped of em/en dashes to obey house punctuation rules.

### Habit 1: Never Run Your English Draft Through an LLM or Generative Grammar Rewriter
- **Evidence:** Strong (Notre Dame 64%-80% Pangram / 38%-49% GPTZero; Pangram EditLens `arXiv:2510.03154`). Use single-word red-squiggle spellcheck only.
- **Before (LLM-polished L2 draft):** "Model A implements exponential backoff effectively, ensuring transient network failures are handled gracefully while maintaining clean error propagation."
- **After (raw L2 English, spellchecked only):** "Model A adds exponential backoff and actually lets the timeout bubble up instead of swallowing it."

### Habit 2: Write Core Technical Notes Before Reading Either Model's Summary
- **Evidence:** Strong for causal priming (Yakura et al. CHI 2026, 17% -> 61%); downstream Pangram FPR drop `UNVERIFIED`. Inspect diffs and failing traces first, jot 2-3 raw notes (even UA/EN shorthand), then read model summaries only to verify accuracy.
- **Before (written right after reading Model B's summary):** "Model B properly handles cursor pagination, prevents duplicate rows under concurrent inserts, and validates the limit parameter."
- **After (drafted from own code trace first):** "I traced what happens if a new row lands between page 1 and page 2. Model A's OFFSET query returns the same user twice, while Model B keys off (created_at, id) so the cursor stays stable. Its summary matches the SQL change too."

### Habit 3: Replace Nominalizations and 3-Item Noun Lists With Plain Finite Verbs
- **Evidence:** Strong (Reinhart et al. *PNAS* 2025: nominalizations 2.1x, participial clauses 5.3x, phrasal coordination 1.9x vs clausal coordination 59%).
- **Before (nominalized Rule-of-Three list):** "Model A's regex fails on subdomain validation, case normalization, and whitespace trimming, causing false rejections."
- **After (plain finite verbs + clausal flow):** "Model A's regex rejects valid subdomain emails like a@mail.co.uk, and it doesn't lowercase or strip spaces before matching, so a trailing space breaks login."

### Habit 4: Keep an Active Human Register (Contractions, First-Person Testing Stance, Plain Hedges)
- **Evidence:** Strong (Biber contractions 60%, 1st-person 62%, plain hedges 63%; `arXiv:2604.22142` -31% contractions; Impagliazzo M=2.81 vs 0.21; Park et al. editing confound). Keep professional active stance without chat slang (`smth`, `arent`).
- **Before ("Reviewer English" register):** "Model B is preferable. It does not leak file descriptors when JSON parsing fails, whereas Model A omits a context manager."
- **After (clean active first-person stance):** "I'd go with Model B. It wraps the file in a with block, so a bad JSON payload won't leak the file handle. Model A calls open() bare and never closes it on an exception."

### Habit 5: Weight Detail Asymmetrically (60%-70% on the Main Bug, One Clause on Minor Checks)
- **Evidence:** Moderate (structural audits + SE code-review data; direct detector ablation `UNVERIFIED`).
- **Before (symmetric A vs. B coverage):** "Model A has a race condition in cache eviction because it checks expiry outside the lock. Its tests also do not cover TTL expiry. Model B fixes the race condition by moving the check inside the lock and adds two TTL tests. Its explanation is also clear and accurate."
- **After (uneven detail):** "Model A's cache check sits outside self._lock, so two threads hitting a stale key right at t = ttl both trigger a DB reload and overwrite each other. None of its tests touch concurrency so it looks green. Model B puts the check and eviction inside one lock, tests a mocked clock rollover, and describes the fix accurately."

### Habit 6: Stop on a Concrete Fact - Drop Miniature Diplomatic Closing Caveats
- **Evidence:** Moderate (cross-generation tell audits; direct detector ablation `UNVERIFIED`). Drop `"a small gap"`, `"a minor limitation"`, `"though both have merits"`. Fold real failure conditions into the comparison and stop immediately.
- **Before (closing caveat):** "Model B correctly retries only on 5xx responses and respects the Retry-After header, which makes it safer in production. It lacks a test for malformed header strings, a minor limitation."
- **After (stops on a concrete fact):** "Model B retries only on 5xx and actually parses Retry-After, though if a proxy sends an HTTP date string instead of integer seconds, int() will throw because it only tested numeric headers."

### Habit 7: Break Rigid 5-Slot Rubric Order & Stock Verdict Boilerplate Where Allowed
- **Evidence:** Low-to-Indirect (`UNVERIFIED` against detectors; apply with rubric caution). Automated review filters scored higher on conclusion-first framing (77% vs 66% precision), and some QA graders expect verdict upfront. Where verdict must lead, never use stock `"I prefer Model B."` / `"I prefer Model B output."` or bare `"Model B wins."`; tie an active 1st-person verdict directly to the concrete mechanism (`"I'd pick Model B because..."`). Where word limits allow, aim near 140-160+ words of real technical detail.
- **Before (verdict-first + rigid rubric order):** "I prefer Model A output. Model A fixes the off-by-one bug in binary search and handles empty arrays. Model B still loops forever on two-element lists when the target is missing."
- **After (surprise-first, bug-grouped, verdict embedded):** "Feed [1, 5] with target 3 into Model B and while lo <= hi spins forever because it sets lo = mid instead of mid + 1. Model A gets the midpoint update right and guards if not nums at the top, so it's the clear pick here."

---

## 4. Five-Step Proof-of-Authorship & Dispute Protocol

Because overlapping stylistic distributions enforce a mathematical non-zero FPR floor (`arXiv:2603.20254`), both Pangram ("non-zero error rate", "warrants further investigation before any punitive measures", explicit `<150w` uncertainty caveat) and GPTZero ("should not be used to punish or as the final verdict") warn against standalone score punishment. High-stakes 2026 precedents (NeurIPS 2026 Position Paper Track screening 969 submissions with Pangram and verifying via version history; Authors Guild May 2026; Curtin University disabling Turnitin AI Jan 2026) center appeals on process evidence:

1. **Draft natively in the platform editor (or a versioned Google Doc with GPTZero Origin enabled):** Avoid pasting complete paragraphs from an offline scratchpad; if drafting externally, keep timestamped revision history in Google Docs or OneDrive Word.
2. **Preserve the original flagged text, timestamp, and screenshot BEFORE editing anything:** Never iteratively rewrite legitimate human prose chasing a 0% score (destroys clarity and clean version history).
3. **Request full scan metadata:** Ask the platform/reviewer for detector name, model version (`4.1` vs `3.x`), raw score, threshold, highlighted spans, and whether a `<150w` short-text uncertainty caveat triggered.
4. **Submit process evidence plus a brief technical walkthrough:** Provide keystroke/version history, the exact failing edge-case inputs tested against Model A and Model B, and offer a 2-minute verbal explanation of the bug.
5. **Cite vendor caveats and independent short-text benchmarks:** Reference Pangram 4.1's `<150w` certainty warning, Pangram's "non-zero error rate / warrants further investigation" guidance, GPTZero's "not final verdict" caveat, and UChicago Booth WP 2025-116's short-review FPR spike (0.50%-0.75% Pangram / 2.38% GPTZero).

---

## 5. Five Open Questions / Epistemic Guardrails

1. **No uniform FPR winner across genres:** Pangram beat GPTZero on short consumer reviews in Booth WP 2025-116 (0.50%-0.75% vs 2.38%), yet GPTZero beat Pangram in UMD/ACL (0.7% vs 2.0%) and Graphite (1.36% vs 1.84%); both tied at 0% on Epoch AI and Brussels long documents.
2. **Short-text ESL performance (<150w) is `UNVERIFIED`:** All 0% ESL claims tested >=300w essays or >=4,000w theses; independent FPR on 80-150w non-native technical evaluations has not been benchmarked.
3. **Style convergence vs. undisclosed AI use is confounded in recent corpora:** Notre Dame's 14.9% Pangram rate on 2023-2025 abstracts and NeurIPS 2026's 28.2% default-setting flag rate lack ground truth separating human style absorption from undisclosed AI help.
4. **Detector families react oppositely to human editing:** Park et al. (EMNLP 2026) found professional edits raise statistical detector scores while lowering open supervised scores, whereas Pangram EditLens flags AI-like polishing. Structural and lexical individuality is safer than polishing or fake errors.
5. **No controlled habit-ablation RCT exists yet against Pangram 4.1 (`UNVERIFIED`):** The underlying linguistic gaps (nominalizations, participials, contractions, priming, 150w floor) are peer-reviewed, but no controlled trial has measured Pangram 4.1 FPR drops after training flagged humans on Habits 1-7. Prioritize Habits 1-4 (strongest evidence), use Habits 5-7 as structural refinements, and treat Section 4 process proof as the mandatory backstop.
