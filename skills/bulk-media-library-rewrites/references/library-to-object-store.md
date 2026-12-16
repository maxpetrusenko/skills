# From a finished library to object-store keys and a served catalog

Class of task: a media library is finished locally and an app serves it from an object store
(R2/S3) through a generated key manifest. Adding metadata, renaming, or re-tagging at this layer
touches three things that must stay in lockstep, and two of them are outside git.

## Which layer owns the NAMES

- **The live object-store listing is the authoritative key map.** List it and treat the result as
the source of truth. Directory trees, sidecars, manifests and any rename map built during the
upload are DERIVED and can be stale, renamed or deleted.
- A rename of the local root does not rename a single object. An upload staging tree (symlinks or
copies mapping local path -> slug key) breaks the moment the local root is renamed, silently,
because its targets are absolute: every link dangles and the tree still looks present while
resolving to nothing. Before removing such a tree, confirm the bucket listing reproduces it.
- Access is signed against a KEY, so a key rename is a breaking change to the app even when the
bytes are untouched. Change the disk path, the object key and the catalog entry in ONE operation,
or the app resolves to a 404 for a file that exists.

## Fitting a derived slug rule: validate against the FULL key set

Local filenames are human (Title Case, spaces, `&`, apostrophes, accents); keys are slugs. When you
must DERIVE keys rather than read them, fit the rule against **every key in the store** and require
exact reproduction with zero extras:

    doppler run -p <project> -c <config> -- bash -c '
      export AWS_ACCESS_KEY_ID="$R2_ACCESS_KEY_ID"
      export AWS_SECRET_ACCESS_KEY="$R2_SECRET_ACCESS_KEY"
      export AWS_DEFAULT_REGION=auto
      aws s3 ls "s3://<bucket>" --recursive --endpoint-url "$CLOUDFLARE_ENDPOINT" \
        | awk "{print \$4}"' > keys.txt

    # then slugify every local path and report the two sets SEPARATELY:
    #   keys with no local file   and   local files with no key
    # a correct rule gives (N-1) matches plus exactly the one real gap you expect

**A sample fit proves nothing.** Fitting on a hand-picked subset that happens to avoid every edge
case returns a perfect score and hides the rule's real behaviour. The discriminating inputs are the
rare ones, and that is exactly where a plausible rule is wrong:

| input in the filename | key in the store | rule |
|---|---|---|
| `A & B` | `a-and-b` | `&` becomes the word `and`, not a hyphen |
| `Owner's Tie` | `owners-tie` | apostrophes (`'` and `\u2019`) are DELETED, not hyphenated |
| `T.R.E` | `t-r-e` | in-stem periods become hyphens (never truncate at the first dot) |
| `B\u00e4nana` | `ba-nanas` | NO unicode normalisation: HFS+/APFS hands you NFD, so the combining mark is a non-alnum character and becomes a hyphen |

The last row catches everyone: normalising to NFC/NFKD first (the obvious "strip accents" step)
produces `bananas` where the store holds `ba-nanas`. Match the store, not your taste. An ugly key
that resolves beats a pretty one that 404s, and re-slugging an already-uploaded library to fix
cosmetics breaks every binding for zero functional gain.

## Sidecar metadata: mirror the schema, do not invent one

When the source library carries per-program sidecars, mirror their field names exactly so existing
readers keep working, and ADD the key field. The sidecar is the only place upstream attribution
survives:

- keys and filenames encode module, program, lesson number and a slug — nothing else
- the source sidecars carry title, author, duration, source id and categories

So build the metadata index by JOINING the source sidecars onto the served tree (match on relative
directory + basename; fall back to the numeric lesson prefix within a program), never by parsing
filenames alone. Filename-only metadata is a strict subset and silently loses attribution.

Expect the two sides to line up structurally when the served tree was produced from the source tree:
same module count and same program count on both sides make the join exact and the gap report
meaningful.

## Container tags: what a `-c copy` metadata pass actually costs

Stamping `-metadata` into an MP4 is a remux: no quality loss, no re-encode, and every byte of the
file is rewritten anyway because the container is rewritten.

    ffmpeg -v error -y -i in.mp4 -c copy -movflags +faststart \
      -metadata title="<lesson>" -metadata album="<program>" \
      -metadata artist="<publisher>" -metadata comment="<module>/<program>/<NN>" \
      -metadata:s:v:0 title="Video" -metadata:s:a:0 title="Audio" out.part.mp4 \
      && mv out.part.mp4 in.mp4

1. **Every ETag changes, so the object store must take the whole library again.** Size the job as an
   UPLOAD, not as local I/O: N GB read, N GB written locally, then N GB re-uploaded, and the upload
   is the long pole. A library in the hundreds of GB is an overnight job.
2. **On a live bucket, order the writes so no key is ever absent** — put the replacement, then cut
   over, per object. Never delete-then-put.
3. **Check whether the tags buy anything a user can see.** A player that renders its title from the
   app's catalog gains nothing from container tags. Do the pass when the library is being
   re-uploaded anyway, or when the tags serve archive integrity — not as a standalone chore.
4. **Carry `-movflags +faststart` whenever files are served over HTTP.** Sources and re-encoded
   outputs alike sit with the moov atom after mdat, decode clean locally, and then stall or fail to
   preview on a course platform.

Weigh intent too: stamping your own publisher name INTO files whose content is someone else's
asserts authorship in the artefact. If the goal is provenance discipline, that is the wrong
direction, and it is worth saying so rather than just executing.

## Container tags vs sidecar metadata: they are independent

