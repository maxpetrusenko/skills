# Max Petrusenko voice profile

Measured from **257 verified, unpolished opening prompts** (12,985 words, 1,036 sentences) sent by Max Petrusenko to AI agents on `pro` between Dec 2025 and Dec 2026 across Codex (`96`), Hermes (`81`), Claude Code (`74`: 40 `history.jsonl` + 34 `projects/*/*.jsonl`), and Orca (`6`). Filtered from 2,368 raw opening turns to strip `<25w` / `>180w` turns, automated briefs, pasted LLM outputs/logs/URLs, single-sentence openings, duplicates, and PII. Replaces the legacy N=17 / Medium-comment baseline. Zero secrets or personal data.

## 1. Empirical linguistic traits & modality split (N = 257 / 1,036 sentences)

Two real input modalities exist in Max's logs: **hand-typed (`N = 236`)** and **voice-dictated (`N = 21`, Wispr Flow / Orca STT, Oct-Dec 2026)**. Voice dictation auto-applies sentence casing, standard contractions (`don't`, `it's`, `I'm`), and commas while preserving his exact spoken syntax.

| Metric | All (`N = 257`) | Hand-typed (`N = 236`) | Voice-dictated (`N = 21`) | Rule for Author / Unslop |
| --- | ---: | ---: | ---: | --- |
| Words / sentences | 12,985w / 1,036s | 11,592w / 944s | 1,393w / 92s | Ground voice targets in live ops/engineering prompts |
| Prompt length (med / mean / p90) | 40.0w / 50.5w / 83.8w | 39.5w / 49.1w / 82.0w | 60.0w / 66.3w / 113.0w | Match target surface floor (`>=150w` on Studio where allowed) |
| Sentence length (med / mean / stdev) | **10.0w / 12.5w / 9.6w** | **10.0w / 12.3w / 9.6w** | **14.0w / 15.1w / 9.4w** | High natural variance; break uniform 14-18w LLM runs |
| Sentence bands (`<=6w` / `7-15w` / `16w+`) | **28.8% / 42.2% / 29.1%** | **30.3% / 41.8% / 27.9%** | **13.0% / 45.7% / 41.3%** | Mix ~29% blunt fragments, ~42% medium lines, ~29% longer explanations |
| Em/en dashes | **0.0%** (0/257) | **0.0%** (0/236) | **0.0%** (0/21) | Hard zero; never emit em or en dashes |
| Intentional semicolons (`;`) | **0.0%** (0/257) | **0.0%** (0/236) | **0.0%** (0/21) | Hard zero *(2 raw `;` were QWERTY `wasn;t`/`wouldn;t` typos)* |
| Direct questions (`?`) | **51.0%** (0.87/prompt) | **51.7%** (0.90/prompt) | **42.9%** (0.52/prompt) | Primary signature; use blunt diagnostic or trade-off questions |
| Parenthetical asides `(...)` | **34.2%** (88/257) | **37.3%** (88/236) | 0.0% (0/21) | Inline clarifications or fallbacks (no fake inner spacing) |
| Inline ` + ` / ASCII `->` / spaced ` - ` | **11.7% / 4.7% / 1.9%** | **12.3% / 5.1% / 2.1%** | 4.8% / 0.0% / 0.0% | Prefer periods/commas/parens; `<=1` spaced ` - ` max |
| Topic-label colons (`X Agent:`) | **4.7%** (12/257) | **5.1%** (12/236) | 0.0% (0/21) | Ban mid-sentence LLM reveal colons (`Label: ...`, `Here's why:`) |
| Missing trailing punct / period (non-`?`) | **72.4% / 85.4%** | **74.6% / 88.9%** | 47.6% / 50.0% | Stop abruptly on the last concrete fact; zero wrap-up ceremony |
| Lowercase start / lowercase `i` (prompt) | **85.2% / 83.7%** | **92.8% / 95.0%** | **0.0% / 0.0%** | **Modality bridge:** agents use normal casing (71% synthetic-casual lowercase flagged) |
| Standard vs. dropped-apostrophe contractions | **9.7% vs. 37.7%** | **3.4% vs. 41.1%** | **81.0% vs. 0.0%** | Agents use real contractions (`don't`, `it's`, `I'm`), never fake `dont`/`cant` |

## 2. Opener, connector & vocabulary map

- **Top prompt openers:** `i` (26), `can` (16), `check` (12), `for` (11), `we` (10), `so` (10), `how` (8), `when` (5), `why` (5), `this` (5), `ok` (5), `lets` (4), `what` (4). Top 2-word openers: `can you` (13), `i want` (8), `i need` (6), `we have` (5), `this is` (4), `when i` (3), `check my` (3), `so i` (3), `i dont` (3), `how to` (3).
- **Top sentence-initial words (1,036 sentences):** `i` (72), `can` (46), `we` (43), `and` (33), `check` (23), `so` (22), `you` (22), `what` (21), `for` (20), `how` (20), `if` (16), `this` (16), `also` (14), `maybe` (12), `but` (12), `the` (12), `let` (11), `use` (11), `or` (10).
- **Spoken connectors & directives (% of prompts):** `and` (82%), `so` (27%), `or` (26%), `but` (20%), `now` (18%), `maybe` (11%), `also` (11%), `first` (10%), `then` (7%), `just` (6%); `check` (23%), `can you` (16%), `need to` (15%), `should be` (13%), `plan` (10%), `why` (9%), `want to` (8%), `can we` (7%), `how to` (7%).
- **Zero-occurrence AI-isms (0/257):** `delve`, `crucial`, `leverage`, `landscape`, `comprehensive`, `furthermore`, `moreover`, `additionally`, `ultimately`, `testament`, `seamless`, `robust`.
- **Modality bridge rule:** Mirror Max's blunt opening-prompt syntax, plain words, finite verbs, spoken `And`/`So`/`But`/`Also`/`Maybe` chaining, direct questions, and abrupt endings in his **voice-dictated clean-casing register** (normal capitalization + real contractions, zero planted typos, zero forced lowercase). Preserve Max's raw input verbatim under Rule 1 whenever he supplies it.

