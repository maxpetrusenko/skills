---
name: human-typing-v2
description: Use when drafting, rewriting, or de-AI-ing prose in a direct, pragmatic senior-engineer voice to avoid Pangram and GPTZero AI detection flags on multi-field web forms, technical replies, and short notes. Upgrades the Author stage only; pair with human-typing v1 for Enter and Verify keystroke execution.
version: 2.0.0
metadata:
  hermes:
    tags: [writing, human-voice, anti-ai-detection, pangram, gptzero, author-stage, prompt-template]
    related_skills: [writing-studio, human-typing, unslop, humanizer]
---

> Part of the writing family. Routing, shared house rules, and conflict priority live in `writing-studio`; use it first when unsure.

# Human Typing v2 (Author Stage: Pragmatic Engineer Voice & Anti-Detection)

## Overview & Boundary with `human-typing` v1

Upgrades the **Author** stage only: drafts and strips prose in an unadorned engineering voice so multi-field form submissions and technical notes avoid Pangram and GPTZero flags.

- **Owned by `human-typing-v2` (Author):** voice anchors, banned AIisms, classifier failure traps, Two-Pass Draft & Strip, OpenAI-compatible API and local LLM sampling tweaks, copy-paste prompts, pre-approval checklist.
- **Owned by `human-typing` v1 (Enter & Verify):** UI field focus, calibrated WPM keystroke typing, span-level field edits, explicit approval gating, read-back verification.
- **Rule 1 (Hard Override):** Keep the human author's own wording and facts; default to light cleanup unless full rewrites are requested. Never plant fake typos, forced lowercase, or artificial grammar errors.
- **Counter-triggers:** `human-typing` v1 (keystroke entry), `unslop` + editorial framework (long-form essays), `natural-voice` (spoken TTS scripts).
- **No patchwriting / pollution:** Never lightly edit AI prose to mimic human text; even ~20% AI phrasing pollutes Pangram's 512-token windows. Draft fresh from raw bullet facts or keep raw human text verbatim (Rule 1).
- **Strict human-only evaluation boundary:** On portals that prohibit AI drafting, speech-to-text, or grammar rewriters, agents never draft essays or paste/type into form boxes; output raw verified facts and checklists only.

---

## 1. Core Prompting Techniques

### Pillar 1: Few-Shot Style Anchors (Highest Impact)

Feed real pragmatic-engineer samples first; concrete rhythm beats abstract rules. Full 6-sample archive: [references/voice-samples.md](references/voice-samples.md) (copy-paste anchors in Section 3).

- **Workflow planning:** `"Prompts matter less than a clear spec. Write the plan first, read it twice, and cut anything vague before handing it to a model. If you use sub-agents, give them scoped rules too. No contradictions."`
- **Metric evaluation:** `"I tracked false positives manually at first. Started around 55% accuracy, which was terrible, then reached 91% after tuning the AST rules for three weeks. Did the patch fix the failing test? Yes or no. Refactor checks were trickier - I had to run the full suite after every change..."`
- **Urgent bug triage:** `"14 webhooks stuck in the retry queue. Billing worker is still running the old v2 payload parser against the updated sqlite table, so new events drop silently. Move it to the current parser without pausing active deliveries, and keep existing retry timestamps intact."`

**Voice signature:** Verdict, symptom, or number in sentence 1 (zero warm-up). Burstiness mixing 2-5w fragments (`"Yes or no."`, `"No contradictions."`) with 15-25w sentences. Real contractions (`don't`, `it's`, `I'd`), natural conjunction openers (`And`, `But`, `So`), plain verbs (`stuck`, `trickier`, `terrible`). Spaced ASCII ` - `, **never** em-dashes (`—`). Normal casing (unless keeping raw human lowercase input) - **never** synthetic all-lowercase over polished LLM grammar.

### Pillar 2: Negative Constraints (Banned AIisms & Classifier Traps)

**Classic AI tells to ban:**
- Cliche transitions: `Furthermore`, `Moreover`, `In addition`, `In conclusion`, `Ultimately`, `Overall`, `That said`.
- Buzzwords: `delve`, `tapestry`, `testament`, `landscape`, `underscore`, `crucial`, `foster`, `comprehensive`, `leverage`, `robust`, `seamless`, `dive into`.
- Formulaic structures: `It's not just X, it's Y`, Rule-of-Three / adjective triplets, neat summary wrap-up paragraphs, em-dashes (`—`), bullet lists where short plain prose fits better.

