---
name: gbrain-write-ops
description: "Use when writing or indexing GBrain pages from Hermes."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [gbrain, brain, operations, broker, manager]
    related_skills: [gbrain:brain-ops]
---

# GBrain Write Operations (from Hermes)

## When to Use

- Creating or updating pages in the manager brain (`/Users/maxpetrusenko/Desktop/Projects/manager/brain/`) — "add brain ...", "save ... to brain", "note this in the brain".
- Indexing/verifying brain pages via `gbrain sync` / `gbrain get` / `gbrain search`.
- When `gbrain sync` fails to index a brand-new page (dirty/diverged manager repo), use the broker-gated put escape hatch below.

Canonical brain = markdown under `/Users/maxpetrusenko/Desktop/Projects/manager/brain/`. Pages need YAML frontmatter (type/title/created/summary/read_when). User's direct statements are highest-authority data — attribute them `[Source: User, YYYY-MM-DD]`.

## Normal write path

1. `write_file` the page at `manager/brain/<area>/<slug>.md` (e.g. `max-private/travel/...`).
2. `cd /Users/maxpetrusenko/Desktop/Projects/manager && scripts/agent-gbrain sync` — the wrapper allows `sync` directly only when PWD is the manager repo.
3. Verify: `gbrain get <slug>` returns the page. Tracking status and a green `sync` exit do NOT prove the page is indexed; only `gbrain get`/`gbrain search` do. If it is missing, use the broker-gated `put` below (see the tracked-but-never-indexed case).

## Escape hatch — sync wedged (verified 2026-08-13)

Symptom: page written + staged, sync runs, but `gbrain search`/`gbrain get` still return `page_not_found`. Two INDEPENDENT root causes (both verified 2026-08-16):

1. **Diverged repo wedges `git_pull`**: the manager repo's `git pull` fails (`fatal: Need to specify how to reconcile divergent branches` — e.g. 7 local / 16 remote commits), so sync's `git_pull` phase errors and brand-new pages never get indexed. If you only need to index, not pull: `scripts/agent-gbrain sync --no-pull`.
2. **Untracked files are invisible to sync**: gbrain sync diffs GIT-TRACKED content. Pages on disk that were never `git add`ed (e.g. `brain/max-private/media/*.md` — check `git ls-files brain/... | wc -l`) are NOT seen by sync, even with `--no-pull` (verified: sync exited 0, imported 0). Untracked pages have two index paths — try the plain directory import first: `gbrain import <dir> --no-embed` ignores git state entirely, needs no broker approval, and is the right move when you do NOT intend to commit the pages (verified: 32 pages imported in 2.1s, 246 chunks, `gbrain get <slug>` serves the page afterwards). Commit the files first if they belong in the repo, or fall back to broker-gated `gbrain put` when the import path is refused or the tree is wedged. **`git add` is NOT committing**: a staged-only new page syncs to `0 imported` and stays `page_not_found`, while `git commit` + re-sync imports it (`+1 added`, chunk count printed). Commit the page, then sync; keep the broker `put` path for trees where sync is already wedged.
3. **Tracked-but-never-indexed pages are also skipped**: being `git ls-files`-tracked does NOT guarantee the page ever entered the engine index; `sync` can exit 0 and print "Already up to date" (which only refers to the `git_pull` phase) while importing zero pages. A page that predates the index, was added after the last successful import, or was dropped/reset can be absent from search despite existing as committed markdown. `git ls-files --error-unmatch <file>` proves it is tracked, NOT that gbrain knows it. Treat sync's import as unverified for ANY page you just wrote or edited — never trust tracking status or a green sync exit, only a `gbrain get`/`gbrain search` hit.
4. **A page committed AFTER the sync's pinned target is not in the drained range.** The run prints `resuming checkpoint: N file(s) already done; draining <a>..<b> (pinned target)` — the range ends at the commit THAT RUN pinned, not at your new HEAD, and the run can still finish green with `+N added / ~M modified` plus a chunk count while your file was never in scope. FIX FIRST: re-run the exact same `sync --repo <path> --no-pull --no-embed --skip-failed` now that HEAD includes your commit; the checkpoint advances and imports it (verified: a brand-new committed page read `page_not_found` after the first green sync, and the identical re-run imported 16 files including it). Do this BEFORE the broker `put` below — the re-run is cheaper and it is the path that worked where `put` did not.

