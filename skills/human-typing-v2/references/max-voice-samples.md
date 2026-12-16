# Max Petrusenko - Authentic Voice Samples (N = 257 AI Agent Opening Prompts)

Empirical voice baseline grounded 100% in Max Petrusenko's real, unpolished opening prompts to AI agents on `pro` (`N = 257` verified opening prompts, 12,985 words, 1,036 sentences across Codex, Hermes, Claude Code, and Orca, Dec 2025 - Dec 2026). All legacy Medium comments and old local notes have been removed. Zero secrets, credentials, or PII.

---

## 1. Corpus Overview & Modality Split

Filtered from 2,368 raw opening turns down to 257 pure human openings (removed `<25w` or `>180w` turns, automated worker briefs/templates, pasted LLM replies/logs/URLs, single-sentence openings, duplicates, and PII/secret matches).

| Source log on `pro` | Date span | Raw openings | Clean kept (`N`) | Modality mix |
| --- | --- | ---: | ---: | --- |
| `~/.codex/history.jsonl` | 2025-12-16 .. 2026-06-05 | 1,110 | **96** | 96 hand-typed |
| `~/.hermes/.hermes_history` | 2026-04-23 .. 2026-11-11 | 457 | **81** | 80 hand-typed, 1 voice-dictated |
| `~/.claude/history.jsonl` | 2026-09-09 .. 2026-12-05 | 157 | **40** | 32 hand-typed, 8 voice-dictated |
| `~/.claude/projects/*/*.jsonl` (sessions not in `history.jsonl`) | 2026-11-08 .. 2026-12-14 | 624 | **34** | 28 hand-typed, 6 voice-dictated |
| `~/Library/Application Support/orca/agy-sessions/.../transcript.jsonl` | 2026-12-15 | 20 | **6** | 6 voice-dictated |
| **Total** | **2025-12-16 .. 2026-12-15** | **2,368** | **257** | **236 hand-typed, 21 voice-dictated** |

### Modality Split Metrics (All vs. Hand-Typed vs. Voice-Dictated)

In Oct-Dec 2026, Max began using voice dictation (Wispr Flow / Orca STT) alongside fast typing. Voice dictation auto-applies sentence casing, standard contractions (`don't`, `it's`, `I'm`), and commas while preserving his exact spoken syntax. Splitting both modalities shows his true structural voice without confusing STT formatting with hand-typing ergonomics.

| Metric | All (`N = 257`) | Hand-typed (`N = 236`) | Voice-dictated (`N = 21`) |
| --- | ---: | ---: | ---: |
| Total words / sentences | 12,985w / 1,036s | 11,592w / 944s | 1,393w / 92s |
| Prompt length (median / mean / p90 / max) | **40.0w** / **50.5w** / 83.8w / 173w | **39.5w** / **49.1w** / 82.0w / 173w | **60.0w** / **66.3w** / 113.0w / 137w |
| Sentences per prompt (median / mean / max) | **4.0** / **4.03** / 14 | **4.0** / **4.00** / 14 | **4.0** / **4.38** / 7 |
| **Sentence rhythm (median / mean / stdev)** | **10.0w / 12.5w / 9.6w** | **10.0w / 12.3w / 9.6w** | **14.0w / 15.1w / 9.4w** |
| **Band: `<=6w` fragments** (1w + 2-6w) | **28.8%** (~29%: 3.0% + 25.8%) | **30.3%** (3.0% + 27.3%) | **13.0%** (3.3% + 9.8%) |
| **Band: `7-15w` medium lines** | **42.2%** (~42%) | **41.8%** | **45.7%** |
| **Band: `16w+` longer lines** (16-25w + >25w) | **29.1%** (~29%: 20.3% + 8.8%) | **27.9%** (19.5% + 8.4%) | **41.3%** (28.3% + 13.0%) |
| **Em-dash / en-dash** | **0.0%** (0/257) | **0.0%** (0/236) | **0.0%** (0/21) |
| **Intentional semicolons (`;`)** *(2 raw `;` were QWERTY `wasn;t`/`wouldn;t`)* | **0.0%** (0/257) | **0.0%** (0/236) | **0.0%** (0/21) |
| **Question marks (`?`)** (% prompts / avg per prompt) | **51.0%** / 0.87 | **51.7%** / 0.90 | **42.9%** / 0.52 |
| **Parenthetical asides `(...)`** | **34.2%** (88/257) | **37.3%** (88/236) | 0.0% (0/21) |
| **Inline plus (` + `)** as conjunction | **11.7%** (30/257) | **12.3%** (29/236) | 4.8% (1/21) |
| **ASCII arrow (`->` / `- >`)** | **4.7%** (12/257) | **5.1%** (12/236) | 0.0% (0/21) |
| **Spaced ASCII hyphen (` - `)** | **1.9%** (5/257) | **2.1%** (5/236) | 0.0% (0/21) |
| Topic-label colon (`X Agent:`, `memory layer:`) | **4.7%** (12/257) | **5.1%** (12/236) | 0.0% (0/21) |
| Commas (`,`) (% prompts / avg per prompt) | **39.7%** / 0.89 | **36.4%** / 0.80 | **76.2%** / 1.86 |
| Ellipsis (`..` / `...`) / Exclamation (`!`) | 5.4% / 0.4% | 4.2% / 0.4% | 19.0% / 0.0% |
| Missing trailing punctuation / missing trailing period (non-`?`) | **72.4%** / **85.4%** | **74.6%** / **88.9%** | 47.6% / 50.0% |
| Lowercase start / Lowercase `i` (prompt-level / token-level) | **85.2%** / **83.7%** / 77.0% | **92.8%** / **95.0%** / 92.9% | **0.0%** / **0.0%** / 0.0% |
| **Standard contractions** (`don't`, `it's`, `I'm`) | **9.7%** (25p, 50t) | **3.4%** (8p, 9t) | **81.0%** (17p, 41t) |
| **Dropped-apostrophe contractions** (`dont`, `cant`, `thats`, `im`, `its`) | **37.7%** (97p, 128t) | **41.1%** (97p, 128t) | **0.0%** (0/21) |

