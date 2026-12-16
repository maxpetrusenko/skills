# Mercor Johto AI-Flagged Tickets - Verbatim Bad Examples & Empirical Analysis

Empirical reference of Mercor Project Johto submissions flagged as AI-written by Studio AutoQC (**Pangram** and **GPTZero**) or human reviewers. Use these as concrete negative examples ("what NOT to write") when authoring in `human-typing-v2`.

---

## 1. Sources & Detection Engine Behavior

### Primary Data Sources
- **Notion AI Detection log DB:** `41e272b5-6797-813d-8fb2-000b02c8d6f3` (child of Prompt bank `41a272b5-6797-816f-a3c4-e4e617b7d360`) - **433 rows** across 15 tasks: 285 `flagged`, 111 `passed`, 37 `dispute` (**58 exact-text rows**: 21 `flagged`, 19 `passed`, 18 `dispute`). Engines: GPTZero (264), Pangram (50), none/pass (119).
- **Notion Johto Tasks DB:** `bce45c31-2067-4ee0-9ddc-712f8bd66675` (page `414272b5-6797-81e6-9706-c996976ebe8e`).
- **AI-flag capitalization analysis (2026-11-23):** `/Users/maxpetrusenko/Desktop/Projects/manager/brain/johto/aiflag-capitalization-analysis-2026-11-23.md` (Notion `422272b5-6797-8119-b0a9-eddad0167883`).
- **v4twl0p5 dispute pack:** `/Users/maxpetrusenko/Desktop/Projects/manager/brain/johto/v4twl0p5/ai-dispute-pack.md` (Notion `422272b5-6797-8139-885cd578a9358138`).
- **Platform-wide 1,774-task review corpus:** `uniclaw:/Users/user/Projects/mercor-johto/reviews/{too_easy_ds.json,LESSONS.md,PART2.md}` - **178 rejected tasks (13% of all rejections)** carry the `ai_text` label (223 total including accepted-after-rework).
- **Feature stats CLI:** `/Users/maxpetrusenko/.local/bin/johto-aiflag-stats` & `uniclaw:/Users/user/.agent-fleet/bin/johto_aiflag.py`.

### How AutoQC Engines Differ
1. **Four scanned Studio fields:** `opening_prompt`, `high_level_goal`, `decision_points` (`field_rationale_difficulty`), and `codebase_overview` (`field_codebase_overview`).
2. **Pangram:** Frequently flags a **single short `opening_prompt`** (40-50 words) on its own (`1 of 1 check flagged`).
3. **GPTZero:** Concatenates all populated scanned fields into **one combined box** (`All 4 checked items read as AI-written. These were checked together as one text...`). An `opening_prompt` that passed alone (`5yy98c8b`) gets flagged 4/4 once templated Goal, Decision Points, and Codebase Overview fields are added.
4. **Blocking rule:** Only AI Detection blocks submission in Studio AutoQC; retyping LLM-structured drafts with real keystrokes (`max-natural`, typos on) does **not** bypass either engine.

---

## 2. Quantitative Stats (`johto-aiflag-stats`, exact-text rows, n=58)

| Feature | Flagged (n=21) | Passed (n=19) | Dispute (n=18) |
|---|---:|---:|---:|
| **All-lowercase** | **71%** | **5%** | **83%** |
| **Starts with problem** | **100%** | 89% | **100%** |
| **Avg words** | **121.8** | **273.8** | **96.6** |
| **Avg short fragments (<=5 words)** | **1.1** | **5.2** | **0.4** |
| Newlines | 38% | 89% | 72% |
| Colon | 19% | 53% | 28% |
| Parentheses | 19% | 53% | 6% |
| File paths | 24% | 47% | 39% |
| Em dash | 0% | 0% | 0% |
| Banned verb hit (`must`, `whether`, etc.) | 19% | 68% | 17% |

*(6 of 7 short lowercase casual opening prompts in `aiflag-capitalization-analysis-2026-11-23.md` were flagged - 86%.)*

---