**Empirical classifier traps (`n=58` audit across Pangram and GPTZero):**
Full anonymized dataset and stats: [references/flagged-anti-patterns.md](references/flagged-anti-patterns.md).
1. **"Synthetic casual" mask:** Forced all-lowercase + dropped apostrophes (`dont`, `cant`, `shouldnt`) + planted typos (`sqllite`, `runing`) over smooth LLM syntax fails hard (**71% of flagged rows all-lowercase vs 5% passed**, `n=58`).
2. **Zero burstiness / fragments:** Flagged drafts averaged **1.1 short fragments (<=5w)** vs **5.2** in passed submissions.
3. **Identical 3-beat prompt arc:** `[setup] -> [2-4 symmetrical symptoms] -> [imperative ask + crisp scope guardrail]` in 35-55 dense words triggers Pangram on single short fields.
4. **Multi-field template uniformity (GPTZero combined box):** GPTZero evaluates all populated form fields concatenated into one text block. Even when an opening prompt passes alone, pairing it with cloned `<topic>: weak..., strong...` decision criteria and `[Service] is a self hosted... the tricky part is...` overviews sinks all fields together.

**BAD (AI-flagged synthetic example) #1 - Lowercase 3-beat prompt (49w, Pangram 1/1):**
```text
our webhook relay keeps dropping internal events. healthy endpoints get marked unreachable, single timeouts page on-call four times in a row, maintenance windows still fire alerts, and restarting the process wipes retry state. find what is broken in the deployment and fix it. leave app code untouched
```
*Why flagged:* Synthetic all-lowercase mask over balanced LLM syntax; rigid 3-beat arc with 4 parallel symptoms in one even sentence; zero meandering.

**BAD (AI-flagged synthetic example) #2 - Cloned `<topic>: weak..., strong...` Decision Points (GPTZero combined box):**
```text
cache invalidation: weak keeps an in-memory map per worker and clears it locally, strong reads version keys from shared storage on each lookup.
batch sizing: weak retries the whole payload array with static backoff, strong splits oversized batches inside one bounded transaction.
error logging: weak logs timeouts at debug and lets the worker exit, strong catches transient failures per item and emits a warning metric.
```
*Why flagged:* Uniform `<topic>: weak..., strong...` triad repeated line after line, poisoning the combined multi-field classifier score alongside templated service overviews.

### Pillar 3: Burstiness & Rhythm

- Mix 2-6 word fragments with 15-25 word natural sentences.
- Start occasional sentences with `And`, `But`, `So`. Use real contractions (`don't`, `it's`, `we're`, `didn't`).
- Break parallel lists asymmetrically; vary sentence openings and rhythm across every field in a multi-box form.

### Pillar 4: Concrete Specificity

- Replace vague abstractions (`robust`, `reliability`, `edge cases`) with exact numbers, file/function names, commands, and observable failures (`14 webhooks stuck`, `91%`, `retry_worker.py`, `returns 429`).
- State direct trade-offs and plain verdicts instead of hedging both sides.

---

## 2. Workflow Combinations

### Two-Pass Draft & Strip

1. **Pass 1 (Draft):** Primary LLM using the Copy-Paste System Prompt + 3 voice anchors + negative anti-pattern examples. Nail every technical fact and natural cadence.
2. **Pass 2 (De-AI Strip):** Separate editor pass whose ONLY job is cutting filler, removing robotic transitions and wrap-ups, breaking triadic or `<X>: weak..., strong...` symmetry, ensuring burstiness (1-3 short 2-6w sentences per 100w), and trimming ~15-20% length without losing any technical claim.

Pass 1 is the initial draft and Pass 2 is the single strip pass (compliant with the "one prose edit pass max" rule; never stack `unslop` + `humanizer`).

### API & Sampling Tweaks (OpenAI-Compatible API & Local LLMs)

- **OpenAI-compatible API (for example, DeepSeek via `$DEEPSEEK_API_KEY` from env):**
  - **Reasoning-default gotcha:** Models that default to thinking ON count reasoning tokens inside `max_tokens`. On Pass 2 strip prompts, hidden reasoning can exhaust the token budget and return empty `content=""`. Pass `"thinking": {"type": "disabled"}` (or low reasoning effort) on prose and strip calls so responses stay fast and non-empty.
  - Sampling: `temperature: 0.85-0.95`, `frequency_penalty: 0.25-0.45`, `presence_penalty: 0.20-0.35`, `max_tokens: 1024`.
- **Local LLMs (`llama.cpp`, LM Studio):** Use **DRY** (`multiplier: 0.8`, `base: 1.75`, `allowed_length: 2`) + **Min-P** (`min_p: 0.05-0.10`, `temperature: 0.9-1.1`) to penalize repeated n-grams across multi-field forms.

```bash
python3 -c '
import json, os, urllib.request
body = {
  "model": "deepseek-chat",
  "thinking": {"type": "disabled"},
  "max_tokens": 1024,
  "temperature": 0.9,
  "frequency_penalty": 0.35,
  "presence_penalty": 0.25,
  "messages": [
    {"role": "system", "content": open("style_system.txt").read()},
    {"role": "user", "content": open("facts.txt").read()},
  ],
}
req = urllib.request.Request(
  "https://api.deepseek.com/v1/chat/completions",
  data=json.dumps(body).encode(),
  headers={"Authorization": f"Bearer {os.environ[\"DEEPSEEK_API_KEY\"]}", "Content-Type": "application/json"},
)
print(json.loads(urllib.request.urlopen(req).read())["choices"][0]["message"]["content"])
'
```

