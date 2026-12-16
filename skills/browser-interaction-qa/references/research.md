# Research — human typing / browser interaction realism for QA

Compiled for `browser-interaction-qa`. Every number below is either (a) quoted from a source listed in
§5 with its URL, or (b) produced by a run recorded in `bench/results/*.json`. Anything else is marked
**assumption** on purpose. Measured tool results live in `references/tool-comparison.md`.

Scope reminder: this is QA / accessibility / agent-evaluation tooling. It produces synthetic sessions
that are *labelled* synthetic. It is not a bot-detection-evasion kit, and nothing here is a claim that
typing rhythm identifies a person or an emotion.

---

## 1. What the task actually needs

A realistic-interaction test answers four separate questions, and mixing them up is the usual reason
these efforts produce theatre instead of evidence:

1. **Event fidelity** — does the browser see real (trusted) `keydown`/`keyup`/`beforeinput`/`input`
   events in a plausible order, at plausible timestamps?
2. **Timing fidelity** — does the wall-clock cadence between events match the model that was asked for
   (inter-key intervals, holds, pauses), after driver and OS overhead?
3. **Behavioural profile** — does the cadence match a *named* writing activity (copying vs composing vs
   editing vs form-filling) rather than one flat delay?
4. **Content accuracy** — does the field end up holding exactly the intended text, after deliberately
   injected typos and corrections?

A tool can win 1 and 4 and still be useless for 2 and 3 (that is the case for a "set the value" lane).
The benchmark in this skill measures all four separately for that reason.

---

## 2. Measured human typing behaviour

### 2.1 The big dataset

Dhakal, Feit, Kristensson & Arif, *Observations on Typing from 136 Million Keystrokes* (CHI 2018),
dataset and paper: <https://userinterfaces.aalto.fi/136Mkeystrokes/> —
analysis PDF <https://userinterfaces.aalto.fi/136Mkeystrokes/resources/chi-18-analysis.pdf>
(extracted locally with `pdftotext`, numbers taken from Table 3, "All" column).

| Measure | All participants | Fast typists | Unit |
|---|---:|---:|---|
| Words per minute | 51.56 (SD 20.20) | 89.56 | WPM |
| Inter-key interval (IKI) | 238.66 (SD 111.60) | 121.70 | ms |
| Keypress duration (hold) | 116.25 (SD 23.88) | 104.49 | ms |
| Uncorrected error rate | 1.17 (SD 1.43) | 0.71 | % |
| Error-correction keystrokes | 6.31 (SD 4.48) | 3.40 | % of keystrokes |
| Keystrokes per character (KSPC) | 1.17 (SD 0.09) | — | ratio |
| Substitution errors | 1.65 (SD 1.43) | — | % |
| Rollover (next keydown before previous keyup) | 25.00 (SD 17.00) | 73 | % of bigrams |
| Left / right / alternating / repeated IKI | 215.2 / 203.6 / 198.3 / 176.4 | — | ms |

Consequences the model must respect, all directly visible in that paper:

* **IKI is right-skewed** (skewness ≈ 1.98 in their Figure 2), not Gaussian. Modelled here as lognormal
  with `mu` from the target WPM and `sigma` from the observed coefficient of variation (111.60/238.66 ≈ 0.47).
* **Faster typists are not sloppier**: substitution-error rate is *negatively* correlated with WPM
  (r = −0.45) and correction rate −0.40. Treating "fast = many typos" is a modelling mistake, so the
  rushed profile gets more typos from *variance and short pause budget*, not by pretending speed causes errors.
* **Rollover is normal**, 25 % of bigrams on average — a driver that can only emit down→up→down→up with no
  overlap cannot reproduce a quarter of real bigrams. This is a genuine, measurable differentiator between tools.
* **Slow typists** are the slowest decile in their sample: below ≈ 26 WPM, IKIs over 480 ms and sometimes
  as high as 900 ms.

Calibration check used in `scripts/human_model.py`: standard WPM = characters/5 per minute, so
`60000 / (wpm * 5)` ms/char ≈ 232 ms at 51.56 WPM, i.e. within a few percent of the measured 238.66 ms mean IKI.
The model derives its mean IKI from the profile WPM exactly that way and then applies the lognormal shape.

### 2.2 Pauses, bursts, revisions

Writing-process research treats long inter-keystroke gaps as markers of planning / revision, and warns
that any fixed threshold is a simplification:

* Olive & Kellogg-style pause analysis is summarised in *Keystroke Analysis* (Written Communication, 2012),
  <https://doi.org/10.1177/0741088312451108>.
* *Constructing theoretically informed measures of pause duration in experimentally manipulated writing*
  (Reading and Writing, 2022), <https://doi.org/10.1007/s11145-022-10284-4> — argues threshold-based pause
  definitions fail to capture the underlying processes; supports treating pause duration as a continuum.