*Note on em/en dashes: 14 raw openings prior to purity filtering contained em/en dashes; manual inspection confirmed 14/14 came from pasted LLM replies, bot alerts, or copied specs, and 0/14 were authored by Max.*

### Lexical & Opener Fingerprint (N = 257)

- **Top prompt openers:** `i` (26), `can` (16), `check` (12), `for` (11), `we` (10), `so` (10), `how` (8), `when` (5), `why` (5), `this` (5), `ok` (5), `lets` (4), `what` (4). Top 2-word openers: `can you` (13), `i want` (8), `i need` (6), `we have` (5), `this is` (4), `when i` (3), `check my` (3), `so i` (3), `i dont` (3), `how to` (3).
- **Top sentence-initial words (1,036 sentences):** `i` (72), `can` (46), `we` (43), `and` (33), `check` (23), `so` (22), `you` (22), `what` (21), `for` (20), `how` (20), `if` (16), `this` (16), `also` (14), `maybe` (12), `but` (12), `the` (12), `let` (11), `use` (11), `or` (10).
- **High-frequency connectors & operational verbs:** `and` (82%), `so` (27%), `or` (26%), `but` (20%), `now` (18%), `maybe` (11%), `also` (11%), `first` (10%), `then` (7%), `just` (6%); `check` (23%), `can you` (16%), `need to` (15%), `should be` (13%), `plan` (10%), `why` (9%), `want to` (8%), `can we` (7%), `how to` (7%).
- **Zero-occurrence AI-isms (0/257):** `delve`, `crucial`, `leverage`, `landscape`, `comprehensive`, `furthermore`, `moreover`, `additionally`, `ultimately`, `testament`, `seamless`, `robust`.

---

## 2. Ten Verified Verbatim Opening Prompts

All 10 excerpts are copied character-for-character from local logs on `pro` (zero secrets, zero PII).

### 1. Debugging - Regression Investigation (Hand-typed, 60w, 7s)
- **Source:** `~/.codex/history.jsonl` (2026-02-22)
- **Verbatim:**
  > can you review the code.? we had around 10-12am a commit that broke recolring and changing shapes by pushing  firebase funions to prod. after that we were inspiral to fix it. not sure which commit worked now.  we are working on ai comands ( bulk and single ) like chaning shape color and content. we also did refactoring along the way. /review
- **Voice traits:** Opens straight into the ask + exact regression window (`around 10-12am`), plain honesty (`not sure which commit worked now`), casual parenthetical `( bulk and single )`, concrete scope (`changing shape color and content`), zero filler.

### 2. Resource Triage - System Overload [Voice-Dictated] (Voice-dictated, 74w, 5s - Structural Anchor)
- **Source:** `~/Library/Application Support/orca/agy-sessions/.../transcript.jsonl` (2026-12-15)
- **Verbatim:**
  > Can you check why Mini overwhelmed right now? Our automations should not hold the Chrome sessions running. If the task is performed, they should close out and I see they're running. Another thing is I can currently control the Mini because it's low on memory. So why and what other things we can move to keep RAM and to keep uh storage on Evo?Two things that you need to review one by one.
