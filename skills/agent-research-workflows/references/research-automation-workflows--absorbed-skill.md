# Absorbed skill: research-automation-workflows

Original active skill package: `software-development/research-automation-workflows`. Archived package will be under `.archive/umbrella-pass-20260604-163916/software-development/research-automation-workflows`.

This file preserves the source SKILL.md content for class-level discovery. Support files were re-homed into the umbrella's canonical support directories with the `research-automation-workflows--` prefix when present.

Support files re-homed:
- `references/research-automation-workflows--web-research-router-agentic-browser-correction-2026-05-01.md`
- `references/research-automation-workflows--compliant-browser-research-runner.md`
- `references/research-automation-workflows--manual-github-api-research-fallback.md`
- `references/research-automation-workflows--task-preflight-and-live-research.md`
- `references/research-automation-workflows--autoresearch-llm-wiki-loop.md`

---

---
name: research-automation-workflows
description: "Use when setting up repeatable research automation: task preflight, live skill/tool research, compliant browser research runs, and persistent LLM-wiki knowledge capture. Umbrella for preflight, search-first retrieval, bounded browser sessions, and autoresearch loops."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [research, automation, browser, preflight, llm-wiki]
    related_skills: [llm-wiki, blogwatcher]
---

> Max local override: Firecrawl is inactive. For live web research, use gstack/browser, exact source APIs, X/Reddit/GitHub/package-registry signals, and agentic browser/framework sources according to task shape. Hermes search is okay as a fallback/broad-discovery lane when it is not Firecrawl-backed; if Firecrawl/quota/credit behavior appears, rotate immediately.

# Research Automation Workflows

## Overview

Use this umbrella when research is a repeatable workflow rather than a one-off search. It consolidates task preflight, compliant browser research, and LLM-wiki autoresearch loops.

Default posture on Max's machine: choose the lane by task shape, with bounded retries, explicit stop conditions, evidence capture, and preservation of only durable lessons. Firecrawl is inactive and should not be treated as the primary research lane; Hermes search remains valid as a fallback when it is not routing through Firecrawl.

## When to Use

- The task is non-trivial, fast-moving, or may depend on changed APIs, tools, skills, or provider behavior.
- You need to discover relevant local/online skills before implementation.
- You need reliable site interaction with persistent browser sessions and low churn.
- You want a research loop that stores raw results and updates a Karpathy-style markdown wiki with what worked.
- You need to collect evidence and stop cleanly on challenge pages, rate limits, suspicious auth flows, or unclear state.

Do not use for simple factual answers where a single `web_search`/`web_extract` is enough.

## Lanes

### Task preflight and live research

Before non-trivial work, discover relevant local skills/tools, decide whether live research is needed, optionally spawn a focused research subagent, then load/install selectively before implementation.

Legacy details: `references/research-automation-workflows--task-preflight-and-live-research.md`.

### Compliant browser research runner

Use for persistent-session web interaction where reliability matters. On Max's machine, use gstack/browser first for live web research because Firecrawl is inactive. Reuse browser state, cap retries, capture evidence, and stop rather than bypassing challenge or suspicious-auth pages.

Legacy details: `references/research-automation-workflows--compliant-browser-research-runner.md`.

### Autoresearch LLM wiki loop

Use when research findings should be retained in a markdown wiki. The loop web-searches, captures raw findings, updates `~/wiki` or `WIKI_PATH`, and records what worked and what did not.

Legacy details: `references/research-automation-workflows--autoresearch-llm-wiki-loop.md`.

### Manual/GitHub API fallback

Use when `web_search`/`web_extract` fails due quota/backend errors but current repo/package evidence is still needed. Stop retrying the failed backend, use GitHub API/raw files/local checkouts/npm/PyPI, then preserve the fallback as a manual source page plus websearch-ledger row.

Details: `references/research-automation-workflows--manual-github-api-research-fallback.md`.

### Web research router + agentic browser evaluation

When evaluating web-search replacements, browser agents, or agentic research tooling, do not reduce the problem to search APIs. Include X/Reddit/GitHub/package signals and agentic browser/framework candidates; Hermes search is an allowed fallback when it is not Firecrawl-backed. Session-specific correction and candidate list: `references/research-automation-workflows--web-research-router-agentic-browser-correction-2026-05-01.md`.

## Standard Workflow

1. Define the research question and stop condition.
2. Run local skill/tool preflight.
3. Choose lane by task shape: exact source APIs first when the source is known; gstack/browser when rendered UI/auth/visual state matters; Hermes search/Brave when broad discovery is needed and not Firecrawl-backed; agentic browser frameworks when evaluating workflow execution. For long-running live research from Telegram, dispatch a background remote worker with a report file instead of blocking the parent conversation.
4. If `web_search`/`web_extract` are used and hit Firecrawl quota/backend errors, rotate immediately to gstack browser, direct GitHub/API/raw-file/package-registry sources, X/Reddit community signals, and record that fallback explicitly.
5. Use a persistent browser context and bounded retries.
6. Capture evidence: URLs, extracted text, screenshots/logs when relevant.
7. Summarize durable lessons.
8. Persist reusable knowledge to a wiki, skill reference, or memory only when it will matter later.

## Common Pitfalls

1. **Starting with the wrong lane.** On Max's machine, Firecrawl is inactive, but gstack/browser is not the only research lane. Pick by task shape: exact APIs for known sources, gstack/browser for rendered/auth/UI state, Hermes search/Brave for broad discovery when not Firecrawl-backed, agentic browser frameworks for workflow execution, and X/Reddit/GitHub/package signals for tool evaluation.
2. **Banning Hermes search by accident.** The correction is "Firecrawl is not default," not "Hermes search is forbidden." Use Hermes search as fallback when it is not Firecrawl-backed or quota-failing.
3. **Reducing browser-agent research to search APIs.** When evaluating web research/browser tooling, include agentic frameworks like `agent-browser`, Playwright MCP, Stagehand, Browser Use, Steel, Hyperbrowser, Browserless, and `crawl4ai`.
4. **Repeating a broken search backend.** If Firecrawl/web_search returns credit, quota, or backend errors, rotate to GitHub API/raw URLs/local checkouts/npm/PyPI/browser alternatives and capture the fallback path.
5. **Unbounded retries.** Set explicit retry and stop conditions.
6. **Challenge-page evasion.** Stop and ask for human takeover; do not attempt stealth or bypass behavior.
7. **Installing every interesting tool.** Use live research to decide, not to accumulate clutter.
8. **Forgetting to preserve what worked.** Repeatable research should leave a durable trail.

## Verification Checklist

- [ ] Preflight was run for non-trivial or fast-moving tasks.
- [ ] gstack/browser was used first for live web research on Max's machine.
- [ ] Search backend failures caused source rotation, not repeated retries.
- [ ] Browser work had bounded retries and hard-stop conditions.
- [ ] Evidence captured before exit.
- [ ] Manual/API fallback research, if used, was written to a wiki source page and ledgered.
- [ ] Durable findings persisted to the right place.
