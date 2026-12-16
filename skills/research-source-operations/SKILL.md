---
name: research-source-operations
description: "Use when gathering, monitoring, querying, or saving research sources: arXiv papers, blogs/RSS feeds, prediction markets, and local LLM-wiki knowledge bases."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [research, arxiv, rss, blogs, prediction-markets, llm-wiki, knowledge-base]
    related_skills: [arxiv, blogwatcher, polymarket, llm-wiki]
---

# Research Source Operations

## Overview

Use this umbrella for research-source retrieval and monitoring. The common class is not “write a paper”; it is finding, querying, watching, and preserving external or local knowledge sources with enough provenance for later synthesis.

The former narrow packages for arXiv, blog monitoring, Polymarket, and LLM Wiki are archived unchanged because they include source-specific command recipes and scripts.

## When to Use

- Searching arXiv by keyword, author, category, or paper ID.
- Monitoring blogs or RSS/Atom feeds for recurring updates.
- Querying Polymarket markets, prices, order books, or history as evidence for a question.
- Building, querying, or maintaining a local markdown/LLM Wiki knowledge base.
- Combining multiple source lanes into a cited research brief.

Do not use this for drafting/submitting academic papers; use the dedicated paper-writing skill. Do not use it for one-off current web facts when a direct web search/extract is enough and no durable research source workflow is needed.

## Lanes

### arXiv lane

Use when the question is academic paper discovery. Query narrowly first, record IDs/URLs, fetch abstracts/metadata, and only then extract PDFs or full text. Former root: `arxiv`.

### X (Twitter) post lane

Use when the user drops an `x.com/<user>/status/<id>` link and wants the post read, not just the link.

- **Unauthenticated read (works when the `bird` CLI does not):**
  `curl -sS -H 'User-Agent: Mozilla/5.0' "https://cdn.syndication.twimg.com/tweet-result?id=<tweet-id>&lang=en&token=a"`
  returns the post JSON — `text`, `created_at`, `favorite_count`, `mediaDetails[].media_url_https`,
  the author, and a `note_tweet` marker for long posts. No auth, no cookies. The `token=` value is
  not validated; any non-empty string works.
- **Long posts truncate to ~280 chars** with a `note_tweet` reference: the remainder is usually in
  the attached image/thread image. Download the `media_url_https` (`?format=jpg&name=large`) and run
  `vision_analyze` on it — on a research-account post that image often IS the paper's abstract plus a
  worked figure, and transcribing it gives more than the post text does.
- **`bird` is not a fallback here until it is repaired.** On Max's main Mac the `bird` CLI's repo was
  deleted from disk (`~/Desktop/Projects/oss/steipete-bird` gone), and a fresh
  `npm i -g @steipete/bird` (0.8.0, needs node >= 24 or the `node:sqlite` bigint read of
  `expires_utc` throws) still cannot decrypt the Brave `Cookies` DB — `chromeProfileDir` alone yields
  `No Twitter cookies found`. Fix by providing `--auth-token`/`--ct0` (or `AUTH_TOKEN`/`CT0`) rather
  than expecting browser-cookie extraction to work.

### Blog/RSS monitoring lane

Use when a source should be watched over time. Normalize feeds, dedupe posts, persist last-seen state, and report only new/high-signal changes. Former root: `blogwatcher`.

### Prediction-market lane

Use when market prices/order books/history are useful evidence. Record market IDs, current prices, liquidity/resolution context, and timestamp; do not treat prices as ground truth. Former root: `polymarket`.

### LLM Wiki lane

Use when findings should become an interlinked local markdown knowledge base. Search before creating, preserve source citations, and write durable summaries with backlinks rather than dumping raw extracts. Former root: `llm-wiki`.

## Common Workflow

1. Identify the source lane and the research question.
2. Search/query with a narrow first pass; broaden only if results are thin.
3. Capture stable identifiers: arXiv ID, feed URL, market slug/ID, wiki page path.
4. Extract only the evidence needed for the user's question.
5. Save or report with provenance and timestamps.
6. Distinguish source facts from your synthesis.

## Common Pitfalls

1. Treating a source-specific tool failure as absence of evidence; retry with direct HTTP/web extract where appropriate.
2. Mixing stale cached wiki notes with live facts without timestamps.
3. Reporting prediction-market prices without market/resolution context.
4. Creating duplicate local wiki pages instead of searching first.
5. Monitoring noisy feeds without dedupe state.

## Verification Checklist

- [ ] Source lane selected and scoped.
- [ ] Stable source IDs/URLs captured.
- [ ] Evidence extracted from real tool output.
- [ ] Timestamps included for volatile sources.
- [ ] Durable notes updated only when useful beyond the current answer.
