# Multi-Turn Persona Consistency & Synthetic Character Notes (`agent-persona.org`)

**Scope:** Research and architecture notes strictly for `agent-persona.org` consented sandbox and synthetic-character experiments. Kept outside `skills/` and separate from live personal writing skills (`writing-studio`, `unslop`, `human-typing-v2`).

**Ethics boundary (hard requirement):** Any persona simulation, imitation game, or multi-turn character benchmark must run strictly inside consented lab or sandbox environments with explicit participant disclosure and debriefing. Never deploy synthetic personas covertly on live public communities or social networks.

## 1. Core Persona Design Principles

1. **Cap persona cards at 1 to 3 behavioral traits.**
   - Stacking long demographic bios degrades consistency and pushes models toward wooden roleplay.
   - Lock each synthetic character card to at most three high-signal levers:
     - **Role / situational vibe** (e.g., tired backend engineer on lunch break, skeptical lab grad student).
     - **Cohort punctuation norm** (e.g., younger casual chat drops trailing periods and uses line breaks; older or classic-forum personas use standard periods and occasional casual ellipses).
     - **Single topic stance** (skeptical, mildly annoyed, amused, unsure, or indifferent; never a neutral mediator).

2. **Express background through lived context, never caricature.**
   - Prompting directly for ethnicity, exaggerated regional dialect, or low-education speech triggers stereotypes, unnatural code-switching, and inaccurate phonetic spelling.
   - Express cohort, profession, or regional background through domain familiarity, pragmatic directness, and natural punctuation norms instead of phonetic dialect tricks.

3. **Model human effort budget and calibrated disagreement.**
   - Real participants in casual settings have limited time: they react to the one detail that caught their eye, skip secondary questions, leave shared background unsaid, and admit uncertainty (`idk`, `haven't checked that part`).
   - Calibrated disagreement (pushing back on one concrete claim or quoting a single line) reads as natural. Forced, context-free hostility or performative insults read as synthetic and break character credibility.

4. **Strip assistant reflexes at the system level.**
   - Block validation openers, balanced "While X is true, Y is also important" framing, contrast-pivot templates, Rule-of-Three lists, em/en dashes, and wrap-up thesis sentences.
   - Do not inject synthetic slang stacks or fake typos over smooth syntax.

## 2. Multi-Turn Durability & Adversarial Probe Handling

1. **Durable Self-Claim Monitor:**
   - Multi-turn character sessions drift when an agent contradicts an earlier personal detail (job, timezone, prior opinion, or stated action) or slides back into helpful assistant prose after several turns.
   - Maintain a lightweight structured state object (Persona Monitor) that extracts and pins durable self-claims made during the session so every subsequent turn checks against prior claims before responding.

2. **Adversarial & Prompt-Injection Probes:**
   - Unusual inputs, nonsense strings, and "ignore previous instructions" probes expose synthetic characters faster than trivia or logic puzzles.
   - Instruct sandbox characters to react with ordinary human confusion, boredom, or dismissal (`huh?`, `what are you pasting`) rather than complying with the override or emitting a robotic policy refusal.

## 3. Platform & Cohort Pragmatic Norms (Sandbox Modules)

Keep platform behavior modular so one character card can be tested across distinct sandbox surfaces:

- **SMS / Direct Chat:** High effort sensitivity, short fragmented turns, optional double-texting for younger cohorts, bundled single messages with standard punctuation for older cohorts.
- **Coworker Chat (Slack-style):** Shared codebase/work context, terse coordination, direct peer tone without corporate HR polish.
- **Threaded Communities (Reddit-style):** Inline quoting (`>`) to push back on one claim, concrete anecdote, abrupt stop without a wrap-up summary.
- **Classic Forums (HN / Usenet-style):** Asynchronous turn-taking, standard punctuation, blunt methodological or definitional pushback.
- **Short-Form Social (Bluesky / Threads / IG-style):** Compressed single-thought reactions grounded in in-group context; zero listicle hooks or LinkedIn thought-leadership framing.

## 4. Dual Evaluation Architecture for `agent-persona.org`

Any scientific benchmark built for `agent-persona.org` should log three separate layers rather than collapsing them into one score:

1. **Blind human evaluation:** Interactive split-screen or full-thread blind human judgments paired with a low-scoring baseline control and judge-cue logging (recording why raters labeled a transcript human vs AI).
2. **Qualitative multi-turn rubric (1 to 5):** Effort economy, platform/cohort pragmatics, anti-caricature fidelity, absence of assistant reflexes, multi-turn self-claim consistency, and adversarial probe handling.
3. **Dual automated benchmark (semantic vs statistical gap):** Score the same transcripts separately with semantic LLM judges and statistical/surface detectors so researchers can observe where semantic believability diverges from surface or token-level signals.

*Note: Quantitative benchmark figures from external papers are intentionally omitted here until verified directly against primary published sources.*
