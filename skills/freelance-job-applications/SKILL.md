---
name: freelance-job-applications
description: "Use when handling freelance job leads (Upwork)."
version: 1.0.0
metadata:
  hermes:
    tags: [freelance, upwork, proposals, job-leads, applications]
    category: productivity
    related_skills: [career-application-negotiation, web-search-stack, llm-wiki]
---

# Freelance Job Applications

Handle freelance marketplace job leads end-to-end: capture the lead durably, get the description (despite bot walls), draft a grounded proposal, and submit only through the user's logged-in session with their review.

## When to Use

- Max shares Upwork (or similar marketplace) job links with "update brain or apply" / "apply to these" style requests.
- Any job lead that should be tracked or turned into a proposal.

## Workflow

1. **Log leads to the brain/wiki FIRST** — before reading or drafting anything. Links vanish; the ledger survives.
   - Create/update a `reports/` ledger page in the LLM Wiki (`/Users/maxsmacmini/Google Drive/Obsidian/LLM Wiki`): job ID, apply URL, title, fit notes, status (`lead` / `applied` / `declined`).
   - Update `index.md` (page count + entry) and append `log.md`. Follow llm-wiki skill discipline: search before write, no duplicates, wikilinks, frontmatter.
   - Fit notes: tie each job to Max's real proof (Next.js on Cloudflare Pages, FileMaker→S3 brownfield migration, agent-infra ops) so the lead is actionable later.

2. **Capture the full description** — try in this order, stop at the first success:
   - Ask Max to paste the description (he usually has the tab open; fastest and cleanest).
   - Drive his logged-in browser via computer_use/cua-driver (requires macOS screen-capture "Allow" click by the user — a permission dialog cannot be clicked by the agent).
   - scrapling with `solve_cloudflare: true` — only if the site does NOT use Turnstile "managed" mode. See web-search-stack `references/cloudflare-turnstile-managed-2026-08-06.md` for the diagnostic signature; Upwork is managed-mode and loops the solver forever.

3. **Draft the proposal** grounded in real proof:
   - Title-level drafts are acceptable when the description is unreachable, but MUST be marked "verify against the real posting" (budget, scope, client tone).
   - Lead with a concrete match claim, then proof (2–3 specific items), then 1–2 sharp questions showing product/engineering judgment, then a low-friction next step (call / paid trial task).
   - Keep claims defensible — only cite projects/facts actually in Max's history.

4. **Submit human-in-the-loop**:
   - Proposals are external user-visible actions. Max reviews the composer before any submit.
   - If driving the browser, never submit blind; screenshot/readback the composer state first.

## Pitfalls

- **Do not burn repeated 300s MCP timeouts on bot-walled sites.** One diagnostic cycle, then escalate (paste / logged-in browser). Retrying with different scrapling params on managed Turnstile loops forever.
- **Do not use CAPTCHA farms/extensions/stealth evasion** — policy (captcha-defensive-research) and these walls are managed for a reason.
- **gbrain may be unavailable** (source on Desktop, TCC-blocked → `EPERM`); the Google Drive LLM Wiki is the accessible brain write path.
- **Don't draft a proposal from the title and present it as tailored.** If you didn't read the posting, say so.
- **Don't create a one-off local file for leads** — the wiki ledger is the durable home (plus the drafts file for working text is fine).

## Related

- `career-application-negotiation` (user-owned) — broader career/negotiation class; this skill covers the freelance lead→proposal→submit loop.
- `web-search-stack` — extraction lanes and anti-bot matrix, including the Turnstile managed-mode reference.
- `llm-wiki` — wiki write discipline for the leads ledger.

## References

- `references/upwork-lead-handling-2026-08-06.md` — full session detail: what worked (lead ledger, title-level drafts), what did not (bot-wall attempts with diagnostics), environment notes (TCC, patchright install).