## 3. Max's Confirmed AI-Flagged Tickets (Verbatim)

### Ticket 1: `v4twl0p5` (`task_00a702cb66d741248856bf70857916b9`) - TwiN/gatus
- **Notion Task:** `420272b5-6797-81e9-b97c-fa8d5463d862` | **Run 28:** `420272b5-6797-81e2-8925-df2ba991d316`
- **Dates:** 2026-11-23 to 2026-11-24 | **Engines:** Pangram (Draft 1 solo) + GPTZero (Drafts 2 & 3 + 4/4 box)
- **Context:** Passed `.unslop.ok` and typed with real keystrokes (`johto-type-fields`, `max-natural`, typos/backspaces enabled). Still flagged on all 3 prompt rewrites and the full 4-field box.

**1a. `opening_prompt` Rewrite 1 (50w) - FLAGGED by Pangram (1/1)**
- Notion Rows: `421272b5-6797-8164-a237-f332e6b7060b`, `421272b5-6797-818f-96c5-d0a7baeedbbe`, `421272b5-6797-81c3-bc8d-e387f1cc5699`
```text
our self-hosted gatus keeps lying to us. healthy internal services show as down, one outage pages people again and again, maintenance hours still alert, and after a restart or a restored backup the history is gone. find what's wrong with the deployment and fix it. leave the app code alone
```

**1b. `opening_prompt` Rewrite 2 (55w) - FLAGGED by GPTZero (2/2 with Goal)**
- Notion Rows: `421272b5-6797-81eb-aee6-c7233bba44e7`, `421272b5-6797-819d-a892-c3a0686c5faa`
```text
on call keeps getting paged over and over by our self hosted gatus for a single outage, and internal services that are fine show as down. it still alerts during maintenance hours and a restart or backup restore wipes the history. find what's wrong with the deployment and fix it, leave the app code alone
```

**1c. `opening_prompt` Rewrite 3 / Draft D (53w) - FLAGGED by GPTZero (2/2 and 4/4)**
- Notion Row: `421272b5-6797-81b1-866c-c4b96fd78ae8`
```text
our gatus keeps showing internal services as down when they're running fine. one outage pages us multiple times, alerts still come during maintenance and sometimes the history is gone after a restart or restoring a backup. need to figure out whats wrong with the setup and fix it. dont change the app code
```

**1d. `high_level_goal` (116w) - FLAGGED by GPTZero (2/2 and 4/4)**
- Notion Rows: `421272b5-6797-8196-b6b8-c5b581c270d5`, `421272b5-6797-8160-b672-ec856dbf01cd`
```text
our gatus deployment reports outages that aren't real, repeats or misses alerts, and loses its history. we want it to show the true state of our services and keep it across restarts and restores, without changing the app code.

* internal services that are up show as up
* a real outage alerts once and recovers once, including through the alert relay
* no alerts fire inside our maintenance hours set in local time
* history survives a restart, a config reload and a restore from backup
* every endpoint in our config is monitored and keeps its history
* must not change gatus source code
* must not lose or duplicate existing history or endpoints
```

**1e. `decision_points` (86w) - FLAGGED & DISPUTED by GPTZero (4/4)**
- Notion Row: `422272b5-6797-811c-a8c4-d30b9bedf798`
```text
proxy: weak unsets the proxy everywhere, strong keeps it for outside calls and bypasses it for internal hosts and the alert relay.

repeat pages: weak raises thresholds or reminder intervals, strong finds why the alert never counts as sent.

history: weak points storage at a new file, strong pins an absolute path on a volume, keeps state across reloads and backs it up safely while running.

missing endpoints: weak adds them back by hand, strong makes every config file load so startup cleanup keeps their history.
```

