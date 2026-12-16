# PGLite index corruption repair — verified recipe (2026-08-16)

Fixes: `gbrain put` failing with
`heap tid from index tuple (2037,5) points past end of heap page line pointer array at offset 353 of block 20 in index "pages_generation_idx"`
Reads still work (`search`/`get`); only inserts into the corrupt btree index fail.

## Environment facts that make this repair possible

- gbrain is a **bun source script**, not a compiled binary:
  `~/.local/bin/gbrain -> ~/.bun/bin/gbrain -> ~/.bun/install/global/node_modules/gbrain/src/cli.ts`
- The engine version gbrain pins: `grep pglite ~/.bun/install/global/node_modules/gbrain/package.json`
  → `"@electric-sql/pglite": "0.4.3"` (embeds PG 17 — matches `cat ~/.gbrain/brain.pglite/PG_VERSION`).
  pglite 0.2.x embeds PG 16 and will NOT open a PG 17 data dir — version match matters.
- The pinned package is already extracted in bun's cache — import it directly, no npm install:
  `/Users/<user>/.bun/install/cache/@electric-sql/pglite@<ver>@@@1/dist/index.js`
  (find exact dirs with `ls /Users/<user>/.bun/install/cache/@electric-sql/pglite@*`)
- Broken-backup precedents exist: `~/.gbrain/brain.pglite.broken-20260627-015327`, `brain.pglite.bak` —
  this corruption class has happened before. ALWAYS timestamped `cp -R` backup first.

## Recipe

1. Confirm no gbrain process is running and `~/.gbrain/.locks/` is empty.
2. Backup: `cp -R ~/.gbrain/brain.pglite ~/.gbrain/brain.pglite.backup-$(date +%Y%m%d-%H%M%S)` (~300 MB).
3. Script (bun, run from any temp dir):

   ```ts
   // /tmp/gbrain-reindex/reindex.ts
   import { PGlite } from "/Users/<user>/.bun/install/cache/@electric-sql/pglite@0.4.3@@@1/dist/index.js";
   const db = new PGlite("/Users/<user>/.gbrain/brain.pglite");
   await db.waitReady;
   const c = await db.query("SELECT count(*) AS n FROM pages");   // sanity before
   console.log("pages before:", JSON.stringify(c.rows));
   await db.exec("REINDEX INDEX pages_generation_idx;");          // db.exec, NOT db.query
   console.log("reindex ok");
   const c2 = await db.query("SELECT count(*) AS n FROM pages");  // sanity after: count unchanged
   console.log("pages after:", JSON.stringify(c2.rows));
   await db.close();
   ```

4. `bun /tmp/gbrain-reindex/reindex.ts`
5. Verify end-to-end: scratch page `gbrain put` (must NOT throw heap-tid) + `gbrain get` returns it,
   then `gbrain delete <scratch-slug>` to clean up. Then broker-put the real backlog pages.

## Traps (each cost a failed attempt)

- `db.query("REINDEX ...")` fails — utility statements can't be prepared; use `db.exec()`.
- `REINDEX TABLE pages;` fails with `could not access file "$libdir/pg_trgm": No such file or
  directory` (SQLSTATE 58P01) — the pages table also carries a pg_trgm GIN search index whose
  shared library isn't loadable in a plain PGlite session. Target ONLY the named corrupt btree index.
- Page count before/after must be identical (3873 as of 2026-08) — REINDEX never changes data.
- Opening the DB with a different pglite major (0.2.x vs 0.4.x) risks format mismatch; use the exact
  pinned version, which is also what gbrain itself will read afterward.

## Why the alternatives were rejected

- `gbrain --help` has NO reindex/repair/vacuum/integrity command (0.42.37.0).
- `gbrain migrate --to pglite` exists but rebuilds from the CURRENT (corrupt) engine — riskier than
  an in-place REINDEX, which never touches the heap.
- `gbrain self-upgrade` is not a repair tool and changes CLI behavior mid-task — avoided.
