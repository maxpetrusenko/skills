# Brave + DDG Migration (2026-08-04)

## Why Tavily was being used

The `search`, `extract`, and `research` skills in `~/Desktop/Projects/skills/skills/` were written for Tavily (LLM-optimized search API). They became the default web-research toolchain despite having **no `TAVILY_API_KEY` configured** — the scripts fell back to OAuth via the Tavily MCP server, which only burns free-tier quota. Max flagged it: "why u use tavily? we dont pay for it. find substitutes."

## What was already on the machine (the real fix)

- `BRAVE_SEARCH_API_KEY_ROTATE_1/2/3` in `~/.hermes/.env` (3 keys, free tier)
- Rotation helper: `~/.hermes/scripts/brave-key` (wrapper for `brave_key_rotate.py`, state in `~/.hermes/state/brave_key_rotation.json`)
- DuckDuckGo HTML endpoint (no key)
- Python stdlib HTMLParser (local extraction)

## Migration decisions

1. **search.sh**: Brave primary (2000 q/mo/key, rotated), DDG fallback on 402/no-key. `time_range` → `freshness=pd/pw/pm/py`. Output JSON includes `provider` field.
2. **extract.sh**: curl + Python `HTMLParser` subclass. Skips script/style/nav/footer, collects block elements as paragraphs, prefers `<article>`/`<main>` regions, falls back to full body if <80 chars. 50k char cap per URL. Static HTML only — JS pages need gstack/browser.
3. **research.sh**: chains 3 queries (input, input+overview, input+latest, or custom `queries`) → Brave/DDG search → dedupe by URL → numbered markdown report.

## Live verification results

- Brave: `{"provider": "brave", ...}` with title/url/content — confirmed working.
- DDG fallback (function stubbed): `{"provider": "duckduckgo", ...}` — confirmed working after `&amp;rut=` fix.
- Extract on eleuther.ai: title + 1372 chars content.
- Research chain on "llm eval": 9 deduped results, clean markdown report.

## Script-shape lessons (encoding in web-search-stack SKILL.md)

- `python3 -c "..."` in bash mangles embedded quotes → use `python3 - "$html" << 'PYEOF'` heredoc with argv/env passing.
- Heredoc owns stdin → pass HTML as argv (`python3 - "$html"`), not via `<<<`.
- DDG links: percent-encoded + `&rut=` / `&amp;rut=` suffix → `unquote` then strip `&amp;rut=` first.
- Fallback testing: `BRAVE_SEARCH_API_KEY=` env override does nothing (script reads via `get_brave_key()`); stub the function in a temp copy instead.
- Sibling skill paths: `research/scripts/` → `../../search/scripts/search.sh` (one level up to `skills/`, not `../`).
