# Social Poster YouTube Draft Ingest

Use this when Max gives a YouTube URL plus a rough/draft article and wants it preserved in the Articles Knowledge FS for future agent learning.

Canonical workspace shape:

```text
data/article-workspace/articles/<slug>/
  import-manifest.json
  v001/
    article.md
    version.json
  artifacts/
    original/
      article.md          # original user draft copy
      overview.md         # source + evolution notes
      transcript.md       # readable timestamped transcript
      transcript.json     # raw transcript/metadata
    sources/
      evidence.json       # source map + artifact pointers
    evals/
      rating.md           # editor notes like "10/10 spiritual twist"
    images/
      # hero/generated assets later
```

Workflow:

1. Load `youtube-content` if a YouTube URL is involved.
2. Fetch transcript with timestamps. If the active `python3` lacks pip/package support, prefer `uv run --with youtube-transcript-api python ...` instead of mutating system Python.
3. Create/slugify the article folder under `data/article-workspace/articles/`.
4. Save the user's article draft as both:
   - `v001/article.md` for the active version
   - `artifacts/original/article.md` as the preserved original input
5. Save transcript in both readable and raw forms:
   - `artifacts/original/transcript.md`
   - `artifacts/original/transcript.json`
6. Add `artifacts/original/overview.md` describing source URL, working title, draft origin, and thesis/evolution notes.
7. Add `artifacts/sources/evidence.json` with source URL(s), citation URLs, and artifact pointers.
8. Add `artifacts/evals/rating.md` for Max/editor labels and qualitative notes.
9. Add `v001/version.json` and `import-manifest.json` with `agentLearningGoal` so future agents know this folder is not just a final draft; it is an evolution trace.

Pitfalls:

- Do not bury transcripts inside the article body. Keep them as artifacts so the main article remains readable and the FS tree remains agent-navigable.
- Do not create separate duplicate article roots for source, transcript, and draft. One article root should contain the full evolution bundle.
- Preserve Max's rough labels verbatim when they encode editorial taste (e.g. `10/10 spiritual twist`) and translate them into eval metadata/notes.
- The Social Poster `/dashboard/articles` page is already intended to be a VS Code-style explorer. Favor filesystem structure over adding more dashboard chrome.
