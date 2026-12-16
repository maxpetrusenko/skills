# Social Poster article FS workspace

Session: 2026-05-05, Social Poster `/dashboard/articles` filesystem article memory UI.

## Intent

The Articles page should behave like a light VS Code-style filesystem explorer for article evolution, not like a KPI dashboard. The goal is agent-readable history: how drafts, sources, images, evals, and article-specific skills evolved over time.

Canonical workspace shape:

```text
data/article-workspace/articles/
  <article-slug>/
    import-manifest.json
    v001/
      article.md
      version.json
      prompts/
      diffs/
      evals/
      images/
      sources/
    v002/
      article.md
      version.json
      prompts/
      diffs/
      evals/
      images/
      sources/
    artifacts/
      images/
        hero-image.json      # generated/imported hero metadata; external URL allowed when source has no local image
        *.png|jpg|jpeg|webp|svg
      sources/
        research.json
        evidence.json
        transcript.md
        notion-page.json
        notion-blocks.json
      evals/
        rating.md
        framework-check-v*.json
        evolution-notes.md   # useful for agent-readable creation history
      prompts/
        generation-prompt.md
        system-prompt.md
        revision-prompt.md
      diffs/
        v001-to-v002.diff
        change-notes.md
      logs/
        workflow.json
        run.json
        phase-log.json
      notes/
        overview.md
        strategy.md
        editor-notes.md
      original/
        imported raw files that are safe to preserve
article-agent/
  prompt.md
  skills/
    *.md
GBrain / Wiki
  /Users/maxpetrusenko/Google Drive/Obsidian/LLM Wiki
```

Goal: preserve article thinking as a filesystem-native evolution trace, not just the latest draft. Future article agents should be able to inspect versions, prompts, sources, evaluator feedback, image decisions, diffs, workflow logs, article-specific skills, and relevant GBrain/wiki context before generating a better article.

## UI rules learned

- Do not show generic dashboard stat cards on `/dashboard/articles`: DB Drafts, Imported FS, Needs Review, Published, Medium Automation/Fallback. They add chrome but do not help the article agent understand evolution.
- Do not show separate Database Drafts / Recent Runs blocks in this view. The FS explorer is the primary interface.
- Search belongs inside the left filesystem explorer header, replacing explanatory copy like “Knowledge FS / Article evolution...”, not as a separate large board/card section above the FS explorer. Max corrected this explicitly: keep the file view primary and put the input where the old left-pane copy was.
- Offer a compact view toggle above the same workspace: File system as the default view, Kanban as an alternate view. Avoid a separate List view unless requested; the FS explorer is already the list/file view.
- Search should cover name/title, subtitle, year, platform, status, source path, and context/snippet. In File system view, search should filter/prune the visible tree in place (Notion/VS Code style), preserve matching ancestors, auto-expand matched branches while a query is active, and filter the main-pane article cards too. Do not leave the cards unfiltered while the tree is filtered; that creates a split-brain UI. Do not add a separate horizontal search-results pill strip in FS mode.
- Kanban is only another view over the same articles. Default columns may start from derived status: Todo = folder/import shell with no `vNNN` article draft, In progress = has draft versions but no completion marker, Complete = title/path/context contains posted/published/complete/final. But Max corrected that Kanban items must be movable and new columns must be addable, so treat derived status as initialization only.
- Persist Kanban customization separately from the imported article corpus. Proven pattern in Social Poster: `src/lib/article-agent/kanban.ts` normalizes `columns`, `assignments`, and per-column `order`; `/api/article/kanban` writes `data/article-workspace/kanban-state.json`; `/dashboard/articles` passes persisted columns into `ArticleWorkspace`.
- Kanban cards should support drag/drop between columns and reordering before another card. Save both assignment and order after moves. Add-column should generate a stable slug id from the label and avoid collisions (`needs_image`, `needs_image_2`, etc.).
- Clicking search results or Kanban cards should open the latest article draft in the main FS explorer/file pane, not navigate away to a disconnected detail page. In the current proven pattern, Kanban card click explicitly switches `ArticleWorkspace` back to File system view, clears the Kanban search, shows the tree, and pushes `?open=<article.openRef>` so the active draft becomes the editing/agent context.
- Do not rely on the article agent guessing “which article” from the user's last Kanban click unless the app has first made that article the active FS/editor context. Better default: click card → active file/path is set → bottom article-agent prompt operates on that active article.
- Clicking tree items should load them in the main pane:
  - text-like files are editable
  - Markdown has an edit/preview toggle
  - images render inline
  - code/JSON/YAML/text show in the same editor shell