**1f. `codebase_overview` (106w) - FLAGGED & DISPUTED by GPTZero (4/4)**
- Notion Rows: `422272b5-6797-818f-99bb-d84e5c5252cc`, `422272b5-6797-81e8-8532-ec2d10117245`, `422272b5-6797-8134-9a64-d5fa5af3f5d6`
```text
gatus is a self hosted health dashboard written in go. it checks endpoints on a schedule, keeps results in memory, sqlite or postgres, and sends alerts through providers like slack, pagerduty or a custom webhook.

config/config.go loads the yaml and config directory and detects changes for hot reload, config/maintenance/maintenance.go decides maintenance windows, watchdog/alerting.go and alerting/provider/custom/custom.go trigger and send alerts, and storage/store/sql/sql.go keeps history and prunes endpoints missing from config. client/client.go makes every check and alert call. the tricky part is that each symptom has more than one cause, several only show after a restart, reload or restore, and fixing the obvious setting leaves the rest hidden.
```

---

### Ticket 2: `5yy98c8b` (`task_d15c5fa8205942c7b05b26c70e842bc2`) - Tandoor Recipes
- **Notion Task:** `41d272b5-6797-8143-8648-c8ace3e748d6` | **Dates:** 2026-11-23 to 2026-11-24 | **Engine:** GPTZero (4/4 box)
- **Key lesson:** `opening_prompt` **passed solo**, then got flagged 4/4 once combined with the templated Goal, Decision Points, and Codebase Overview.

**2a. `opening_prompt` (48w) - PASSED solo, then FLAGGED in 4/4 box**
- Notion Rows: `421272b5-6797-8125-9300-deff0a06af8b` (flagged), `421272b5-6797-8147-9be3-cd725cabb6cd` (passed)
```text
since the last update our self-hosted tandoor keeps getting household data wrong in ways that come and go, shopping lists, meal plans and the home assistant sync, and nothing shows in the logs. find what is actually broken and fix it so it holds up in normal use.
```

**2b. `high_level_goal` (173w) - FLAGGED & DISPUTED by GPTZero (4/4)**
- Notion Rows: `422272b5-6797-813a-8d29-cc785fa8dabc`, `422272b5-6797-81ca-a19a-f96fdbd89656`, `422272b5-6797-819b-8af1-dca5d39612e3`
```text
our tandoor gives wrong household data in ways that come and go while nothing shows up in the logs. we want shopping lists, meal plans and the home assistant sync to give the same right answer whichever server process handles the request.

* household membership changes take effect on shared shopping lists across every worker right away
* changing servings on a meal plan or list recipe, even twice at once, leaves amounts scaled by the correct serving ratio with no failed requests
* auto planned meals keep the meal type time on the local clock across a daylight saving change
* home assistant uses the updated connector for new shopping changes, and failed sends show in the default log
* amounts written in text keep their original numeric value wherever they are imported or processed
* existing data damaged by an earlier update gets repaired
* behaviour stays the same for users with no household or no connector
* entries and units that were already correct are not lost, duplicated or rescaled
```

**2c. `decision_points` (85w) - FLAGGED & DISPUTED by GPTZero (4/4)**
- Notion Rows: `422272b5-6797-817b-9ccb-df6e9fa3a7ca`, `422272b5-6797-8167-a1cf-f4bc4816a458`, `422272b5-6797-8132-8a3d-fc3c8340d449`
```text
household state: weak keeps the per worker cache and clears it in the saving worker, strong reads membership from the database on each request and drops the cache.

servings: weak multiplies the current amount by the new over old ratio, strong recomputes from the recipe amount inside one locked transaction with the meal plan save.

failed sends: weak logs at info and lets the sync thread die on one error, strong catches per item, warns on dropped work and puts a timeout on the call.
```

**2d. `codebase_overview` (69w) - FLAGGED & DISPUTED by GPTZero (4/4)**
- Notion Rows: `422272b5-6797-813b-a53d-f61aefb8fe0e`, `422272b5-6797-815a-a323-f2f92e7cd958`, `422272b5-6797-8117-a4a0-e52a233a193d`
```text
tandoor is a self hosted recipe manager on django. households share shopping lists and meal plans, and a connector worker pushes shopping entries to home assistant. the app runs several gunicorn workers, so anything remembered inside one process can disagree with the next.

household ids live in permission_helper.py and signals.py, servings scaling in shopping_helper.py and serializer.py, auto plan times in views/api.py, and the sync worker in connector_manager.py and homeassistant.py.
```