## 3. Ten verbatim agent-prompt samples (N = 257 corpus)

All 10 excerpts are copied character-for-character from local logs on `pro` (full metadata and trait breakdown in `human-typing-v2/references/max-voice-samples.md`):

1. **Debugging (`~/.codex/history.jsonl`, 2026-02-22, hand-typed, 60w, 7s):**
   > can you review the code.? we had around 10-12am a commit that broke recolring and changing shapes by pushing  firebase funions to prod. after that we were inspiral to fix it. not sure which commit worked now.  we are working on ai comands ( bulk and single ) like chaning shape color and content. we also did refactoring along the way. /review

2. **Resource triage (`orca/.../transcript.jsonl`, 2026-12-15, voice-dictated, 74w, 5s - clean-casing anchor):**
   > Can you check why Mini overwhelmed right now? Our automations should not hold the Chrome sessions running. If the task is performed, they should close out and I see they're running. Another thing is I can currently control the Mini because it's low on memory. So why and what other things we can move to keep RAM and to keep uh storage on Evo?Two things that you need to review one by one.

3. **Feature / UX (`~/.claude/history.jsonl`, 2026-09-16, hand-typed, 80w, 6s):**
   > for this course make sure video preloaded. every time i click on new video player collapses and its weird how i have to scroll up to bottmo every time. maybe list i have to click on will be smaller and scrollable? or split int toggble sections/modules? with another agent we should have property if video was watch and continue from where we stopped. so at the end we can give certificate if video wa fully watched and not skipped.

4. **Auth / Env spec (`~/.hermes/.hermes_history`, 2026-05-12, hand-typed, 70w, 10s):**
   > database url is empty should be populated in .env so i can test data. its only my test data now. later once we slace ill change it. there should be login/ button on hero page if logged in that should be dashboard button. user only sees his data dashboard. admin - me can now see everything. thats not implemented. similar to social poster app auth. implement what we talked about. /goal

5. **Blunt critique (`~/.hermes/.hermes_history`, 2026-05-16, hand-typed, 25w, 4s):**
   > this is terrible. too many things. why use bot hslack discord and matrix? we already set up matrix and you still didnt invite agents there.

6. **Prod-parity pushback (`~/.hermes/.hermes_history`, 2026-08-16, hand-typed, 62w, 7s):**
   > which flow we use at ai math tutor? how similar the steps? yes for every line of code we add we need unit tests and e2e. for now our golden paths dont really work. lets work on those. what improvements we can make? like logic you shared seems ok but when we get to prod its not really workings the same way

7. **Architecture plan (`~/.codex/history.jsonl`, 2026-04-08, hand-typed, 83w, 6s):**
   > how are we going to keep this system in tact? we need to see our progress ( dashboard with website for us, and product for users ) dashboard shows feature ( folder-> and visual representation of planning presearch  like in chatbox per featreu we are building with readme.md and tasks.md plans folder. tasks have ts owner name  let me know what i forgot. each feature also has knowledbge. it should be easi for anyone to come and pick up smth we missed.  plan first

8. **Trade-off question (`~/.codex/history.jsonl`, 2026-04-27, hand-typed, 41w, 4s):**
   > so this repo is on railway of my friend and i do prs to it. but i want to host it on my coolify. so what do i need to do? create another repo or there is a simple way forward?

9. **Ops directive (`~/.claude/history.jsonl`, 2026-10-14, hand-typed, 47w, 5s):**
   > check why smm agent article fail? we have to ship 1 article a week for our websites. is this working? if not identify not either revert to working one or fix wwith changes that are deployed. verify  aritlce actually posted this week ( post if not  via automation )

10. **155w multi-part handoff (`~/.claude/projects/*/*.jsonl`, 2026-12-10, hand-typed, 155w, 14s):**
    > need to review articles for medium ( pipiline ) report. when last article will be posted whats in the queu,u. notion updated? articles recive auto replies? lots new articles in the youtube playlist lets start schedulign a few more. also need ot review pipiline and maybe improve it? now we have gemini sub so we can generate images there. mayeb you can prioritize in time what should go first for the list what can go last. articles should be reposted on x and linekd in . do they? pelase review everythign and find easy wins. we also have gemini 4 it has good taste in article to review so maybe pipilien might change a bit can use websearch to find what people say on x and reddit about strength of these models. latest stable releases were now so let try to build another stable one. make sure to add deterministic checks instead of rules and coments everywhere