- Preserve the text preview/editor shell style Max pointed to:
  `max-h-[650px] overflow-auto rounded-[18px] border border-[#eadfce] bg-[#f8f4ee] p-5 font-mono text-[12px] leading-6 text-[#171717]`
- Keep a compact article-agent chatbot at the bottom of the main pane with an input box. It should use the active file/path as context.

## Implementation pattern

- Server-only FS utility owns safe root parsing and text writes. Never let client paths escape workspace roots.
- Add a safe PATCH route for text edits, e.g. `/api/article/fs`, with `{ openRef, text }`.
- Use `/api/article/fs/blob?open=...` for workspace images and markdown-relative image resolution.
- Restrict browser editing to text-like extensions and sane byte limits.
- Do not make `/dashboard/articles` dependent on DB draft/run queries unless that view explicitly returns to dashboard/KPI mode.
- For board/search metadata, summarize each `data/article-workspace/articles/<slug>` folder server-side from `import-manifest.json`, latest `vNNN/article.md`, mtime, artifact count, hero image candidate, and snippet context. Also parse evolution artifacts when present: `artifacts/evals/rating.md`, `artifacts/logs/workflow.json`, `artifacts/notes/overview.md`, and source summaries from `artifacts/sources/*.json|*.md`. Cards should expose rating/max, iterations, evidence/source count, word count, cost/tokens, evaluator scores, biggest problem, feedback/improvement summary, phase log snippets, and hero provider/model/status. Include those fields in article `searchText` so agents/users can search by score, evaluator signal, source type, model/provider, or evolution problem. Manifest fields that proved useful for Notion Done imports include `title`, `subtitle`, `heroImageUrl`, `status`, `notionUrl`, `mediumUrl`, `slug`, and `versionCount`. Keep Kanban search client-side over article `searchText`; keep File-system search client-side over the loaded `ArticleWorkspaceSectionTree[]` by matching `label/section/root` and node `name/relativePath/openRef/kind`, returning only matching nodes and ancestor folders. Also run the same query through `filterArticles(articles, query)` before rendering main-pane cards.
- For movable Kanban, add pure state tests first: normalize custom columns, remove assignments/order for missing article slugs, add newly discovered article slugs to fallback columns, preserve explicit per-column order, and generate collision-free column ids. Then wire UI drag/drop + API persistence. Also encode cross-view navigation as a small pure helper/test when the full React component is too heavy for Vitest; this session added a helper asserting Kanban card open target is `files` after a direct component test hit a Vite/JSX parse limitation despite Next build/typecheck passing. Verification used `npm run test:unit -- src/lib/__tests__/article-kanban.test.ts`, `npm run typecheck`, `npm run lint`, and `npm run build`.
- When Max says only one article is “in progress,” treat Kanban state as the source of user workflow truth, not derived status. Update `data/article-workspace/kanban-state.json` so `assignments` and `order` agree: exactly the active slug in `in_progress`; article folders with usable drafts in `complete`; import shells/no-draft folders in `todo`. Keep the default columns locked unless Max asks to restructure columns.
- Kanban hero cards need robust server-side image fallback. `summarizeArticleDirectory()` should not depend only on manifest/version metadata; fallback through `artifacts/images/hero-image.json` or `images/hero-image.json`, then scan local `artifacts/images/` and `images/` for image files, preferring `hero`/`cover`/`generated-image` names and de-prioritizing `overlay`/`small`. Existing images missing from cards is usually a metadata derivation bug, not a UI-placeholder problem.
- Browser image verification pitfall: offscreen lazy-loaded card images report `complete: false`/`naturalWidth: 0` until scrolled into view. Verify suspected broken local images with direct `curl` to `/api/article/fs/blob?open=...` first, then scroll the Kanban column and re-check visible images in the browser. Do not count lazy offscreen images as failures.
- Next image config pitfall: adding `images.localPatterns` for only `/api/article/fs/blob` or one logo path can accidentally revoke Next's default “all local images allowed” behavior and cause `Invalid src prop` / 500s for existing local images during dev reload. For Social Poster article FS blob previews, preserve broad local support with `localPatterns: [{ pathname: "/**" }]` unless there is a deliberate security hardening plan, while keeping `remotePatterns` for external providers. After changing this, verify `GET /dashboard/articles`, direct `/api/article/fs/blob?open=...`, browser console, and `npm run build`.
- For Notion Done article imports, keep them as first-class article memory rather than a separate one-off export. Proven pattern: add/run `npm run articles:import:notion-done` (`scripts/import-notion-done-article-workspace.mjs`) to create `data/article-workspace/articles/notion-done-<title>-<id>/v001/article.md`, `v001/version.json`, `import-manifest.json`, `artifacts/sources/notion-page.json`, `artifacts/sources/notion-blocks.json`, `artifacts/images/hero-image.json` when only an external image URL is available, and `artifacts/evals/evolution-notes.md`. Cards in `/dashboard/articles` should display imported title/subtitle/hero when present so agents and Max can visually browse finished references.
- For Medium and medium-generator corpus consolidation, import into the same Social Poster FS workspace rather than creating a separate browser/database view. Proven import command added during this session: `npm run articles:import` backed by `scripts/import-medium-article-workspace.mjs`. It should scan/copy known article roots into `data/article-workspace/articles/<slug>/vNNN/article.md` plus `artifacts/{images,sources,evals,prompts,diffs,logs,notes,original}`. Skip secrets/private exports (`.env`, credentials, tokens, subscriber/email CSVs). Missing legacy roots are expected on some machines; report them, but do not fail the whole import if other roots succeed.
- Source/evolution summaries must read the imported artifact shapes, not just the happy-path files. Include discovery paths for `sources.json`, `sources/sources.json`, `artifacts/sources/{sources,evidence,research,web-research,notion-page,notion-blocks}.json`, `artifacts/logs/workflow.json`, `artifacts/original/{sources,evidence,research}.json`, plus the same source/workflow variants under each `vNNN/`. Parse JSON values as arrays or objects; Notion block exports are array-shaped and should not be silently dropped by a `readJsonRecord()` object-only helper. Evidence counting should recurse through generated/imported nested keys such as `webResearch`, `powerExamples`, `personalMoments`, `examples`, `directQuotes`, `statistics`, `research`, `sources`, and `findings`. Source labels may live under `scenario` or `details`, not only `title/source/url`. Add/extend focused tests in `src/lib/__tests__/article-evolution.test.ts` before declaring this wiring complete.
- When a root `articles` directory is selected in FS view, show article cards above `DirectoryContents`. When a single article directory is selected, show a hero summary with Notion/Medium source links and an "Open latest draft" action. This keeps the VS Code-style explorer while adding scannable article memory; avoid adding separate dashboard chrome.
- If adding a new prop from top-level workspace state into `PreviewBody`/`ArticleDirectoryPreview`, wire the type signature and all call sites in the same pass. A small session pitfall: adding `query={query}` at the call site without updating `PreviewBody` parameters would have broken typecheck; run `npm run typecheck` immediately after this class of UI wiring.