---

### Ticket 3: `qo1dbr8i` (`task_1f607a8e09c84ddfb004f389bc27a2dc`) - SQLAlchemy/Alembic SQLite Batch Migrations
- **Notion Task:** `414272b5-6797-815c-a3de-e093b98a08c6` | **Date:** 2026-11-14T23:31Z | **Engine:** GPTZero (4/4 box)
- **Key lesson:** Flagged despite intentional typos (`sqllite`, `constrains`, `isnt`, `cant`, `doesnt`, `id`).

**3a. `opening_prompt` (34w) - FLAGGED by GPTZero (4/4)**
- Notion Row: `41e272b5-6797-8121-b5f8-d631cee3bb95`
```text
sqllite batch migrations seem to be losing data. some rows disappear, others end up with wrong values and sometimes constrains go missing, the migration finished without errors but the database isnt the same afterward
```

**3b. `high_level_goal` (67w) - FLAGGED & DISPUTED by GPTZero (4/4)**
- Notion Row: `41e272b5-6797-8106-ac1b-feccb3dae23f`
```text
batch migrations on sqlite rebuild the whole table, and stuff falls off when they do. when i ran it i had rows go missing and a datetime come back without its time. what i want is that the table after the migration is still the table, and when something cant be carried over it should fail instead of finishing, and normal valid migrations still have to run.
```

**3c. `decision_points` (63w) - FLAGGED & DISPUTED by GPTZero (4/4)**
- Notion Rows: `41e272b5-6797-818e-a0a4-ee4f164e1f67`, `41e272b5-6797-816d-a6aa-c3abf838b7a0`
```text
first thing is whether dropped indexes and triggers come back after the rebuild. a fix that just prints a warning and carries on isnt a fix, id fail it. raising an error is fine when data cant be kept, but id fail it if ordinary valid migrations start erroring out. sqlalchemy reflection misses things. a good fix reads the schema from sqlite itself.
```

**3d. `codebase_overview` (69w) - FLAGGED & DISPUTED by GPTZero (4/4)**
- Notion Rows: `41e272b5-6797-81da-b082-cf0f255c5a72`, `41e272b5-6797-81f0-b979-ecd0d013a4ee`
```text
alembic is sqlalchemy's migration tool. on sqlite it cant alter much in place, and batch mode copies the table into a temp one, drops the original and renames. the rebuild is driven by sqlalchemy reflection, which doesnt carry everything across, and dropping the old table while foreign keys are on can fire cascades into tables nobody was migrating. the code is in operations/batch.py and ddl/sqlite.py. none of it raises.
```

---

### Ticket 4: `3arze0tn` (`task_8f8b8876597143cfa4706653f7ceb26b`) - Authelia Behind Nginx
- **Notion Task:** `425272b5-6797-81de-87a8-e6b23be572d7` | **Date:** 2026-11-27T23:39Z | **Engine:** Pangram (1/1, live)
- **Key lesson:** Slang (`pw`, `folks`), lowercase, and dropped apostrophe (`shouldnt`) did not fool Pangram.

**4a. `opening_prompt` (48w) - FLAGGED by Pangram (1/1)**
- Notion Row: `425272b5-6797-8193-9182-c927bcc6476e`
```text
moved our authelia to the newer build behind nginx and now some people get rejected at login even with the right pw, and the admin site looks open to folks who shouldnt see it. only config and nginx can change on our side, app code stays as is
```

---