**Filing verified third-party link collections (research dumps, "update the brain with links"):**
check every URL before writing (`curl -sL -o /dev/null -w '%{http_code} %{url_effective}'`), keep the
checked status beside links that 403/challenge to curl, and prefer official primary sources over
blog/AI-summary claims — for Anthropic certs the four official exam-guide PDFs and the public
Skilljar catalog pages (`anthropic.skilljar.com/...-certification`) carry the real fees, item
counts, pass scores and domain weights, while AI-Mode summaries invented a price range and a
"coming soon" status. Mark unverified vendor claims as such in the page instead of dropping them.

Don't fight sync on a dirty/diverged tree. Use broker-gated `gbrain put` — the user's explicit ask IS human intent:

```bash
cd /Users/maxpetrusenko/Desktop/Projects/manager
RID=$(scripts/agent-broker request --action gbrain:put --risk normal --scope max-private \
  --command "gbrain put <slug>" 2>&1 | grep -oE 'req_[0-9A-Za-z_]+' | head -1)
AGENT_BROKER_HUMAN_APPROVAL=1 scripts/agent-broker approve --request-id "$RID"
scripts/agent-gbrain put --request-id "$RID" <slug> < brain/<path>/<page>.md
gbrain get <slug>   # MUST return the page
```

Bulk-index many untracked pages with a shell loop (one broker request per page; 22 pages ≈ 2 min): derive slug `max-private/media/<page>` from `brain/<area>/<page>.md`, then request → approve → `scripts/agent-gbrain put --request-id "$RID" "$slug" < "$f"` → verify each. VERIFY BY GREPPING get output, never `$?` — `gbrain get` exits 0 even on `page_not_found` (a loop checking `$?` reported a false 22/22 in a real run). `gbrain search` also truncates its default result set; confirm ranking with `--limit 50 | grep <slug>`.

