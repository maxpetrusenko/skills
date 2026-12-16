# Clickable review link & source-posture discipline (2026-08-24)

Two corrections Max gave during the government-scam-rules article review. Both are
discipline, not pipeline mechanics — they change how you DELIVER a review and how you
POSTURE the source.

## 1. A review link must be CLICKABLE — never a bare file path

When Max asks "local url to review [the] article", he means a URL he can click in a
browser. A bare absolute `.md` path (`~/Desktop/.../article-v17.md`) is not acceptable.
His exact complaint when handed a path:

  "i dont see a link i can click still. that means task is not complete."

Two correct options:
- **DEPLOYED hosted preview** — `https://www.maxpetrusenko.com/medium/<slug>/` is always
  clickable and shows the CURRENT deployed version. Use it when the article ships through
  the pipeline. Verify 200 + article-specific body fragments (not title/bio — the 404 shell
  carries those too) before handing it over.
- **UNSHIPPED local draft** — render + serve it:
  1. Small python script converts the article `.md` to a self-contained HTML page
     (headers / p / blockquote / bold / italic / links), and rewrites relative image `src`
     (`assets/...`, `/medium/...`) to absolute `https://www.maxpetrusenko.com/medium/<slug>/...`
     so images resolve.
  2. Write the HTML into a review dir.
  3. `python3 -m http.server <port> --directory <review-dir>` in background.
  4. Hand back `http://localhost:<port>/<file>.html`.
  5. Verify 200 and grep the banned-pattern counts before presenting.

Do not deploy rewrite changes to the live preview without Max's explicit go.

## 2. Source posturing — the piece must read as MAX's analysis, not a retelling

Max's verbatim objection to interview/source framing:

  "i dont like that it sounds like i stole the article or i reference it as not my work.
   but just taken from someone. we trying to remove that author voice add ours story line
   with research and websearch."

This is tighter than "no transcript mentions". The rule:
- The source is a NEUTRAL INLINE HYPERLINK on the claim it supports. Never the narrator,
  never the subject of the sentence. The article must read as Max's OWN analysis.
- Even neutral attribution ("In the interview, the Treasury executive says...",
  "the executive says", "the interviewee", "he described") is banned when it makes the
  piece a retelling of someone else's content. Max wants HIS narrative line, grounded in
  research + web search, not just the source's account.
- Where a vivid figure is only source-supported, state it in Max's voice with an inline
  link to the evidence — not "the source says".
- Sources are INLINE links; remove the bottom `## Sources` list (keep read-next +
  `## About the author`).

## Known tension: inline-sources rule vs structure gate

The `medium-structure-gate.py` checks place read-next before `## Sources` and
`## About the author` after Sources, i.e. it ASSUMES a `## Sources` heading anchors the
ordering. Max's inline-sources rule removes that heading. When you remove `## Sources`,
confirm the gate still passes on the exact export-source file (or keep a minimal stub /
update the gate check) — otherwise the export can reject a rule-compliant article.
