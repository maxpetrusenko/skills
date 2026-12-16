# Upwork Profile Overhaul — AI Positioning + Skill Catalog — 2026-08-07

Session detail for the ATS/job-ops skill. Max's Upwork profile was repositioned from FileMaker/Vibe
Coding to AI-first (RAG/agents/LLM) while keeping FileMaker as a differentiator, and the hourly rate
was raised to $150/hr (his 100-150 range). Everything below was driven live in Brave via JXA
(computer_use screenshots were 0x0 — TCC screen-capture permission pending — but the AX tree and
JXA `execute javascript` both worked).

## The four levers, in order of impact (client-search reality)

1. **Title** — Upwork keyword search matches the title FIRST. Old title "Vibe Coding Expert /
   Node.js / BackEnd / FileMaker Developer / Claris" had zero AI keywords. New:
   `AI Engineer | RAG, AI Agents, LLM Apps | Node.js, Python, FileMaker` (67 chars; Upwork cap 70).
   Keeping FileMaker in the title preserves the legacy search path — Max wanted AI-first WITH FM.
2. **Overview** — rewrite to lead with AI work, keep backend/FM credibility as a bridge paragraph.
   Full text that landed: AI Engineer building production LLM systems — RAG pipelines, agentic
   orchestration, AI agents you can ship and debug; WHAT I DO bullets (RAG systems, agentic
   orchestration, LLM app engineering, full-stack); current role (Senior SWE, agent infra with
   LLM gateway + verification gates); BACKEND + FILEMAKER BACKGROUND paragraph; portfolio link.
3. **Skills** — Upwork's skill picker is a SEARCH-AS-YOU-TYPE dialog; the catalog is fixed. Adding
   via JS: set the search input value + input event, WAIT ~2.5s for the dropdown, then click the
   matching `li[role=option]` / `.air3-menu-item`. Pressing Enter on the input does NOT reliably
   add — clicking the option does. Verified catalog entries: AI Consulting, Artificial Intelligence,
   OpenAI API, AI Agent Development, Machine Learning, LLM Prompt, LLM Prompt Engineering, LangChain,
   Prompt Engineering, Vector Database, Retrieval Augmented Generation (RAG is NOT a skill name —
   use the full "Retrieval Augmented Generation"), Generative AI, Full-Stack Development,
   API Integration, AI Model Integration. Cap: 20 skills.
4. **Hourly rate** — profile rate shows on every search result; $75→$150. Rate dialog: fill the
   "Hourly Rate *" input, note "This field is required" clears once a value is set.

## Connects (the visibility gate)

- Profile showed `Connects: 0`. Upwork connect pricing: $0.15/connect, minimum pack 100 = $15.
  Most AI job proposals cost 20 connects → $15 ≈ 5 proposals.
- Zero connects = zero proposals = invisible to clients regardless of profile quality.
- Buy Connects URL: `https://www.upwork.com/nx/plans/connects/buy?from=flProfile`.

## Why Max was invisible (ranked)

1. Connects: 0 — cannot submit proposals (primary visibility channel for new profiles).
2. No Job Success Score / badge — 1 job, $100, 2 hrs, from 2022; algorithm buries thin histories.
3. Title had no AI keywords (fixed).
4. Skills were all legacy — no AI tags (fixed).
5. No portfolio items published / no video intro / no certifications.

## Driving the Upwork page in Brave via JXA (when computer_use screenshots are 0x0)

- `osascript -e 'tell application "Brave Browser" to execute front window's active tab javascript "<js>"'`
- The AX tree (computer_use capture mode=ax) is readable even when screenshots fail — use it to find
  element refs, then JXA to mutate. But note `set_value` (AXValue) is unreliable for text fields on
  Chromium; the JS native setter + input/change event works (`Object.getOwnPropertyDescriptor(
  window.HTMLInputElement.prototype,'value').set.call(el, val)` then dispatch input+change).
- Tab targeting: `execute javascript` runs on the ACTIVE tab only. Helper AppleScript that loops
  `every tab of front window` and matches URL substring is the reliable pattern (see the ATS skill's
  visible-browser section for the full helper).
- Verify saves by re-reading the page body text / window title (e.g. title change appears in
  `document.title` and the AXWebArea label).

## Skill-catalog search helper

To map what Upwork offers before adding: set the search input to a term, wait for the dropdown, read
`document.querySelectorAll('li.air3-menu-item, [role=option]')` textContent. Terms that return
nothing (Python, Node, API, AWS, GPT, OpenAI, NLP as exact searches) are NOT in the catalog — map to
umbrella equivalents instead.

## YC Work at a Startup note (same session)

- WaaS skill picker is a react-select "Choose up to 10" — catalog is curated umbrella terms, NOT the
  Upwork list: no Python/Node/API/GPT as exact matches. Verified entries: Machine Learning, LangChain,
  LlamaIndex, Vector Databases, Torch/PyTorch, JavaScript, Data Analytics/Modeling/Warehousing,
  Google Cloud, AI Safety. Recommended 10 for Max: ML, LangChain, LlamaIndex, Vector Databases,
  Torch/PyTorch, JavaScript, Data Modeling, Data Analytics, Google Cloud, AI Safety.
- WaaS Share step fields: `short_phrase`, `looking_for`, `proud_project` (textareas, names in DOM).
  "Save & next" advances the whole application and drops you on the companies listing.
