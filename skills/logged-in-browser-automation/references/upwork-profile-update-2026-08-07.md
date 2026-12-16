# Upwork profile update — AI-first repositioning (2026-08-07)

Session: Max asked to update his Upwork profile to AI-first positioning (he can
do RAG, agentic orchestration, build/debug agents; wants the keywords so people
find him) while KEEPING FileMaker skills visible ("try to have also fm skills
but thats better"). Explicitly NOT applying to jobs. Rate target $100–150/hr.

## Context

- Upwork was open and logged-in in Brave (window title carried the old title:
  "Max P. - Vibe Coding Expert / Node.js / BackEnd / FileMaker Developer / Claris").
- cua-driver captures returned 0x0 (screen-capture TCC still denied), but
  mode=ax worked — full tree readable, AXPress clicks landed.
- JXA into Brave (`osascript ... execute front window's active tab javascript`)
  worked for reading state and reliable input. THIS was the winning lane.

## What was changed (verified live on profile)

1. TITLE (70-char cap): `AI Engineer | RAG, AI Agents, LLM Apps | Node.js, Python, FileMaker`
   - Via AX: clicked Edit title, typed, clicked Save. Verified via document.title.
2. OVERVIEW (~1177 chars, limit 5000): AI-first rewrite —
   RAG pipelines (ingestion, chunking, embeddings, retrieval quality, evals),
   agentic orchestration (multi-step agents, tool use, guardrails, observability),
   LLM app engineering (OpenAI/Anthropic APIs, prompt design, cost/latency, evals),
   full-stack (Python, Node.js, TypeScript, SQL, legacy), then a
   "BACKEND + FILEMAKER BACKGROUND" block: 7+ years DB/integrations incl. Claris
   FileMaker modernization, "so I can also bridge AI into the older stacks your
   business actually runs." Kept the Notion portfolio link.
   - set_value on the AXTextArea DID land (char counter moved 4536 → 3823) — the
     counter is the reliable readback signal when AX won't show field values.
3. HOURLY RATE: $150/hr (within Max's 100–150 target).
   - AX background typing FAILED on this React input ("This field is required"
     persisted). JXA native setter + input event worked.
4. SKILLS added (dialog via Edit skills): AI Consulting, Artificial Intelligence,
   OpenAI API, AI Agent Development, Machine Learning, LLM Prompt, LangChain,
   Prompt Engineering, Vector Database (kept FileMaker, Node.js, Python, JS, SQL,
   PHP, HTML, DB Design, DB Management, Chart.js, Highcharts, Tableau, Excel).
   - "RAG" is NOT in Upwork's skill catalog (bare "RAG" search returns junk like
     Dragon Fire; "Retrieval-Augmented" also absent). Use "LLM Prompt" instead.
   - Skill add pattern: set search input via JXA → WAIT ~1–2s for dropdown →
     CLICK matching `[role=option]` / `li.air3-menu-item`. Synthetic Enter
     keydown does NOT reliably add (React misses it). User's own instruction:
     "you have to wait a sec until key loads and then selected."
   - The dialog Save button did NOT confirm-close when clicked programmatically
     (dialog stayed open after two `.click()` attempts); handed off one human
     click to finish.

## JXA snippets that worked

```bash
# Set React-controlled input value:
osascript <<'EOF'
tell application "Brave Browser"
    set js to "(() => {
      const input = document.querySelector('input[type=search]');
      input.focus();
      Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set.call(input, 'Artificial Intelligence');
      input.dispatchEvent(new Event('input', { bubbles: true }));
      return 'SET';
    })()"
    return execute front window's active tab javascript js
end tell
EOF

# Click a dropdown option after waiting:
set js to "(() => { const o=[...document.querySelectorAll('[role=option], li.air3-menu-item')].find(o=>o.textContent.trim().toLowerCase()==='machine learning'); if(!o) return 'NO_OPT'; o.click(); return 'CLICKED_OPT'; })()"
```

## Verifying profile state (JXA readback)

```bash
osascript -e 'tell application "Brave Browser" to execute front window'"'"'s active tab javascript "document.body.innerText"'
# then grep for: AI Engineer title, "$150.00/hr", 'RAG pipelines', 'Claris FileMaker'
```

## Navigation path used

Account Settings menu → "Your profile" → profile page has inline Edit buttons
(Edit title / Edit description / Edit hourly rate / Add portfolio / Edit skills /
Add employment history). The active tab can drift to a job's Submit-a-Proposal
page if Max clicks jobs in another tab — re-locate via tab list
(`get name of every tab of front window`) or the Account Settings menu.

## Left undone at end of session

- Employment history entry for Gauntlet AI (AI Engineer) — planned, not reached.
- Final public-view verification of the whole profile (title/overview/rate were
  verified on the edit view; skills Save needed one human click).
