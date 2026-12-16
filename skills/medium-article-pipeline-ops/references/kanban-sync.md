# Kanban / workspace sync (medium-automation → social-poster)

Used when Max (or a delegated agent) asks to sync recent article drafts into the
smmagent.app Kanban review view — i.e. add/update `kanban-state.json`
assignments AND copy article files into the workspace tree.

## Layout

- Kanban state: `/Users/maxpetrusenko/Desktop/Projects/social-poster/data/article-workspace/kanban-state.json`
  - `columns`: fixed `todo` / `in_progress` / `complete` (id + label + locked)
  - `assignments`: `{ "<slug>": "<column-id>" }` — one entry per reviewed article
  - `order`: `{ "<column-id>": ["<slug>", ...] }` — display order per column; every
    assignment slug must appear in its own column's order array (consumer
    `normalizeOrder` silently drops slugs placed in the wrong column)
  - `updatedAt`: ISO timestamp — bump on every write
- Workspace tree: `data/article-workspace/articles/<slug>/` — per-article files:
  `article-vN.md` (latest draft), `article-medium.md` (latest Medium export),
  `overview.md`, `version.json`, `state.json`, `publish-proof.json`,
  `schedule-proof.json`, `workflow.json`, `hosted-preview-manifest.json`
- Source of truth: `/Users/maxpetrusenko/Desktop/Projects/medium-automation/articles/<slug>/`
  (article-vN.md files, version.json, overview.md, state.json, proofs)

## Consumer code (read before writing)

- `src/lib/article-agent/kanban.ts` — `normalizeArticleKanbanState()`: assignments
  fall back to `todo` for unknown slugs; order rebuilds from assignments; missing
  slugs get appended to their column's order.
- `src/lib/article-agent/workspace.ts` — `listArticleWorkspaceArticleSummaries()`
  merges dir summaries with kanban assignments; dir slug == assignment key.
- `src/app/api/article/kanban/route.ts` — GET returns `{columns, articles}`; PUT
  validates schema (zod) then persists. So a synced file appears in the smmagent
  Kanban view with NO code changes.

## Sync procedure (validated 2026-08-16)

1. Read kanban-state.json; note existing assignments + valid column ids.
2. For each target slug with desired status:
   - already in `assignments` with matching status → **keep** (existing_kept)
   - present but wrong status → update assignment + move slug in `order`
   - absent → add assignment, append slug to `order[<column>]`
3. Preserve ALL unrelated assignments and their order entries verbatim.
4. Bump `updatedAt` to `now` UTC ISO; write back with 2-space indent, trailing newline.
5. Create workspace dirs: copy from medium-automation source of truth —
   - latest `article-vN.md` (highest N; regex `article-v(\d+).md`)
   - `article-medium.md` if present; `article.md` only if no article-vN exists
     (hermes-agent-control-room pattern: plain `article.md` + `article-medium.md`)
   - light metadata: `overview.md`, `version.json`, `state.json`,
     `schedule-proof.json`, `publish-proof.json`, `workflow.json`,
     `hosted-preview-manifest.json` when present
   - do NOT copy evals/, research/, sources/, section-images/, *.png (multi-MB)
6. Verify:
   - kanban JSON parses; every assignment value is a valid column id
   - every slug in `order[col]` has `assignments[slug] == col`
   - each new dir has a non-trivial article file (10KB+ typical) or schedule-proof

## Status mapping heuristics (from observed runs)

- `complete`: published (publish-proof.json) OR scheduled with proof
  (schedule-proof.json / version.json schedule block)
- `in_progress`: draft awaiting schedule (state.json `draft_ready_awaiting_schedule`,
  or version.json mediumDraft unpublished/not-scheduled)
- Scheduled slugs may have NO article md in the repo — only `schedule-proof.json`
  (article body lives on Medium/preview URL). That's fine; copy the proof and note it.
- Some drafts have only `article-vN.md` with no overview/version — copy the draft,
  dir status still valid.

## Worked example (2026-08-16)

15 target slugs → 8 added (incl. `youtube-ai-agent-loops-human-loop-7clj8ih784q`
which had only schedule-proof.json; `smm-agent-draft-before-publish` which already
had a fully-synced workspace dir — only its kanban assignment was missing),
0 updated, 7 kept (answer-engine-optimization, claude-code-tasks,
why-bad-people-win, the-death-of-todo, illusion-context-window,
the-productivity-lie, russian-scientist-kailash). Final: 91 assignments
(todo 1 / in_progress 4 / complete 86), 7 dirs created.