* *Developing pause thresholds for keystroke logging analysis* (Umeå University thesis),
  <http://urn.kb.se/resolve?urn=urn:nbn:se:umu:diva-105870> — burst/pause segmentation and threshold choice.

Modelling consequence, applied in the skill: pauses are **multi-scale** — a short word-boundary gap, a
sentence-end gap, a paragraph gap, and a rarer "thinking" pause of seconds — with rates that depend on the
activity (composing ≫ editing > form-filling > copying). One flat delay cannot be "realistic" because it
flattens exactly the signal this research is built on. The skill also emits "searching for the next
character" mid-word hesitations, because real logs have them and they exercise input debouncing and
autosave timers far harder than smooth cadence does.

### 2.3 Copying vs composing vs editing vs forms vs code

The distinction is behavioural, not cosmetic. What the literature supports and what this skill encodes:

| Activity | Supported behavioural difference | Encoding in `MODES` |
|---|---|---|
| Copying known text | fast, very regular, few long pauses, low revision rate | smooth IKI, think-pause rate ≈ 0, cheap errors |
| Composing original text | bursty, high think-pause rate, revisions | highest think-pause rate, longest sentences pauses |
| Editing existing text | navigation (arrows/backspace) mixed with inserts, clustered revisions | more `key` steps, cluster corrections |
| Filling structured forms | short bursts, tabbing between fields, no paragraph pauses | tab steps, short pauses |
| Writing code | punctuation/indent pauses, more precision, fewer long think pauses | newline/indent pauses, low typo rate |
| Reading docs while writing | wheel/scroll pauses interleaved with bursts | pairs with `build_scroll_plan` |

"Burst" here means several characters at a rate faster than the profile mean followed by a gap — the
correlated-cadence shape that pause/burst analysis in §2.2 is built on.

### 2.4 Emotional state — what the research does and does not support

There is real work on keystroke dynamics and affect:

* *Identifying emotional states using keystroke dynamics* (CHI 2011), <https://doi.org/10.1145/1978942.1979046>
* Lee, Tsui & Hsiao, *The influence of emotion on keyboard typing* (2015),
  <https://pubmed.ncbi.nlm.nih.gov/24950715> and <https://pubmed.ncbi.nlm.nih.gov/26065902>

Reading of the evidence: affect *shifts* aggregate typing features in controlled lab conditions
(arousal raises speed and pressure; valence effects are inconsistent). Field accuracy for classifying a
person's emotion from typing is low, individual baselines differ enormously, and keyboard hardware,
language, and task dominate the signal.

Therefore: the "emphatic/frustrated" entry in `PROFILES` is a **writing-style scenario** — abrupt bursts,
harder key holds, irregular rhythm, optional deliberate capitalisation — not an inference about a human.
The skill must never be used to claim someone was angry because the caps lock was on. This is written into
`SKILL.md` as an operating constraint.

---

## 3. Candidate tools and what each one actually is

