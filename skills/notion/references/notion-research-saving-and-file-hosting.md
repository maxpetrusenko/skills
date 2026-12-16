# Notion Research Saving + File Hosting Reference

## The Pattern

When doing deep research for a client/opportunity and user asks to save to wiki + Notion:
1. Write the research doc locally (Markdown and/or HTML report)
2. Upload to a publicly accessible URL for client review
3. Save to Notion (append as block or new page)
4. Also consider GitHub Gist for source files

## File Hosting Provenances (2026-05-26)

### ✅ Works
| Service | Command | Result | Notes |
|---------|---------|--------|-------|
| **GitHub Gist** | `gh gist create --public <file> --desc "..."` | Raw source URL | No HTML rendering (security), but good for code/text |
| **paste.rs** | `curl --data-binary @<file> https://paste.rs` | text/plain (HTML rendered as source) | Good for plain text/Markdown, NOT for HTML files |
| **GitHub Pages** | Create `gh-pages` branch or upload to repo | Rendered HTML | Requires repo setup + deployment time |

### ❌ Failed
| Service | Reason |
|---------|--------|
| **0x0.st** | "AI botnet spam" — uploads disabled |
| **termbin.com** | 405 Not Allowed |
| **file.io** | 301 redirect to cloudflare |
| **transfer.sh** | SSL_ERROR_SYSCALL / Connection reset |

### ⚠️ Partial
| Service | Notes |
|---------|-------|
| **paste.rs for HTML** | Serves as `text/plain` — browser shows source code, not rendered HTML |

## Best Practice for Client-Facing HTML Reports

1. **GitHub Gist** — for source code sharing, instant, no setup
2. **GitHub Pages** — for rendered HTML reports:
   ```bash
   # Create a minimal repo or use existing
   gh repo create chinolla-report --public --source=./report-folder --push
   # Then enable Pages in repo settings
   ```
3. **Local HTTP server** — only works for same-machine access ("Wtf localhost is local")

## Max's Style Signals (2026-05-26)

- "Give me just url. No text" — ONE URL in the reply, no explanation, no context
- When research done: save to wiki + Notion + give public URL
- Frustration signals on verbose output = update to give concise single-output

## Chinolla Project (2026-05-26)

- Farm: Samaná Peninsula, Dominican Republic
- Fruit: Chinolla (passion fruit / chinola)
- Client: @mfranz_on on X, https://x.com/mfranz_on/status/2058931005918941331
- Research saved to:
  - Local: `~/.hermes/hermes-agent/openseo-projects/chinolla-drone-research.md`
  - HTML report: `/Users/maxpetrusenko/Desktop/Chinolla_Drone_Research.html` (48KB)
  - GitHub Gist: https://gist.github.com/maxpetrusenko/cf35558ea6ef9e344621b23137ac0ee0
  - Notion: User mentioned some info already in Notion — to be appended