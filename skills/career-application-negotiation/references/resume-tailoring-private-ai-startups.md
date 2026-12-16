# Resume Tailoring for Private AI Startup Roles

Use this reference when Max asks to tailor an existing resume for a startup AI/product/engineering role.

## Pattern from Firecrawl session

Source resume was a federal/GS-style AI engineer DOCX. Target role was Firecrawl Product Engineer — Interact / FDE overlap.

What worked:

1. Research official role source first
   - Use the company's careers page and Ashby/Greenhouse/YC job page, not generic job-board snippets.
   - Capture exact verbs and surfaces: e.g. Firecrawl wanted browser interaction layer, scrape-then-interact, prompt-based interaction, session chaining, persistent profiles, live view, developer-facing DX, customer/GitHub/Discord signal, fast product experiments, agentic systems.

2. Search Max's local/Notion/GBrain proof before rewriting
   - Notion: `CS Resume Life`, role-specific pages like `FireCrawl -apply`.
   - Local brain/living knowledgebase: role-fit summaries and imported Notion evidence.
   - Project files: Social Poster, Agent Persona, docs, deployment notes, source files, tests.
   - Existing Desktop resumes for prior tailored versions.

3. Preserve the source DOCX
   - Never overwrite the only user-provided resume unless asked.
   - Create a backup near the source, e.g. `*.original_before_<target>.docx`.
   - Save the tailored resume on Desktop with a clear target name.

4. Reposition the narrative, do not merely sprinkle keywords
   - For Firecrawl, the key move was from `regulated/federal AI engineer` to `AI product engineer who ships agent/web/API tooling`.
   - Add a target-relevant signal section near the top when the source resume's strongest proof is scattered.
   - Prefer concrete proof bullets: browser-session/X/Bird workflows, OpenGraph/HTML/GitHub extraction, RSS, duplicate/stale filtering, RAG/pgvector/evals, 100+ integrations, 600x error-rate improvement.

5. Generate DOCX deterministically
   - Use `python-docx` on local Python when available.
   - Compact margins and font if the tailored resume would otherwise sprawl.
   - Set document core properties with title/subject/keywords/comments for traceability.

6. Verify by reopening
   - Reopen with `python-docx`, print paragraph count, word count, file size.
   - Keyword-check the role's required surfaces.
   - If a key role phrase is missing (e.g. `web scraping`), patch the DOCX and verify again.

## Firecrawl keyword checklist example

- Firecrawl
- Product Engineer
- Interact
- browser automation
- web scraping
- agent tooling
- developer-facing
- dogfood/dogfooding
- TypeScript
- Node.js
- Python
- RAG
- pgvector
- OpenGraph
- GitHub
- Bird / browser session
- X reply discovery
- 100+ integrations
- 600x improvement

## Pitfalls

- A GS/federal resume tone is usually wrong for a tiny fast AI startup. Reframe around speed, product ownership, customer signal, DX, dogfooding, and shipped artifacts.
- Do not overclaim deep Search/IR if evidence only supports RAG/retrieval product overlap. Position Search as overlap/stretch unless Max has stronger large-scale indexing/ranking proof.
- The final answer should be short: path saved, backup path, what changed, verification summary.