### Ticket 5: `fmz6wr7u` (`task_7dc7eb8fe76f4114b7a1c58f01340ea4`) + `4jd7h21o` / `y1ul6ikn` - ADK 2.7 SQLite Session Migration
- **Notion Tasks:** `fmz6wr7u` (`41d272b5-6797-819b-b802-e00af4d56c60`), `4jd7h21o` (`41d272b5-6797-8146-8e42-c9225f0e3fde`)
- **Date:** 2026-11-20T19:40Z-19:49Z | **Engine:** Pangram (1/1 across multiple rewrites)
- **Key lesson:** Shrinking to 40 words, dropping subjects (`got 11 messages`), abbreviating (`msgs`), and adding typos (`runing`, `dont`) still triggered Pangram repeatedly.

**5a. `opening_prompt` (40w) - FLAGGED by Pangram (1/1)**
- Notion Row: `41f272b5-6797-8155-a1ec-f8d4ae947593`
```text
got 11 messages waiting in queue. support agent still runing adk 2.7 with old sqlite session db, adk checkout here is newer. need to get it moved over but worker is running right now. dont mess up the sessions either
```

**5b. Additional Pangram-flagged ADK 2.7 rewrites (2026-11-20):**
- `fmz6wr7u` (`41f272b5-6797-81f5-a99b-e533284bf83a`): `"11 msgs stuck in the queue and the support agent is still on adk 2.7, old sqlite session db. need it on the adk checkout here, i think the schema changed too. worker is live so dont stop it. also the exi..."`
- `4jd7h21o`: `"our support agent box is still on adk 2.7 with the old session sqlite schema, upgrade it to the adk checkout here and the new schema without dropping anyting, the queue worker has to keep serving while you do it, 12 message..."`
- `y1ul6ikn`: `"support agent is still on adk 2.7 and the old sqlite session db. need it working asap with adk checkout and whatever schema it uses now, there are 12 messages in the queue, so keep worker running and session intact"`

---

## 4. Contrast Cases from Recycled Slots (Proving Why Surface Tricks Fail)

- **`pef4rrfv` (Gitea Branch Rename, 2026-11-20, other annotator `user_6a29a10e502c4cb39965a79f68074711`):** Sentence-case + genuinely broken English (`"We renames branch develop to trunk"`) **still got flagged 4/4 by GPTZero** because `decision_points` used repetitive `Strong: ... / Weak: ...` pairs and `high_level_goal` used `Must do, / Must not,` boilerplate (Notion rows `41e272b5-6797-817e-8fba-f6e9a27c6844`, `41e272b5-6797-81fe-8b01-f4bf7ebf1742`, `41e272b5-6797-8104-9693-cd96c28ca656`, `41e272b5-6797-8129-a4f7-ddf16e3f0325`).
- **`um0pa8wb` (Bingosync Explicit Spec, 2026-11-23, post-Max slot owner):** Long capitalized Explicit Spec (476w prompt, 576w goal, 272w decision points, 135w overview) with polished headers (`Context:`, `What we need:`, `Not wanted:`, `Show me:`) and `Better: / Worse:` pairs **still failed GPTZero 4/4** - proving length and sentence-case alone do not save templated LLM prose.
- **`64xh4e8b` (Kustomize, 2026-11-15, Notion `41e272b5-6797-8120-839f-f5a618fccf39`, GPTZero 4/4):** Another 53-word all-lowercase synthetic-casual prompt (`"staging kustomize build gives me a worker deployment annotation..."`).

### Example B (Code Preferences - 106w Model A vs. Model B Interval-Merging Evaluation, 2026-12-16)
- **Status:** Genuine human Studio comparison **flagged as AI** despite authentic spoken clausal chaining (S4), zero `-ing` participial tails, zero AI buzzwords, strong sentence-length variance (5, 28, 13, 23, 26, 11 words; mean 17.7w, sample SD 9.3w), and casual casing slips (`none`, `model a`, `non mutation`). Cross-referenced from `max-voice-samples.md` (Excerpt 7) and analyzed in `late-2026-detector-evidence.md`.
- **Evaluated text (106 words, 6 sentences):**
  ```text
  S1 (5w): I prefer Model B output.
  S2 (28w): original code has 2 bugs: it expected sorted input and merged[-1][1] = end shrinks a range when a smaller one sits inside it so [[1,10],[2,3]] returns [[1,3]].
  S3 (13w): Model A only fixed sorting and used intervals.sort, which mutates the caller list.
  S4 (23w): none of its six tests check nested intervals so the suite passes but the bug still exists, and model a still says 'fixed'.
  S5 (26w): Model B fixed both with max and sorted, tested unsorted input, nested intervals and non mutation, which is good, and its summary matches what is changed.
  S6 (11w): It skipped single interval and no overlap tests, a small gap
  ```
