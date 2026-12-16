# Upwork profile catalog + YC Work-at-a-Startup application specifics (2026-08-07)

Site-specific knowledge from the Upwork profile overhaul + YC WaaS application
session. Pairs with `jxa-into-brave-logged-in-forms.md` for the JXA driving lane.

## Upwork profile editing (logged-in Brave, JXA)

- **Title limit ~70 chars.** Max's new title:
  `AI Engineer | RAG, AI Agents, LLM Apps | Node.js, Python, FileMaker` (66 chars) — AI-first, FileMaker kept as differentiator.
- **Overview field**: AX shows `AXTextArea`; char counter reads "N characters left".
  Set value + input/change events via JXA works (counter updates prove it landed).
- **Rate dialog**: field is a plain input; verify by re-reading profile body `$X/hr`
  after save (AX readback is unreliable; window title lags page content).
  Max's pricing intent: $100–150/hr for AI positioning.
- **Skills dialog is the highest-leverage edit** — Upwork clients filter by EXACT
  skill tags; no tag = invisible to that filter. Upwork's catalog is exact-name:

  - RAG = **"Retrieval Augmented Generation"** (there is NO plain "RAG" tag)
  - LLM = **"LLM Prompt"** and **"LLM Prompt Engineering"** (distinct entries)
  - Confirmed tags: Generative AI, AI Consulting, AI Development, AI Agent Development,
    OpenAI API, Machine Learning, LangChain, Vector Database(s), Prompt Engineering,
    Full-Stack Development, API Integration, AI Model Integration
  - Keep BOTH "Prompt Engineering" AND "LLM Prompt Engineering" — they're different
    filter surfaces, not redundant.
  - Max 20 skills ("Maximum 20 skills." note in dialog); job-derived legacy tags
    (SQL, Chart.js, Tableau, Excel) also appear — drop low-signal ones (e.g.
    Database Management) if at the cap.
  - Add via typeahead: set search value → wait ~2s → click `li.air3-menu-item`
    option (Enter dispatch often does NOT add the skill).

- **Save verification**: `document.querySelector('[role=dialog]')` must become null;
  dialogs may need a second Save click. Read `document.body.innerText` afterward.

## YC Work-at-a-Startup application (workatastartup.com)

- URL flow: `/application/role` → ... → `/application/skills` → `/application/share`.
  "Save & next" advances; completing Share drops you onto the companies listing
  (`/companies?...`) — that means the application is ACTIVE.
- **Share step fields** (input/textarea names): `short_phrase`, `looking_for`,
  `proud_project`. Values persist on reload — verify via `[name=...].value`.
- **Skills step is react-select** (`#react-select-2-input`, "Choose up to 10") with a
  CURATED umbrella catalog — very different from Upwork. No "Python", "Node.js",
  "RAG", "OpenAI API", "GPT", "NLP", "Full-stack", "Backend" exact entries. Verified
  options: Machine Learning, LangChain, LlamaIndex, Vector Databases, Torch/PyTorch,
  JavaScript, Data Analytics, Data Modeling, Data Warehousing, Google Cloud,
  IBM Cloud/Watson, AI Safety, Blockchain, Ruby on Rails, Tailwind.
- Recommended top-10 mapping for Max's RAG/agent/backend profile: Machine Learning,
  LangChain, LlamaIndex, Vector Databases, Torch/PyTorch, JavaScript, Data Modeling,
  Data Analytics, Google Cloud, AI Safety.
- Level radios per skill: `name="<id>-beginner|intermediate|advanced"`.

## Gmail lead triage (entry point for Upwork/freelance follow-up)

- `gws` direct JSON params (strip keyring banner before first `{`):
  `gws gmail users messages list --params '{"userId":"me","q":"in:inbox newer_than:120d (AI OR ...)","maxResults":40}'`
- Metadata: `format:"metadata", metadataHeaders:["From","Subject","Date"]`.
- **Reply-status check** = fetch thread `gws gmail users threads get --params
  '{"userId":"me","id":THREAD_ID,"format":"metadata"}'` and look for messages with
  label `SENT` whose From contains max.petrusenko.
- Shell quoting: build `--params` with `python3 -c 'import json...'` inside double
  quotes; single-quoting JSON with embedded quotes breaks the query.