It is normal for the two answers to differ — a container may carry identical brand/encoder tags on
both the source and the derived file while the derived file has NO sidecar at all. Check both
explicitly instead of inferring one from the other:

    ffprobe -v quiet -show_entries format_tags:format=duration,size,bit_rate \
      -of default=noprint_wrappers=1 FILE
    find <tree> -type f ! -name '*.mp4' | wc -l      # sidecar count
    xattr -l FILE                                    # macOS Finder tags

The encoder tag in the source is itself a tell: a `Lavf<version>` encoder string means the source
was already remuxed by the same toolchain that produced the derived copy, so the "masters" are
already one generation of local processing rather than pristine upstream files.

## Rebuild the catalog from the listing, not from your notes

The app-facing manifest is generated by listing the bucket. Re-run that generator after any upload,
and verify in both directions: every catalog entry's key must resolve in the store, and every stored
object that should be published must appear in the catalog. A catalog covering a few percent of the
bucket is normal mid-build; report that explicitly rather than letting it read as complete.

**The catalog is also a de-identification surface, and it is the one the buyer actually reads.** It
is generated from the listing and the sidecars, so it can carry person names in fields the sidecars
were scrubbed of — a credited-author field, a program slug, a derived id — while every sidecar
verifies clean. Check the catalog's person fields, the index's key field and the key set as three
separate surfaces. Regenerate it from the scrubbed index rather than deleting it: it is the routing
table, the app's own docs reference it, and removing it leaves the product with no content at all.

A key rename forces the catalog and the derived-id set to move in the same release, and that cutover
is the real cost — not the bytes, since renaming an object is a server-side copy and moves a thousand
keys without re-uploading any media.

### The catalog is rarely the only leaking file

Grep the app's whole data directory for the name list instead of auditing the one file you know about.
On one app, FOUR files carried the same names where one was expected:

| file | what it exposed |
|---|---|
| `lib/<lib>-catalog.json` | the credited-author field plus names inside the key/id/program fields, one entry per item |
| `lib/<lib>-facets.json` | the authors list feeding the member-area filter facets - a buyer-visible UI surface, not just data |
| `lib/<lib>-lesson-metadata.json` | keyed BY PRE-SCRUB SOURCE PATH, with author, program and a source title per lesson - the most exposing of the four, and effectively another copy of the reversibility record |
| `lib/<lib>-course-art.json` | course art references |

All four are member-area runtime data, so none can be deleted: they are regenerated from the scrubbed
index in one pass. The dev repo's copy can be a DIFFERENT, smaller file that leaks on its own - a
38-entry dev catalog leaked 3 name tokens the deployed one did not - so check both, and never treat
the deployed catalog's clean result as covering the repo.

Order the cutover explicitly, because the app's ids must not move before the store's keys do:

1. re-key the objects (server-side copies, no media transfer)
2. carry the rename maps and file names across to match
3. regenerate the app data files above with the person fields and the key-derived ids rewritten
4. migrate the database so buyer progress survives the id change
5. mirror the library

Step 3 before step 1 breaks playback for every existing customer, so the app's ids wait on the store
and not the other way round.

While the work is deferred, keep the leaking app files as COPIES inside the library's master folder
(`todo/`) with a README naming each file and the order above. Copy, never move: the live ones have to
stay in the app, and the master folder has to stay readable on its own once every other folder is gone.

## Pitfalls

- **Deleting an "obviously regenerable" map before the regenerator exists.** That map is the evidence
  for the naming decisions. Without it you are reverse-engineering from the store, which works only
  because the store still exists. Prove the regenerator reproduces 100% of the keys first, then delete.
- **Fitting the naming rule on the app catalog.** The catalog is a small and unrepresentative slice,
  and it is precisely the slice that avoids the hard inputs. Fit on the listing.
- **Treating a count as a completeness proof.** `local == store` in COUNT can hide one missing object
  and one stale key at the same time. Compare the SETS and report the honest single gap rather than a
  rounded total.
- **Re-deriving absolute paths stored in sidecars after a root rename.** Sidecar rows are written at
  run time with the then-current root and nothing rewrites them. Join the current root with the
  relative tail, or rewrite the stem across the JSON, and re-reconcile afterwards — a stale prefix
  reports the whole library as orphaned.
- **Claiming a tool is missing on a remote host from a non-interactive shell.** `ssh host 'ffprobe ...'`
  runs with a minimal PATH; export the binary dir first (`export PATH=/opt/homebrew/bin:$PATH`) before
  concluding anything, and never write "that host has no ffmpeg" into a skill on the strength of one
  `command not found`.
- **Passing a python heredoc through `ssh`.** `ssh host 'python3 - <<PY ... PY'` dies on the first
  apostrophe in the code — a possessive inside a regex is the usual one — with `unexpected EOF`, and the
  remote never runs a thing. Write the script to a local file, `scp` it, and invoke it by path.
- **A deletion or handoff list is a hypothesis, not a work order.** Confirm every named artifact exists
  before removing anything, and walk the WHOLE host rather than the working tree: an item described as
  living in the shipped tree is often absent there while a differently-named cousin is what exists.
  Report the entries that do not exist instead of assuming the job is done. Classify each hit
  load-bearing (index, manifest, routing table, or the map that is the only record of what came from
  where) versus disposable, regenerate anything derived rather than deleting it, and delete the maps
  LAST — they are the tool that produced the clean artifacts.
- **Search for single-file archives, not only directories.** One `.zip` of the untrimmed masters is a
  larger exposure than every metadata file combined — original filenames plus intact branding cards —
  and it is missed precisely because it is one file. Rank findings by what a buyer can actually see,
  and say so plainly when that ranking disagrees with the list you were handed.