- **Edited (not new) pages: commit first, then sync.** Incremental sync walks commits from its checkpoint, so uncommitted WORKTREE edits to a tracked page are invisible (`git status` shows `AM`) and sync reports `0 imported / N unchanged` while `gbrain get` keeps serving the old body. Verified 2026-09-11 fix: `git add <page> && git commit -q -m "docs(brain): ..."` then `scripts/agent-gbrain sync --repo /Users/maxpetrusenko/Desktop/Projects/manager --no-pull --no-embed --skip-failed` → `Synced <old>..<new>: +1 added`, and `gbrain get <slug>` shows the new section. Prefer this over the broker `put` path for a simple doc edit.
- **Add `--skip-failed` when sync prints `Sync BLOCKED ... N file(s) failed to parse`.** The failure checkpoint is preserved, so a plain re-run imports 0 pages and the failures look like a parse problem when they are DB-level (`heap tid from index tuple ... points past end of heap page line pointer array` — PGLite index corruption, see the section above). `--skip-failed` lets the rest of the tree import while the corrupt-index files stay pending.
- **An embed-quota failure prints the SAME `Sync BLOCKED ... N file(s) failed to parse` line and is NOT a parse problem.** The failure detail says `EMBEDDING_QUOTA: 1` and the run also refuses to bank anything (`banked 0 file(s) this run; next 'gbrain sync' resumes from the checkpoint`), so the page that was imported is thrown away with it. Do not go rewriting frontmatter, and do NOT reach for `--skip-failed` here — that marks YOUR new page as a failed file and leaves it unindexed, which is the opposite of what you want. Repeat the import with the embed step off: `scripts/agent-gbrain sync --repo <manager repo> --no-embed` → `+1 added`, chunks created, `gbrain get` serves the page (text-only: keyword search works, vectors do not until an embed run succeeds). A `sync --dry-run` that prints NO file list at all while `gbrain get` answers `page_not_found` for a page you just wrote is the uncommitted-file signature — commit it and re-run before trying any escape hatch.
- **A dead embedder degrades a STANDALONE `gbrain embed` but silently BLOCKS a `gbrain put` — distinguish the two or you will report a failed write as success.** A standalone `gbrain embed <slug>` on a page that ALREADY exists failing on `You have no credits remaining` (OpenAI `text-embedding-3-large`, 3 attempts) is degraded semantic recall only: keyword `gbrain search` still resolves the page, so report degraded recall and name the local gateway (`llm.maxpetrusenko.com`, `nomic-embed-text`) as the cheap re-embed path. The SAME embed failure inside a write path is a different animal: `gbrain put` chunks AND embeds in one operation, and it can emit only the embedder line and still **exit 0** while the page never lands — `gbrain get` then answers `page_not_found`. Never read a `put` exit status as indexed; read the page back. When the embedder is unavailable, index text-only instead: `gbrain sync --no-pull --no-embed --skip-failed` prints `Text imported. Run 'gbrain embed --stale'` and commits the page without embeddings — write and verify now, re-embed later. Diagnose the embedder itself with `gbrain doctor` (`embedding_provider` probe, `embeddings: N% coverage`, `embed_staleness`, `embedding_env_override`).
- **Search aliases earn their place.** A page whose title is a codename (WINGMAN) will not answer `gbrain search "parking lot interview"`. Append a literal-aliases line listing the phrases an agent will actually type, then re-verify the exact phrase returns the page.

Gotchas:

- Broker request IDs look like `req_20260813230316_42369274` — NOT UUIDs. Grep for `req_[0-9A-Za-z_]+`; a UUID regex finds nothing.
- `scripts/agent-gbrain` gates `put` and `dream` with a broker `--request-id` ALWAYS; `sync` only when PWD is the manager repo.
- `--risk normal --scope max-private` for Max-private pages; `--scope shared` for shared ops pages.
- After a successful put, the slug is the repo-relative path WITHOUT the `brain/` prefix: `max-private/travel/foo`, not `brain/max-private/travel/foo`. That is not exclusive: `gbrain list` prints slugs WITH the `brain/` prefix and the prefixed form also answers `get` (verified 2026-09-12), so probe both rather than assuming the no-prefix form is the only one.
- **`gbrain list` is not an inventory and cannot prove absence.** On a ~5,600-page DB `gbrain list -n 3000` returned 51 rows. A page can be indexed and searchable while `list` never shows it, so never conclude a page is missing from `list` output — decide with `gbrain get <slug>` (both forms) and `gbrain search "<distinctive body phrase>"`, which is also the only read-back that proves YOUR edit (not an older snapshot) is what the index now serves.
- **The same page answers to two slugs and one can be a STALE alias.** Probe BOTH forms — the no-prefix repo-relative slug (`shared/projects/<page>`) and `brain/<path-without-.md>` — and accept a hit only when the returned body contains a marker string unique to your edit. Which form resolves is NOT stable: a brand-new page has answered `page_not_found` on the no-prefix slug while `brain/<path>` served the fresh body. A `gbrain search` hit proves nothing on its own — search surfaces whichever slug the index holds, and that slug can serve an OLD snapshot of the same page. This bites EDITED pages too, not just new ones: sync printed a green "Already up to date" and never re-imported the edit; only the broker `put` refreshed the index, after which the no-prefix slug served the new content while the `brain/...md` alias still served the old. Confirm you read the fresh copy by diffing byte size or grepping for a marker string unique to your edit.
- The put response may show `write_through.written: false / no_repo_configured` — that is fine; the page IS in the engine index. Verify with `gbrain get`, not the response flags.
- Fixing the underlying divergence (`git config pull.rebase false` + reconcile) is a separate cleanup; until then, treat sync as unreliable for brand-new pages.