- **Voice traits:** Canonical **clean-casing + standard-contraction** Max register (`they're`, `it's`). Flows symptom -> expected invariant -> second symptom (`Another thing is...`) -> `So why` diagnostic question -> crisp closer (`review one by one`).

### 3. Feature / UX - Course Player Workflow (Hand-typed, 80w, 6s - Structural Anchor)
- **Source:** `~/.claude/history.jsonl` (2026-09-16)
- **Verbatim:**
  > for this course make sure video preloaded. every time i click on new video player collapses and its weird how i have to scroll up to bottmo every time. maybe list i have to click on will be smaller and scrollable? or split int toggble sections/modules? with another agent we should have property if video was watch and continue from where we stopped. so at the end we can give certificate if video wa fully watched and not skipped.
- **Voice traits:** Concrete requirement at word 1, plain UX friction (`its weird how i have to scroll...`), two rapid `maybe...? or...?` design options, closes on the concrete business-logic reason (`so at the end we can give certificate...`).

### 4. Auth / Env Spec - Multi-Constraint Build (Hand-typed, 70w, 10s - Structural Anchor)
- **Source:** `~/.hermes/.hermes_history` (2026-05-12)
- **Verbatim:**
  > database url is empty should be populated in .env so i can test data. its only my test data now. later once we slace ill change it. there should be login/ button on hero page if logged in that should be dashboard button. user only sees his data dashboard. admin - me can now see everything. thats not implemented. similar to social poster app auth. implement what we talked about. /goal
- **Voice traits:** High burstiness (10 sentences in 70w, mean 7.0w), defect-first opening, explicit temporary caveat (`its only my test data now`), rare natural spaced hyphen (`admin - me`), blunt 3-word verdict (`thats not implemented.`), concrete reuse anchor (`similar to social poster app auth`).

### 5. Blunt Critique - Stack Bloat Pushback (Hand-typed, 25w, 4s)
- **Source:** `~/.hermes/.hermes_history` (2026-05-16)
- **Verbatim:**
  > this is terrible. too many things. why use bot hslack discord and matrix? we already set up matrix and you still didnt invite agents there.
- **Voice traits:** 3-word verdict (`this is terrible.`) + 3-word diagnosis (`too many things.`) + direct challenge question + unfinished-prior-work callout. Zero politeness padding.

### 6. Prod-Parity Pushback - Testing Standard (Hand-typed, 62w, 7s)
- **Source:** `~/.hermes/.hermes_history` (2026-08-16)
- **Verbatim:**
  > which flow we use at ai math tutor? how similar the steps? yes for every line of code we add we need unit tests and e2e. for now our golden paths dont really work. lets work on those. what improvements we can make? like logic you shared seems ok but when we get to prod its not really workings the same way
- **Voice traits:** Stacked short questions (`which flow...? how similar the steps?`), hard engineering standard, blunt reality check (`golden paths dont really work`), conversational `like ... seems ok but when we get to prod...` closer with zero ceremony.