### Voice-to-Text + Light Cleanup Mode

When the human author supplies dictated or raw typed prose: preserve exact phrasing, cadence, and sentence order (Rule 1). Fix only clear transcription errors or mangled code identifiers; skip stylistic rewrites unless asked.

**Exception:** On strict human-only evaluation portals where speech-to-text and automated grammar rewriters trigger un-disputable AI detection flags, never dictate submission fields.

---

## 3. Copy-Paste System / Style Prompt Template

### Pass 1 - System Prompt

```text
Write like a pragmatic senior engineer talking to a peer. Match the blunt cadence, directness, and plain vocabulary of these samples:

1) "Prompts matter less than a clear spec. Write the plan first, read it twice, and cut anything vague before handing it to a model. If you have sub-agents, give them scoped rules too. No contradictions."
2) "I tracked false positives manually at first. Started around 55% accuracy, which was terrible, then reached 91% after tuning the AST rules for three weeks. Did the patch fix the failing test? Yes or no. Refactor checks were trickier - I had to run the full suite after every change and track complexity deltas."
3) "14 webhooks stuck in the retry queue. Billing worker is still running the old v2 payload parser against the updated sqlite table, so new events drop silently. Move it to the current parser without pausing active deliveries, and keep existing retry timestamps intact."

Rules:
- Open with the concrete symptom, verdict, or number. Zero warm-up.
- Mix blunt 2-6 word fragments (cap at 1-3 per 100 words; avoid choppy staccato runs like "Good. Suite passes. Small gap.") with natural 15-25 word sentences. Start some sentences with And, But, or So. Use contractions (don't, it's, didn't, we're).
- Normal capitalization unless given raw lowercase input. NEVER fake casualness with forced all-lowercase, dropped apostrophes, or planted typos over smooth grammar.
- Spaced ASCII " - " for pauses; ZERO em-dashes ("—").
- Plain text only in web form fields: never wrap code symbols in backticks or asterisks (rich-text editors strip or mangle them).
- Banned: delve, tapestry, testament, landscape, underscore, crucial, foster, comprehensive, leverage, robust, Furthermore, Moreover, In conclusion, Ultimately, "It's not just X, it's Y".
- No Rule-of-Three lists, no neat summary wrap-up, no repeated "<topic>: weak..., strong..." or "[Service] is a self hosted... the tricky part is..." boilerplate.
- Keep every technical fact, number, path, and constraint exact.

NEVER write like this AI-flagged template:
BAD: "our webhook relay keeps dropping internal events. healthy endpoints get marked unreachable, single timeouts page on-call four times in a row, maintenance windows still fire alerts, and restarting the process wipes retry state. find what is broken in the deployment and fix it. leave app code untouched"
```

### Pass 2 - De-AI Strip Prompt

```text
Edit the draft below as a blunt human editor without dropping a single technical fact, number, path, or constraint:
1. Cut 15-20% of the words (skip the cut and use Light Cleanup mode if the input is already a short ~100w human draft). Delete throat-clearing openers, robotic transitions, and any neat wrap-up sentence at the end.
2. Break symmetrical Rule-of-Three lists and repeated line templates so adjacent sentences and form fields vary in structure.
3. Verify burstiness without staccato over-chopping: cap blunt 2-6 word fragments at 1-3 per 100 words (avoid choppy "Good. Suite passes. Small gap." runs).
4. Remove every em-dash (use spaced " - " or a period), every banned AI buzzword, and any markdown backticks or asterisks around code symbols (plain-text form fields strip or mangle them).
5. Keep normal capitalization and real contractions; never add fake typos or forced lowercase.
Return only the edited text.
```

---

## 4. Verification Checklist

- [ ] Every technical claim, number, path, and constraint preserved verbatim in meaning.
- [ ] Zero em-dashes (`—`), zero banned AIisms, and no markdown backticks/asterisks in plain-text form fields.
- [ ] Real burstiness (1-3 blunt 2-6w fragments per 100w mixed with 15-25w sentences; no choppy staccato runs).
- [ ] No synthetic-casual mask (no forced all-lowercase, dropped apostrophes, or planted typos).
- [ ] No neat wrap-up summary; varied rhythm across all populated form fields (no `<topic>: weak..., strong...` or `[Service] is a self hosted...` clones).

---

## 5. Handoff to Enter & Verify (`human-typing` v1)

1. Present the exact final draft to the author and verify plain-text formatting constraints for the target form.
2. Wait for explicit entry approval from the author before typing.
3. Hand the approved text file to `human-typing` v1 for focused UI entry at natural WPM and read-back verification.