Full capability matrix and measured numbers: `references/tool-comparison.md` (auto-generated from
`bench/results/*.json` plus this section's qualitative facts).

| Tool | Kind | Key capability | Structural limitation |
|---|---|---|---|
| **Playwright** | driver | `keyboard.down/up/type`, `mouse`, tracing, screenshots; Python/Node/.NET/Java | per-call overhead, one event pair per call; `delay` is *between keydown and keyup*, not between keys — you must own the cadence yourself |
| **Puppeteer** | driver | `keyboard.down/up/type({delay})`, mouse, CDP underneath | Node-only; same "you own the cadence" caveat |
| **Selenium 4 Actions** | driver | `ActionChains` key_down/key_up/pause, pointer actions, cross-browser W3C | pause is coarse, actions are batched and flushed, timing is approximate; per-char typing means a Python loop with real sleep |
| **Raw CDP** (`Input.dispatchKeyEvent`) | protocol | exact control of keyDown/keyUp/char, `autoRepeat`, `unmodifiedText`, fractional mouse coords, `Page.captureScreenshot`, tracing | you build everything: session mgmt, key mapping, waits; Chrome/Chromium only |
| **WebDriver BiDi** | protocol | standardised async `input.performActions`, events over WebSocket | newer, per-language support uneven; Selenium's Python BiDi surface moves between releases |
| **rrweb** | record/replay (MIT, <https://github.com/rrweb-io/rrweb>) | records DOM mutations, input, mouse, scroll; replays sessions | not a driver — it observes; cannot type |
| **Browser Use** | agent framework (<https://github.com/browser-use/browser-use>) | LLM-driven browsing on top of CDP | typing fidelity is incidental to its goal; per-keystroke timing control is not its contract |
| **ghost-cursor** | mouse-path generator (<https://github.com/berstend/ghost-cursor>) | Bézier paths, overshoot, acceleration for puppeteer/Playwright | mouse only; no keyboard model |

Additional candidates considered and *not* executed here (kept honest rather than quietly dropped):
`pyautogui`/`cliclick` (OS-level input, needs Accessibility permission and steals the cursor — unusable
for background QA), `invisible_playwright` (bundles ghost-cursor + stealth patches — the stealth part is
out of scope by policy), commercial session-replay SDKs (not open source, no reproducible benchmark).

Documentation references used: Playwright keyboard
<https://playwright.dev/python/docs/api/class-keyboard> (states the `delay` semantics above),
Puppeteer <https://pptr.dev/api/puppeteer.keyboard.type>, Selenium Actions
<https://www.selenium.dev/documentation/webdriver/actions_api/keyboard/>,
CDP Input domain <https://chromedevtools.github.io/devtools-protocol/tot/Input/>,
WebDriver BiDi <https://w3c.github.io/webdriver-bidi/>.

---

## 4. Design conclusions that came out of the research

1. **Generate the plan, not the loop.** A single seeded model produces a step list (char / backspace /
   key / pause, with `delay_ms` and `hold_ms`); every driver replays the same list. That is what makes
   cross-tool comparison meaningful and runs reproducible from a seed.
2. **Hold ≠ interval.** Real keyboards overlap (rollover 25 %). `hold_ms` is a first-class field so a driver
   that can express overlap (CDP, Playwright down/up, Selenium Actions) is rewarded over one that cannot.
3. **Errors are transient.** `expected_text == target_text`; the injected typos exist only as extra steps
   and backspaces. Accuracy is then a real measurement (Levenshtein 0 or not), not a hope.
4. **Instrument the page, not the driver.** The app records trusted-ness, event counts, and paste events
   itself, so a driver cannot flatter itself by timing its own loop.
5. **Trusted-ness is a hard fact, not a preference.** A lane that inserts text without OS/browser keystrokes
   reports `isTrusted:false` and must say so; that is the honest answer for JS-injection lanes.

---

## 5. Source list

1. Dhakal, Feit, Kristensson, Arif. *Observations on Typing from 136 Million Keystrokes.* CHI 2018.
   <https://userinterfaces.aalto.fi/136Mkeystrokes/> · PDF <https://userinterfaces.aalto.fi/136Mkeystrokes/resources/chi-18-analysis.pdf>
2. *Keystroke Analysis.* Written Communication, 2012. <https://doi.org/10.1177/0741088312451108>
3. *Constructing theoretically informed measures of pause duration…* Reading and Writing, 2022. <https://doi.org/10.1007/s11145-022-10284-4>
4. *Developing pause thresholds for keystroke logging analysis.* Umeå University. <http://urn.kb.se/resolve?urn=urn:nbn:se:umu:diva-105870>
5. *Identifying emotional states using keystroke dynamics.* CHI 2011. <https://doi.org/10.1145/1978942.1979046>
6. Lee, Tsui, Hsiao. *The influence of emotion on keyboard typing* (2015). <https://pubmed.ncbi.nlm.nih.gov/24950715>
7. Playwright keyboard API. <https://playwright.dev/python/docs/api/class-keyboard>
8. Puppeteer keyboard.type. <https://pptr.dev/api/puppeteer.keyboard.type>
9. Selenium Actions (keyboard). <https://www.selenium.dev/documentation/webdriver/actions_api/keyboard/>
10. Chrome DevTools Protocol — Input domain. <https://chromedevtools.github.io/devtools-protocol/tot/Input/>
11. WebDriver BiDi. <https://w3c.github.io/webdriver-bidi/>
12. rrweb (MIT). <https://github.com/rrweb-io/rrweb>
13. Browser Use. <https://github.com/browser-use/browser-use>
14. ghost-cursor. <https://github.com/berstend/ghost-cursor>

## Local measurement: the clock, not the driver

Measured on macOS 26.6.2 (this machine), Python 3.13, inside a terminal session:

| requested `time.sleep` | actual |
| --- | --- |
| 5 ms | 20 ms |
| 20 ms | 86 ms |
| 60 ms | 125 ms |
| 120 ms | 186 ms |
| 240 ms | 306 ms |

Every call returns ~45–70 ms late, roughly independently of the requested duration (Darwin timer
coalescing / App Nap under a terminal, not a Python bug). A 295-character plan issues ~300 waits, so
the phantom cost is 15–20 s — which is exactly the "scheduler drift" that made Playwright look like it
could not hold a cadence while Puppeteer (node timers) looked perfect.

`scripts/runners/common.human_wait` therefore sleeps only while more than 150 ms remain (leaving a
70 ms margin), then yield-spins to the deadline. Measured error after the fix: **≤ 2 ms** at 5, 20, 60,
120, 240 and 700 ms. Any new lane must use `human_wait`, not `time.sleep`, or it will report its own
clock as a driver defect.

This is also the honest reading of the earlier table: fidelity differences between the Python lanes
were mostly this artefact, not the tools.