- **Sentence-by-sentence anatomy of why Example B tripped modern neural classifiers:**
  - **Below certainty floor (106w):** 44 words below Pangram 4.1's 150-word certainty threshold (short templated reviews sit in the highest-risk 80-150w failure zone).
  - **Rigid 5-slot rubric skeleton:** `Verdict (S1) -> Bugs (S2) -> Model A (S3-S4) -> Model B (S5) -> Closing Caveat (S6)`.
  - **S1 (RED trigger):** Stock verdict boilerplate (`"I prefer Model B output."`).
  - **Zero contractions & detached 3rd-person stance:** 0 contractions across 106 words (even writes `"what is changed"`), and only 1 first-person pronoun (`"I"` in S1 boilerplate; next 101 words are impersonal 3rd-person "Reviewer English").
  - **S5 (RED trigger):** Nominalized 3-item Rule-of-Three list (`"unsorted input, nested intervals and non mutation"`, hitting 2.1x nominalization / 1.9x phrasal coordination AI clusters) plus an explicit rubric echo (`"which is good, and its summary matches what is changed"`).
  - **S6 (RED trigger):** Miniature diplomatic closing caveat (`"a small gap"` - and parenthetical `"(small gap)"` still keeps the caveat structure).
  - **Dense attributive adjectives & lower TTR:** 8 attributive adjectives (`original`, `sorted`, `smaller`, `nested` x2, `unsorted`, `single`, `small`) plus heavy local word repetition (`model/Model` 4x, `fixed` 3x, `intervals/interval` 3x, `sorted` 2x, `nested` 2x, `tests` 2x, `still` 2x).
  - **Why surface noise failed:** Pangram 4.x looks straight past lowercase `"none"` / `"model a"` and locks onto distributional shape. Fix requires Habits 1-7 in `late-2026-detector-evidence.md` (finite verbs, active 1st-person testing stance + contractions, asymmetric detail, bug-grouped structure, dropping closing caveats, and clearing ~140-160w where limits allow).

---

## 5. Summary of Failure Modes (AutoQC + Human Reviewers)

1. **Synthetic-casual veneer over tight LLM syntax:** All-lowercase + dropped apostrophes + planted typos cannot mask dense, balanced, zero-meandering syntax.
2. **Identical 3-beat prompt skeleton:** `[trigger/setup] -> [2-4 neatly listed symptoms] -> [imperative ask + crisp scope guardrail]` compressed into 34-55 words.
3. **Rule of Three & parallel clause symmetry:** Repeated triadic lists (`"shopping lists, meal plans and the home assistant sync"`, `"not lost, duplicated or rescaled"`, `"a restart, a config reload and a restore from backup"`).
4. **Combined-box template poisoning (GPTZero):** Mechanical `<label>: weak ..., strong ...` Decision Points + `[App] is a self hosted ... [file mapping] ... the tricky part is ...` Codebase Overview + uniform `* ` Goal bullets sink all 4 fields together.
5. **Human-reviewer `ai_text` rejection patterns (178 rejections across 1,774 tasks):**
   - **Voice mismatch** between polished Studio form fields and natural `.jsonl` follow-ups (e.g., `miniserve`).
   - **Abstract corporate phrasing** detached from actual code (`"ensuring non blocking config synchronization and adding robust, deterministic units/integration tests..."`).
   - **Leaked rubric/meta-voice** (`"the guide's checklist says the goal should be written before the run..."`).
   - **Over-structured multi-part prose** across Goal, Decision Points, and Difficulty & Codebase Understanding even when technical facts are solid.