### 7. Architecture Plan - Dashboard & Feature Tracking (Hand-typed, 83w, 6s - Structural Anchor)
- **Source:** `~/.codex/history.jsonl` (2026-04-08)
- **Verbatim:**
  > how are we going to keep this system in tact? we need to see our progress ( dashboard with website for us, and product for users ) dashboard shows feature ( folder-> and visual representation of planning presearch  like in chatbox per featreu we are building with readme.md and tasks.md plans folder. tasks have ts owner name  let me know what i forgot. each feature also has knowledbge. it should be easi for anyone to come and pick up smth we missed.  plan first
- **Voice traits:** Problem-framing question, inline parens + `->` shorthand, invites gap checks (`let me know what i forgot.`), practical handoff goal, 2-word gating closer (`plan first`).

### 8. Trade-Off Question - Hosting Migration (Hand-typed, 41w, 4s)
- **Source:** `~/.codex/history.jsonl` (2026-04-27)
- **Verbatim:**
  > so this repo is on railway of my friend and i do prs to it. but i want to host it on my coolify. so what do i need to do? create another repo or there is a simple way forward?
- **Voice traits:** Classic spoken `so ... but ... so ...` chaining, concrete current state in 14 words, direct binary trade-off question (`create another repo or there is a simple way forward?`).

### 9. Ops Directive - Broken Automation Recovery (Hand-typed, 47w, 5s)
- **Source:** `~/.claude/history.jsonl` (2026-10-14)
- **Verbatim:**
  > check why smm agent article fail? we have to ship 1 article a week for our websites. is this working? if not identify not either revert to working one or fix wwith changes that are deployed. verify  aritlce actually posted this week ( post if not  via automation )
- **Voice traits:** Immediate diagnostic ask (`check why...`), SLA constraint (`1 article a week`), blunt binary check (`is this working?`), pragmatic `revert or fix` rule, parenthetical fallback `( post if not via automation )`.

### 10. 155w Multi-Part Handoff - Pipeline Audit (Hand-typed, 155w, 14s - Long Structural Anchor)
- **Source:** `~/.claude/projects/*/*.jsonl` (2026-12-10)
- **Verbatim:**
  > need to review articles for medium ( pipiline ) report. when last article will be posted whats in the queu,u. notion updated? articles recive auto replies? lots new articles in the youtube playlist lets start schedulign a few more. also need ot review pipiline and maybe improve it? now we have gemini sub so we can generate images there. mayeb you can prioritize in time what should go first for the list what can go last. articles should be reposted on x and linekd in . do they? pelase review everythign and find easy wins. we also have gemini 4 it has good taste in article to review so maybe pipilien might change a bit can use websearch to find what people say on x and reddit about strength of these models. latest stable releases were now so let try to build another stable one. make sure to add deterministic checks instead of rules and coments everywhere
- **Voice traits:** Rapid 2-4w status checks (`notion updated?`, `do they?`) interleaved with 18-26w architectural thoughts, spoken `also`, `now we have`, `maybe` chaining, community-first research habit (`what people say on x and reddit`), stops on a concrete engineering principle (`deterministic checks instead of rules and coments everywhere`) with zero wrap-up fluff.

---

## 3. How Agents Should Use These Samples (Critical Modality Bridge)

The 10 prompts above show two real input modalities: fast hand-typing (N=236) and voice dictation (N=21). **Do NOT copy hand-typing typos or all-lowercase formatting when drafting fresh prose.**

1. **Mirror the unpolished opening-prompt engine:**
   - **Syntax & cadence:** High burstiness (median 10w, stdev 9.6w; ~29% `<=6w` fragments, ~42% `7-15w` lines, ~29% `16w+` explanations).
   - **Directness & plain vocabulary:** Jump straight into the broken symptom, number, or ask at word 1. Use concrete spoken words (`weird`, `terrible`, `stuck`, `fails`, `same way`) and finite verbs instead of corporate nouns.
   - **Spoken chaining & questions:** Start sentences naturally with `And`, `So`, `But`, `Or`, `Also`, `Maybe`. Ask direct scoping or diagnostic questions (`?` appears in 51% of real prompts).
   - **Punctuation & endings:** Zero em/en dashes (0/257), zero semicolons (0/257), zero mid-sentence reveal colons. Stop abruptly on the last concrete fact or constraint with zero wrap-up sentence.
2. **Render it in Max's voice-dictated clean-casing register (Prompt #2):**
   - Use **normal sentence capitalization** and **standard contractions** (`don't`, `it's`, `I'm`, `they're`, `didn't`).
   - **ZERO planted typos** (`pipiline`, `jsut`, `waht`, `wasn;t`) and **ZERO synthetic-casual all-lowercase or fake dropped apostrophes** (`dont`, `cant`) over smooth LLM syntax (Johto AutoQC flagged 71% of synthetic-casual lowercase drafts vs. 5% passed).
   - **Rule 1 exception:** Whenever Max himself supplies raw typed text or dictation, preserve his exact wording and roughness untouched unless he asks for edits.
3. **Reference-only hand-typing ergonomics (understand, never imitate):**
   - Observed in raw hand-typed logs (`N = 236`): inner-spaced parens `( word )` (36.0%), dropped apostrophes (35.2%-41.1%), inline `+` for `and` (12.3%), shorthand `smth` (11.9%), and fast touch-typing transpositions (`jsut`, `waht`, `taht`, `wasn;t`). Keep these strictly as recognition cues, never as style tricks to inject.

---

## 4. Cautionary Pointer: Flagged Example B (`johto-flagged-bad-examples.md`)

Do not assume real human authorship alone guarantees a pass when writing inside rigid evaluation templates. See **Example B** in [johto-flagged-bad-examples.md](johto-flagged-bad-examples.md) (and detector mechanics in [late-2026-detector-evidence.md](late-2026-detector-evidence.md)): a genuine 106-word Studio comparison written by Max tripped Pangram 4.1 despite spoken clausal chaining, SD 9.3w, zero AI buzzwords, and casual casing slips, because it compressed into a short (`<150w`) 5-slot rubric skeleton (`Verdict -> Bugs -> Model A -> Model B -> Caveat`) with a bare stock opener, zero contractions, detached 3rd-person stance, a 3-item nominalized list, a rubric echo, and a miniature closing caveat (`"a small gap"`).
