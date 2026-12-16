# Medium pipeline state map

Exact commands and location map verified 2026-08-13 while building the pending-articles table.

## Location map

| State source | Path | Key fields |
|---|---|---|
| Canonical packages | `~/Desktop/Projects/medium-automation/articles/<slug>/version.json` | title, consensusStatus, rating, mediumDraft{url,postId,published,scheduled}, articleFile |
| Canonical overview | same dir `overview.md` | YAML: status, rating, source_url, published, preview_url |
| Hosted preview manifest | same dir `hosted-preview-manifest.json` | hostedUrl, httpStatus, screenshot |
| Newer workspace | `~/Desktop/Projects/social-poster/data/article-workspace/articles/<slug>/` | state.json (state, publicationAuthorized, reviewStatus, previewStatus, mediumStatus), overview.md |
| Playlist queue | `~/Desktop/Projects/social-poster/data/article-workspace/youtube-medium-playlist-queue.json` | items[]: status, articleTitle, articleSlug, mediumUrl, mediumPublishedAt, rating, proof, nextAction |
| Site previews | `~/Desktop/Projects/maxpetrusenko.com/nextjs/public/medium/<slug>/` | preview-manifest.json (title, sourceUrl, status, publicUrl), index.html |
| Older preview host | `https://medium-google-interface-v3.maxpetrusenko-nextjs.pages.dev/medium/<slug>/` | used for smm-agent-draft-before-publish, agent-personas-evidence-graphs |
| Published truth | `https://medium.com/feed/@max.petrusenko` | RSS items; direct article URLs 403 to curl |

## Commands

RSS parse (authoritative published set):

```bash
curl -s --max-time 20 "https://medium.com/feed/@max.petrusenko" | python3 -c "
import sys, re
data = sys.stdin.read()
items = re.findall(r'<item>(.*?)</item>', data, re.S)
for it in items:
    t = re.search(r'<title>(.*?)</title>', it, re.S)
    d = re.search(r'<pubDate>(.*?)</pubDate>', it, re.S)
    l = re.search(r'<link>(.*?)</link>', it, re.S)
    print('-', (d.group(1) if d else '?')[:20], '|', (t.group(1) if t else '?')[:80], '|', (l.group(1) if l else '?')[:60])
"
```

Preview liveness:

```bash
curl -s -o /dev/null -w "%{http_code}" -L --max-time 15 "<preview-url>"
```

version.json sweep:

```bash
cd /Users/maxpetrusenko/Desktop/Projects/medium-automation
for f in articles/*/version.json; do python3 -c "
import json,sys
d=json.load(open('$f'))
print(d.get('slug'), '|', d.get('title'), '|', d.get('consensusStatus'), '|', (d.get('mediumDraft') or {}).get('published'), (d.get('mediumDraft') or {}).get('scheduled'))
"; done
```

## Worked example (2026-08-13 pending set)

Articles reported pending (not published per RSS, not scheduled):

1. youtube-want-management-modern-life-iyuw2gmnvi — "Modern Life Has No Empty Moments. That's Why It Feels Empty." — passed_adversarial_gate, preview 200 → ship-ready
2. youtube-ai-agent-loops-human-loop-7clj8ih784q — "AI Agent Loops Are Expensive Guess Machines Without a Score" — ready_for_review, preview 200 (noindex)
3. medicine-is-learning-to-listen-before-we-have-words — review copy, HTML says do-not-draft-until-approval
4. youtube-google-interface-reality-9oq5vaybgv0 — "Google's AI Endgame Is the Interface" — reopened_by_max_review_v3_medium_flow; last prepublish verdict revise → needs revision
5. smm-agent-draft-before-publish — review_draft, pages.dev preview 200
6. agent-personas-evidence-graphs — review_draft, pages.dev preview 200
7. google-agent-layer-regeneration-2026-07-21 — "Google's Agent Harness Has Outrun the Evidence Required for Trust" — ready_for_preview, no hosted preview deployed
8. hermes-analyst-10x-better — rating pending, no preview
9. All Seven Dimensions… (queue needs_review) — package not found on this Mac, likely on mini

False-pending traps found this session:

- hermes-agent-control-room: version.json said unpublished/scheduled:false, but RSS showed live 2026-07-01 as "Hermes Agent: Learn to Brake Before You Learn to Drive" (ab59794c8e70). Also preview 404 on maxpetrusenko.com though local preview-remote.html exists (deployment gap).
- youtube-plants-oxygen: local package says published:false, but RSS shows "Plants Are Not Here to Help You Breathe" (94634dcb6688) live.
- youtube-body-thinks-before-mind: live on Medium (a6ee8afb8283) but manifest flags `title_fixed_locally_needs_medium_update` → needs a Medium-side title edit, not a pending post.

## Delivery rule for "give me all articles" (Max 2026-09-04)

Max corrections: "i said give me all. thats not done yet", "omg you have all the details", "go work!", and "i asked to do 4 at a time on 1 machine (and you have 4)".

When Max asks for the full article list / table ("give me all", "links and names table view"):
- Hand over the COMPLETE table (Title | Link) in ONE reply, grouped **Published** (medium.com permalinks, from RSS) / **Deployed preview** (maxpetrusenko.com, curl 200) / **Not-deployed** (source-id to build).
- Verify each URL once (curl 200 / RSS) then present. Do NOT withhold it pending gate-pass, do NOT gate-block a list ask, do NOT ask "which subset first?" before producing it.
- Work (builds, gates, fixes) continues as BACKGROUND subagents and is reported separately when it lands. The table is a deliverable the moment the URLs are known.

## Post-batch proof boundary

HTTP 200 and a worker self-report do not prove that the current article content is
being served. For each package, compare the exact final Markdown hash with the
exported artifact and verify the live title, an article-unique body marker, expected
links, and every image. Run the shared V6 formatting verifier and confirm that the
required semantic prose review is recorded for the same final file. Keep these
content checks separate from Medium draft, schedule, and publication state.
