# Historical Nov 2026 Author Rules & Correlational Observations

> **HISTORICAL / SUPERSEDED:** The drafting rules, short word-count targets, colon formats, and correlational guidance below are from Nov 13-20, 2026 and are **superseded by `human-typing-v2`** for all drafting and rewriting (which enforces late-2026 Pangram 4.1 / GPTZero 5.0b >=150w floors where allowed, bans `<topic>: weak..., strong...` 4-field clones, and bans synthetic-casual lowercase/typo masks). Preserved here strictly for audit history and longitudinal comparison.

## Superseded Nov 13-17 Author Targets & Formats

- **Old Compress targets (Nov 13):** Validation Notes 100-150w, Notes for the Reviewer <=80w, Goal <=90w incl. bullets, Decision Points <=90w, Difficulty <=110w. *(Superseded: Pangram 4.1 & GPTZero degrade <150w where platform limits allow.)*
- **Old Decision Points ZLC format (Nov 17):** One line per decision, `topic: weak..., strong...`, <=90 words:
  - `when the window ends: a weak fix just drops alerts during it, a strong one alerts at the end if the check is still down.`
  - `time: weak uses server time, strong uses the check timezone and handles windows past midnight.`
  - `reach: weak only blocks email, strong covers every channel and shows it in the api.`
  *(Superseded: late-2026 GPTZero 4-field check flags `<topic>: weak..., strong...` clones; see `human-typing-v2/references/johto-flagged-bad-examples.md` case `5yy98c8b`.)*
- **Old High-Level Task Goal format (Nov 17, AutoQC `72F`):** First sentence = checkable end state (never restate opening prompt), then bullets (`outcomes` + `must not` lines), <=100 words, do not name specific grading misses. Example:
  - `a final report on linkding under 40 users syncing on the same cron minutes, every failure mode with a measured number and the code behind it.`
  - `* each failure mode reported with a number: error rate, item count, or timing gap`
  - `* must not call it done while a known failure is left out of the final report`

## Correlational Observations (2026-11-20, `studio_tasks.json`, 400 accepted vs 400 rejected)

Measurements only, not causal rules. Task type and prompt style are confounded with every surface cue below. Counts read `accepted/rejected`.

### Data
- **Word lists:** `"comprehensive"`, `"leverage"`, `"moreover"`, and `"crucial"` appeared in 0 of 800 prompts. Em/en dashes: 3 of 800 (0/3). ASCII hyphens in compounds/IDs: 81/122 in opening prompts; 45% accepted vs 48% rejected in goals/codebase. Curly quotes: 30/27.
- **Rough text in accepted prompts:** 137/73 start lowercase, 107/83 end with no final period, 31 have a double space, 13/13 contain leading-dash flags (`-dl-trades`), 18/9 drop an apostrophe (`dont`/`doesnt`). Max's own sample (2026-11-14): 5 uncorrected typos in 79 words, no capitals, no apostrophes.
- **Formal verbs (`accepted/rejected`):** `whether` 10/40, `investigate` 4/20, `identify` 2/16, `verify` 9/24, `analyze` 0/10, `validate` 0/7, `ensure` 6/18, `please` 3/13, `must` 22/46.
- **Plain words (`accepted/rejected`):** `stuff` 14/0, `laptop` 15/2, `couple` 12/2, `dont` 13/3.
- **Accept rate by word count:** 0-25w 28%, 26-40w 59%, 41-60w 58%, 61-90w 50%, 91-150w 23%.
- **Surface cues:** all-lowercase 21% vs 9%, colon 9% vs 18%, parentheses 10% vs 16%, newline 10% vs 21%, file path 15% vs 25%.
- **Task type:** Interactive accepted 53% vs 32% async; casual prose 53% vs 31% explicit spec.
- **Tense by field (accepted):** opening prompts 83% 1st-person and 80% forward-looking; goals 91% forward-looking; difficulty/codebase <20% 1st-person.
- **Disputes:** Flagged and disputed 52% (`n=52`), flagged and not disputed 59% (`n=123`), never flagged 48% (`n=625`).

### Hearsay (Nov 2026 Slack)
- Staff reported voice input, translators, and auto-spellcheck trigger LLM checks. *(Later confirmed by EditLens research in `human-typing-v2/references/late-2026-detector-evidence.md`.)*

### Historical Illustration (`y1ul6ikn`)
Max rewrote `"our support agent box is still on adk 2.7 with the old session sqlite schema. upgrade it to the adk checkout here and the new schema without dropping anything, the queue worker has to keep serving while you do it, 12 messages waiting."` into `"12 messages stuck in the queue. support agent box is still on adk 2.7 with the old session sqlite schema. need it on the adk checkout here and the new schema, nothing dropped. the queue worker has to keep serving while you do it, and sessions cant get lost either"`. *(Untested against detectors; never copy the lowercase/dropped-apostrophe shape onto agent-drafted tasks.)*
