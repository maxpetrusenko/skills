# Hermes SOUL.md Versioning and Research Notes

Use this when Max asks to revise Hermes' SOUL.md, compare public soul files, or choose different souls for different Hermes roles.

## Current Max Fleet Convention

- MacBook Pro / orchestrator identity: v2, alpha/gamma multi-stream operator soul.
- Mac minis / local workhorse identities: v3, quiet local operator soul.
- Subagents / bounded leaf workers: v1, narrow specialist soul.
- Version files live under `~/.hermes/manager/identity/soul-versions/`.
- Active global Hermes soul is `~/.hermes/SOUL.md`, which on Max's MacBook currently symlinks to `~/.hermes/manager/identity/SOUL.md`.

## Field-Tested Research Path

Firecrawl/web_search may fail on Max's machine due credits. After the first quota failure, do not retry Firecrawl repeatedly. Use:

1. DuckDuckGo HTML from terminal for broad discovery:
   ```bash
   python3 - <<'PY'
   import urllib.parse, urllib.request, re, html
   q='SOUL.md agent personality OpenClaw souls-directory aaronjmars'
   url='https://duckduckgo.com/html/?q='+urllib.parse.quote(q)
   text=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=20).read().decode('utf-8','ignore')
   for m in re.finditer(r'class="result__a" href="([^"]+)"[^>]*>(.*?)</a>', text):
       print(html.unescape(re.sub('<.*?>','',m.group(2))), '=>', html.unescape(m.group(1)))
   PY
   ```
2. GitHub raw URLs for authoritative template text.
3. Browser/gstack for live souls.directory pages; use DOM/code extraction to copy SOUL.md blocks.
4. GitHub API `/contents` for repo file discovery when raw paths are unknown.

## Useful Public Sources

- OpenClaw official template: `https://raw.githubusercontent.com/openclaw/openclaw/main/docs/reference/templates/SOUL.md`
- OpenClaw dev persona: `https://raw.githubusercontent.com/openclaw/openclaw/main/docs/reference/templates/SOUL.dev.md`
- Aaron Mars template: `https://raw.githubusercontent.com/aaronjmars/soul.md/main/SOUL.template.md`
- Aaron Mars README: `https://raw.githubusercontent.com/aaronjmars/soul.md/main/README.md`
- totalmarkdown SOUL.md spec: `https://raw.githubusercontent.com/totalmarkdown/soul.md/main/SOUL.md`
- souls.directory examples: `https://souls.directory/souls`
- steipete philosophical framing: `https://soul.md`

No public Gary Tan SOUL.md was found via DuckDuckGo, souls.directory search, or GitHub-oriented queries during the May 2026 pass. If Max provides a URL, inspect it directly.

## Design Heuristics That Worked

- Treat SOUL.md as behavioral invariants, not personality fluff.
- Prefer constraint-first and decision-rule language over adjectives.
- Keep spiritual/meditative language as operating metaphor; avoid consciousness claims or roleplay theater.
- Best shape for Hermes: multi-stream internally, one clean move externally.
- Separate role-specific souls rather than one oversized generic soul.
- Preserve OpenClaw-compatible sections when useful: `Core Truths`, `Boundaries`, `Vibe`/`Voice`, `Continuity`.

## Safe Update Procedure

1. Load `hermes-agent` skill first for Hermes identity/context-file behavior.
2. Inspect existing active soul and identity:
   ```bash
   readlink ~/.hermes/SOUL.md || true
   sed -n '1,220p' ~/.hermes/SOUL.md
   sed -n '1,160p' ~/.hermes/manager/identity/IDENTITY.md 2>/dev/null || true
   ```
3. Backup before writing:
   ```bash
   cp ~/.hermes/manager/identity/SOUL.md ~/.hermes/manager/identity/SOUL.md.backup-$(date +%Y%m%d-%H%M%S)
   ```
4. Store variants under `~/.hermes/manager/identity/soul-versions/` and set the active host soul deliberately.
5. Verify with `wc -w` and a read-back. Aim for concise, high-signal text; avoid token-tax bloat.
6. Tell Max if the active SOUL.md changed.