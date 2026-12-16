# Upwork profile edit + skill pickers via JXA (2026-08-07)

Session: Max asked to overhaul his Upwork profile to AI-first positioning
(RAG / agents / LLM apps) while keeping FileMaker, set rate $100-150, add AI
skills, then pick top-10 YC Work-at-a-Startup skills. Full worked recipe for
the JXA lane (see SKILL.md for the general pattern).

## Why JXA here

Upwork runs Cloudflare Turnstile in **managed** mode — scrapling loops forever,
`web_extract` is search-only, and browser automation gets 403s. The working
lane is `osascript` → `execute front window's active tab javascript` on the
logged-in Brave session. Screenshots were 0x0 (TCC screen-recording denied),
but AX tree + JXA both worked. JXA is strictly better than AX clicks for
form filling on React SPAs.

## Setup pattern (bash + heredoc)

```bash
# Read DOM state as JSON:
osascript <<'EOF'
tell application "Brave Browser"
    set js to "(() => {
      const body = document.body.innerText;
      return JSON.stringify({ title: document.title, hasRAG: body.includes('RAG pipelines') });
    })()"
    return execute front window's active tab javascript js
end tell
EOF
```

Tab targeting (avoid tab-strip coordinates):

```applescript
-- /tmp/list_tabs.applescript
tell application "Brave Browser"
    set out to ""
    set tabList to every tab of front window
    repeat with t in tabList
        if URL of t contains "upwork.com" and URL of t contains "freelancer" then
            set out to out & (URL of t) & linefeed
        end if
    end repeat
    return out
end tell
```

## Verified sequence for Upwork profile

1. Navigate profile tab to `https://www.upwork.com/freelancers/~<id>` (find the
   id from the modal URL `…/modal-skills-edit?pageTitle=…` or the freelancer URL).
2. **Title**: click Edit title (AX or JXA), then set the React input via
   native setter + `input`/`change` events. 70-char limit — longer silently
   truncates or is rejected. Working title used:
   `AI Engineer | RAG, AI Agents, LLM Apps | Node.js, Python, FileMaker`.
3. **Overview**: dialog has an AXTextArea; `set_value` DID land here (the
   character counter "N characters left" moved from 4536 → 3823), but the
   reliable path is the same JXA setter on the textarea, then Save.
4. **Rate**: `input[placeholder*='rate']` — `set_value` did NOT land here
   (React); the native-setter + input-event + click-Save sequence worked. Note
   the rate dialog shows "This field is required." until React commits.
5. **Skills**: Edit skills → `[role=dialog]` → `input[type=search]`:
   - set value via native setter + input event
   - sleep ~2.5s for async dropdown
   - click exact-match `[role=option]` (keydown Enter does NOT add)
   - verify via `Remove … Tag` aria-labels inside the dialog
   - 20-skill cap; watch for hidden skill count drift (SQL reappeared from
     job history in this session, pushing the list to 21)
6. **Verify**: after Save, `document.body.innerText` should contain the new
   title/rate/skills; dialog should be closed. A Save click that leaves the
   dialog open means React rejected something (invalid field / count).

## Upwork skill catalog — canonical names (verified)

| Search term | Catalog skill(s) |
|---|---|
| "RAG" | `Retrieval Augmented Generation` (no plain "RAG") |
| "LLM" | `LLM Prompt`, `LLM Prompt Engineering` |
| "prompt" | `Prompt Engineering` (exists), `Generative AI Prompt Engineering`, `Image Prompt Engineering`, `ChatGPT Prompt`, etc. |
| AI umbrella | `Artificial Intelligence`, `Machine Learning`, `Generative AI`, `AI Agent Development`, `AI Consulting`, `AI Development`, `AI Model Integration` |
| framework | `LangChain`, `Vector Database(s)`, `OpenAI API` |
| legacy kept | `Claris FileMaker`, `Node.js`, `Python`, `JavaScript`, `SQL`, `Full-Stack Development`, `API Integration` |

Strategy: keep BOTH `Prompt Engineering` and `LLM Prompt Engineering` — they
are separate filter surfaces (clients filter each independently). Don't swap
one for the other.

## YC Work at a Startup skills picker (application/skills)

- react-select, choose up to 10 (`#react-select-2-input` search field).
- Catalog is umbrella-style: NO `Python`, `RAG`, `OpenAI`, `AWS`, `NLP`,
  `Node` entries. Verified options include: `Machine Learning`, `LangChain`,
  `LlamaIndex`, `Vector Databases`, `Torch/PyTorch`, `JavaScript`, `Data
  Analytics`, `Data Modeling`, `Data Warehousing`, `Google Cloud`, `AI
  Safety`, `Blockchain`, `Ruby on Rails`, `Tailwind`, `IBM Cloud/Watson`.
- Recommended top-10 for an AI engineer with backend/RAG/agents + FileMaker
  history: Machine Learning, LangChain, LlamaIndex, Vector Databases,
  Torch/PyTorch, JavaScript, Data Modeling, Data Analytics, Google Cloud,
  AI Safety (AI Safety is a cheap differentiator for gov-adjacent startups).
- Dropdown "disappears" after selections if the search field still holds
  text — clear the search to see the full list again.

## Connect pricing (verified 2026-08)

- $0.15/connect; minimum pack 100 connects = $15 (occasional promo bundles).
- Typical AI/full-stack proposals cost ~20 connects → $15 ≈ 5 proposals.
- New accounts sometimes get a starter grant; Max's account shows 0.
- Buy URL: `https://www.upwork.com/nx/plans/connects/buy?from=flProfile`.

## Why a profile with zero connects is invisible (ranking levers, in order)

1. Connects = 0 → cannot submit proposals → proposals are the primary
   visibility channel for a new profile.
2. No Job Success Score / Rising Talent / Top Rated badge.
3. Title/skills don't match client search keywords (was the main fix here).
4. No published portfolio items, no video intro, no certifications.