## Verification

Run:

```bash
npm run lint -- --max-warnings=0
npm run typecheck
npm run build
```

For local visual QA when normal Supabase auth blocks the page, start an isolated bypass dev server on another port and test there:

```bash
DISABLE_AUTH=true PORT=3001 npm run dev -- --hostname 127.0.0.1 --port 3001
# then open http://127.0.0.1:3001/dashboard/articles
```

Use browser QA to type a query into the left explorer search and confirm both the visible tree count and the main article cards narrow. Examples from 2026-05-05:

- `aeo` filtered `347` items to `13` while the tree remained nested under Articles → slug → artifacts/original/v001.
- `notion-done claude code tasks` filtered `518` items to `14` and showed the single matching Notion Done card: “Claude Code Tasks: The Missing File System for AI Autonomy”.

For Notion Done import integrity, run a quick manifest probe:

```bash
python - <<'PY'
import json, pathlib
root = pathlib.Path('data/article-workspace/articles')
manifests = [json.loads(p.read_text()) for p in sorted(root.glob('notion-done-*/import-manifest.json'))]
print({
  'notion_done_manifest_count': len(manifests),
  'with_subtitle': sum(bool(m.get('subtitle')) for m in manifests),
  'with_hero_image_url': sum(bool(m.get('heroImageUrl')) for m in manifests),
  'all_have_article_md': all((root / m.get('slug','') / 'v001' / 'article.md').exists() for m in manifests),
  'all_have_artifact_dirs': all(all((root / m.get('slug','') / 'artifacts' / d).exists() for d in ['images','sources','evals']) for m in manifests),
})
PY
```

Also search the Articles UI for removed labels when Max asked to remove dashboard chrome:

```bash
rg "DB Drafts|Imported FS|Needs Review|Published|Medium Automation|Database Drafts|Recent Runs|No DB drafts yet|No runs yet" src/app/dashboard/articles src/components/articles
```