## PGLite index corruption (verified 2026-08-16)

Symptom: `gbrain put` (and sync inserts) fail with a heap-tid error naming an index:

```
heap tid from index tuple (2037,5) points past end of heap page line pointer
array at offset 353 of block 20 in index "pages_generation_idx"
```

Reads still work (`gbrain search`, `gbrain get`, `gbrain doctor`) — only INSERTs into the corrupted index fail, so a brand-new page written to canonical markdown never becomes searchable. This is a broken Postgres index inside the PGLite DB at `~/.gbrain/brain.pglite`, NOT a repo divergence (the sync-wedge escape hatch above does NOT help; `put` fails with the same heap-tid error on retry).

Safe posture:
- The canonical markdown page IS written and is the durable source of truth ("GBrain indexes are generated runtime state"). Record the page + the blocker honestly; do not claim the page is searchable.
- Do NOT delete/overwrite `~/.gbrain/brain.pglite` without a timestamped backup first (`cp -R ~/.gbrain/brain.pglite ~/.gbrain/brain.pglite.<ts>`). Broken backups from earlier occurrences exist (`brain.pglite.broken-20260627-015327`, `brain.pglite.bak`) — this corruption predates the current session.
- VERIFIED REPAIR (2026-08-16): REINDEX the corrupt index with the SAME pglite version gbrain pins, via a bun script. Recipe + traps (REINDEX TABLE fails on the pg_trgm GIN index, 58P01; must use `db.exec()` not `db.query()`; import the pinned pglite straight from bun's install cache): `references/pglite-index-repair.md`. `gbrain self-upgrade` was NOT needed.
- If the mini/maxiclaw has its own gbrain with its own PGLite, the two engines are independent — syncing the repo to the mini (`rsync -az --delete` of `manager/` with build/state/apps exclusions, or git clone) + `gbrain sync` per host is the durable multi-host sharing path; engine indexes stay per-host runtime state. Mini gotchas (agent-gbrain wrapper path hardcoding, private-repo transfer, 0.44 embedder default needing ZEROENTROPY_API_KEY): `references/second-host-gbrain-wiring.md`.

## A page sync refuses is skipped in SILENCE, with no failure record (verified 2026-09-29)

Observable behaviour: a committed, tracked, well-formed new brain page is never imported, nothing is
written to `~/.gbrain/sync-failures.jsonl`, and the run prints **`Already up to date.`** — for the
brand-new file, and again after a `git mv` rename plus a frontmatter fix. Reproduced with
`brain/shared/ops/declarative-attention-2609.02737.md` (`type: technique`, dotted version suffix):
the same commit's `docs/logs/<date>.md` imported (`+1 added`) in the previous run, the brain page did
not, and the sync bookmark advanced past both commits — so a later re-run cannot rescue it.

SUSPECTED cause (NOT proven): the active schema pack (`schema_pack: gbrain-base-v2` in
`~/.gbrain/config.json`) decides per-file scope, so a `type` outside the pack is dropped. Do not
report this as the cause without evidence — `--full --dry-run` prints only a COUNT (`N file(s) would
be imported from <path> @ <sha>`), never the file list, so it cannot confirm or deny one file's scope.
What IS verified is the pair of fixes below.

Diagnose and fix:

1. Read a SIBLING page's real frontmatter before inventing your own: `gbrain get <sibling-slug>` —
   `brain/shared/ops/*` pages are `type: ops` with a `summary: >-` block, not `type: ops-note`,
   `technique`, `concept`, or the generic template. Check the area's index page too.
2. Keep the filename plain: a dotted version suffix (`<topic>-2609.02737.md`) does not help and the
   pack's per-file regexes are the gate — rename to `<topic>.md`.
3. Commit the frontmatter + filename fix, and if sync STILL prints `Already up to date`, index the
   page directly instead of fighting the pack: `gbrain put <slug> < brain/<area>/<page>.md`. This
   writes the engine index only (`write_through.written: false / no_repo_configured` is expected and
   harmless) and needs no broker id on the main Mac — verified: the page was searchable immediately
   after `put` while a plain sync refused to touch it.
4. Verify with `gbrain search "<distinctive body phrase>"` (rank, not just presence) and
   `gbrain get <slug>`; `gbrain list` cannot prove anything about a single page.

If sync still refuses after both fixes, stop diagnosing and index directly — the page matters more
than the mechanism.

## Page content pitfalls

- **Quote YAML frontmatter scalars that contain `colon + space`.** A `summary:` value like `German guide: e-cigarettes vs vaporizers` or `overview records published: false` is a plain scalar in YAML — the `: ` inside parses as a mapping and the whole frontmatter fails to load (`mapping values are not allowed here`). Wrap any summary/description value containing `: `, `#`, or other flow indicators in double quotes. Verified 2026-08-16: two batch-written brain pages failed validation on exactly this.
- **Batch-write, then validate every page's frontmatter before declaring done.** When writing several pages at once (e.g. one per article package), compose all of them in one script, then run a validator over every `*.md` in the target dir: regex `^---\n(.*?)\n---` + `yaml.safe_load`, asserting required keys (`type`, `project`, `status`, `created`, `updated`, `summary`, `read_when`). Catches quoting breaks and missing keys in one pass.
- **Never invent missing fields in artifact-derived pages.** A date/URL/rating absent from source artifacts is written as `not recorded` (frontmatter and body), never guessed.
- **Match the area's local frontmatter convention, and read that area's index first.** `brain/shared/machines/*.md` uses `type: machine` with `owner` / `brain_scope` / `roles` / `updated` rather than the `created` / `summary` / `read_when` set used elsewhere, and `brain/shared/machines/README.md` states what a host page must answer (what runs there, how an agent reaches it, what it must never hold, how to verify it). Copy the neighbouring pages and answer the index's questions; a new host page that follows the generic template looks wrong beside the rest of the set. Same for scope policy: the README also declares which brain areas each host may index, so add the host's line there rather than assuming.

- **A page that answers `gbrain get` may have NO markdown source anywhere.** Pages created through the API/`put` path live only in the engine index, so a slug can serve a full body while `search_files (target='files')` / `git ls-files` on BOTH hosts return nothing (the mini's `max-private/career` and application pages are like this — the index is the only copy). Before promising to "update the existing page", locate its source file: `git ls-files | grep <slug-or-topic>` plus a filename glob for the slug and its topic words, on the local clone AND `ssh mini`. When there is no source file, write a NEW page that states the correction and cross-links the topic, and say plainly that the older page is index-only — never promise an append into a file that does not exist.

## Multi-lane enrichment pattern

For "add this known option to the brain" asks: write the page immediately from the user's direct statement (highest authority), then fan out parallel research lanes (discounts, nearby alternatives, pricing context) and enrich the same page when they return. Never block the write on research completion.

## Landing a manager-repo change: stage only your paths, then run the gates

The manager repo's working tree holds several lanes' uncommitted work at once, and the SAME file can carry both another lane's WIP and your edit — a `brain/shared/machines/<host>.md` whose diff was ~296 lines when only the last ~18 were yours, or a `docs/logs/<date>.md` with another lane's 250-line entry you need to append under. Treat `git diff --stat` on any file you are about to commit as part of the write.

1. **Stage exact paths, never `git add -A`.** `git add <your new page> <your edited file>`, then read `git diff --cached --name-only` back before committing. **Never chain `git add … && git commit` in one command**: the index often already holds another lane's staged renames (`RM old -> retired/old`), so your commit silently sweeps their WIP in. Run the `git add`, THEN inspect, and unstage theirs with `git reset -q HEAD -- <their paths>` (plain `git restore --staged` leaves rename deletions staged) before committing.
2. **Do not commit a shared file wholesale just to land a cross-link.** Prefer the new file alone and leave the pointer edit sitting in the shared file with a note saying so — committing another lane's unfinished notes as canonical is worse than a missing pointer. If the cross-link really must land, stage only your hunk.
3. **Pair every brain write with a dated entry in `docs/logs/<YYYY-MM-DD>.md`.** That log is the nearest thing to a process-telemetry store (there is no separate one) and the evidence gate reads it.
4. **Expect the repo's gates to judge the whole working tree, not your diff.** `scripts/agent-ci` fails on another lane's trailing-blank-line nit in a file you never touched — report that finding instead of fixing their file. `scripts/agent-control-gate --phase done` refuses to evaluate at all unless you pass `--process-telemetry --telemetry-ref "<the docs/logs entry you just wrote>"`; without those flags it exits on usage.

## Brain writes FROM the main Mac go over ssh to the mini (verified 2026-09-18)

**UPDATE 2026-09-23: the main Mac now HAS a manager clone at
`/Users/maxpetrusenko/Desktop/Projects/manager` and its own GBrain engine whose `default` source
points at that path (`gbrain sources list`). The no-manager premise below no longer holds.**
Current primary path: write the page in the local clone, stage your two paths (page + `docs/logs`),
commit, then `scripts/agent-gbrain sync --repo <local manager> --no-pull --no-embed --skip-failed`
(PWD must be the manager repo; this host's sync needs no broker id), then `gbrain get`. Verify the
slug form: locally the page answers as `brain/<area>/<file>` (no `.md`) and keyword `gbrain search`
finds it. The local clone can be diverged (`ahead N, behind M` of origin) — that is fine for
`--no-pull` indexing and it is NOT a reason to skip the local write.

Mirror the SAME page to the mini when the fleet brain should have it (the mini holds career pages
that never existed in the local clone, e.g. `brain/max-private/career/*`). Those mini pages are
UNTRACKED (`git ls-files brain/max-private/career | wc -l` = 0), so mini sync cannot see them:
scp the file into `brain/<area>/` and index it with `gbrain import <dir> --no-embed` (no broker
approval, verified: 12 pages imported, then `gbrain search` resolved the new page). Mini slugs for
imported pages come out basename-only (`claude-certification-program-2026-09-23`), not
path-prefixed — probe with `gbrain search` when `gbrain get` misses.

Legacy procedure (still valid for trees where only the mini has the brain):

1. Compose the page locally, `scp` it to `mini:/tmp/`, then on the mini move it into
   `brain/<area>/` and `git add` **that exact path only** (the mini's tree carries other lanes' WIP).
2. `git commit` — an uncommitted page is invisible to sync.
3. `scripts/agent-gbrain sync` on the mini ALWAYS requires a broker request-id (unlike the main
   Mac, where `sync` is allowed when PWD is the manager repo):
   `RID=$(scripts/agent-broker request --action gbrain:sync --risk high --scope shared --command "$CMD" | grep -oE 'req_[0-9A-Za-z_]+' | head -1)`,
   then `AGENT_BROKER_HUMAN_APPROVAL=1 scripts/agent-broker approve --request-id "$RID"`, then
   `scripts/agent-gbrain sync --request-id "$RID" --repo <abs manager path> ...`.
   **The approved `--command` string must be byte-identical to the command you then run** — the
   broker stores a hash and a shorter/longer variant fails with `command hash mismatch`
   (expected/actual hashes). Copy the same `$CMD` variable into both.
4. Add `--no-embed` while the OpenAI embed quota is exhausted; expect `Text imported` and
   degraded (keyword-only) semantic recall.
5. Verify with `gbrain get <slug>` and grep for a marker unique to the new page. On the mini the
   form that resolved was `brain/shared/ops/<page>` (prefixed, no `.md`) while the no-prefix
   repo-relative form returned `page_not_found` — the resolved form is not stable, probe both and
   trust only a body-marker hit.
6. **Put `$HOME/.bun/bin` on PATH before calling `scripts/agent-gbrain`, or the sync silently does
   nothing.** The wrapper shells out to `bun`, so on a host where bun lives in `~/.bun/bin` an ssh
   call that exports only `~/.local/bin` prints `env: bun: No such file or directory` and skips the
   import while the rest of your script keeps running green. Pin it in the same `export` line as the
   rest of the PATH (`export PATH="$HOME/.bun/bin:$HOME/.local/bin:$PATH"`), and judge the run by
   the printed `Synced <old>..<new>: +N added` / `~M modified` line plus a read-back — never by the
   script's exit code.
7. **Date the frontmatter from `date`, not from the session's start banner.** A long-running or
   resumed session displays a start date that has drifted, so a page written "today" can carry a
   `created`/`date`/`updated` one day early, and the appendix's retrieval date with it. A wrong date
   in a durable page is a factual error that needs its own commit AND its own re-sync to correct
   (the file edit alone leaves the index serving the old frontmatter), so check the clock once
   before writing the frontmatter rather than reconstructing the date from context.

**Filing a "how to do X" method page:** put it in `brain/shared/ops/<topic>-playbook.md` with the
ops-tooling frontmatter set (`type`/`title`/`scope`/`status`/`created`/`date`/`updated`/`read_when`)
and append the raw source transcript as a page appendix. `brain/max-private/media/youtube-*.md` is
NOT the home for a method page — that area holds Medium article-package memory (frontmatter
`type: project-memory`, `project: medium-articles`), so filing a tutorial there invents a new
convention beside the real one.

## Sensitive findings need explicit sign-off

Do NOT write a page whose subject is materially adverse to the user without asking
first — licensing or provenance exposure, potential infringement, a legal dispute, a
security incident, an active conflict with a third party. The brain is durable shared
state: such a page creates a permanent written record that outlives the question that
prompted it, and it is often the record itself, not the finding, that carries the risk.
Report the finding in conversation and let the user decide what gets persisted.

When asked "did you save anything to the brain / memory?", answer from a fresh audit of
each store, never from recollection — `gbrain get`/`gbrain search` for the index,
`ls -la` mtimes on `~/.hermes/memories/MEMORY.md` and `USER.md` for memory (a timestamp
older than the session start proves zero writes), `grep -ril` for a topic sweep. State
the count per store, including the zeroes.

Do not over-delete on a general instruction. A blanket "stop writing to the brain" (or
"remove it back") targets the write in front of you, NOT pages the user explicitly
commissioned earlier. Remove only what the instruction clearly covers, then say plainly
what you left in place and offer it for removal. Deleting a page the user asked for is
worse than leaving one they did not.

## Rolling back a brain write

To undo a page (wrong content, sensitive subject, user retraction):

1. Check whether it ever reached the index: `gbrain get <slug>`. `page_not_found` means
   it was never imported — no index cleanup is needed even though the file existed (an
   interrupted or failed `put` leaves the index clean).
2. `git reset <file>` to unstage, then `rm` the markdown page.
3. If it IS indexed, evict it: `gbrain delete <slug>`. Removing the markdown alone does
   NOT evict an entry that was already imported — the index is separate generated state
   ("GBrain indexes are generated runtime state").
4. Re-verify with `gbrain get <slug>`, and sweep `gbrain search "<distinctive phrase>"`
   as well. A stale alias slug can keep serving a page after the canonical slug is gone.

Never report a rollback as complete on the strength of the file being gone. Confirm the
index separately, and confirm the working tree separately (`git status` on the page path)
— the repo routinely carries other agents' uncommitted work, so read the status output
rather than trusting that a clean-looking tree means your change was the only one.
