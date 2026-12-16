# Playlist enumeration and bounded batch dispatch

This reference covers queue reconciliation, bounded worker dispatch, and the deploy
tail. It does not add article editorial rules. Read the shared V6 framework and the
active pipeline skill for content and proof requirements.

## What to trust

Package metadata and queue JSON are snapshots. Reconcile in this order:

1. The logged-in Medium Stories page or an authoritative user-provided paste for
   scheduled and published story state.
2. The mini's pipeline board and regenerable snapshot for inventory.
3. Medium RSS for the newest published items.
4. Local packages for source files and artifact details.

When Max says a story is already published or scheduled, reconcile that claim against
the authoritative Medium surface before changing state. Do not turn a local stale
status into a publication or missing-package claim.

## Enumerate the playlist

RSS is capped. When a full playlist is needed, use the available `yt-dlp` executable:

```bash
/opt/homebrew/bin/yt-dlp --flat-playlist --print "%(playlist_index)s | %(id)s | %(title)s" \
  "https://www.youtube.com/playlist?list=PLOgmJw9hZGS8"
```

Compare the live count with the queue. Map each item to published, scheduled,
packaged, in review, or undrafted. Normalize IDs by lowercasing and removing
non-alphanumeric characters before matching them to package slugs. Use title keywords
only as a fallback and confirm that the matched package has a current article file
or version metadata.

## Bounded dispatch

The shared model and skill-load budget make small waves safer than a burst of workers.
Use the host's supported dispatch mechanism and keep the concurrent count within its
current rate limit. Give each worker one slug and package directory; workers must
preserve unrelated files and report the exact final path and hash.

Each from-scratch worker follows this sequence:

1. Read the source fully and record provenance.
2. Research the reader's unresolved question without a fixed source quota; preserve
   an evidence ledger and research delta.
3. Draft through the shared V6 framework, then run unslop and an independent prose
   semantic review. Apply specific findings and recheck the full reader-facing file.
4. Run the V6 formatting verifier, select and verify assets, export the preview, and
   write package state only after the exact hash is stable.

No worker should invent review scores or legacy gate artifacts to make a package look
complete. A score or model critique is review evidence; it is not a replacement for
semantic review or V6 formatting proof.

## Deploy tail and state reconciliation

Workers may finish their package commit or push before the deploy/state tail. The
orchestrator should inspect remote history and the exact slug before redispatching.
Use a clean worktree or clone when the shared site checkout contains unrelated WIP;
stage only the intended slug directory and verify the staged diff.

Dispatch the repository's Cloudflare Pages workflow only when public review deploy
is authorized. Wait for the completed run and verify its head SHA contains the slug.
Then fetch the final URL and confirm HTTP 200, final title, an article-unique body
marker, expected links, and every image. A 200 or worker self-report alone is not
content proof; the site shell can return a successful response for missing content.

After live proof, reconcile `version.json`, `workflow.json`, `state.json`, and queue
records with the exact final article version and hash. Keep review preview, Medium
draft, scheduled story, and published state distinct. Do not mutate Medium or social
accounts without authorization for the exact article and hash.
