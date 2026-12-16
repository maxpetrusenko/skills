---
name: bulk-media-library-rewrites
description: "Use when batch-rewriting a media library — ffmpeg edits, or de-identifying real names out of metadata, paths and keys."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [ffmpeg, media, batch, destructive-ops, verification]
    related_skills: [video-segment-editing, verifying-delegated-work, macos-storage-and-volume-ops]
---

# Bulk media library rewrites (ffmpeg at scale)

Class of task: one repeatable edit applied to every file in a media library — trimming a
site-wide intro/outro, normalizing format, re-encoding, watermarking. Hundreds of files,
hundreds of GB. The ffmpeg command is the easy part. The hard part is choosing an edit that
is correct for every file, and never destroying the only copy.

Confirm the storage is readable end to end before planning anything (see
`macos-storage-and-volume-ops`): `df` and `stat` answer from cache on a dead volume, so they
are not a health check.

## Decide before you cut

1. **Prove the edit is uniform across the library before applying it to any file.** Sample
   across the library's top-level groups and read real frames. A branded card or bumper is
   usually NOT one shared clip — assets get reused, but each file carries its own encode and
   its own length. Measure per file; never assume one offset.
2. **Classify, never apply a single fixed offset.** An offset that is right for the majority
   silently eats content from the minority.
3. **Calibrate the classifier on hand-labelled ground truth before the batch run.** Report
   the class counts at more than one threshold. If they move materially across a plausible
   range, the classifier is not ready. A threshold separating two cleanly separated
   populations is fine; one arbitrating a fat middle is a guess wearing a number.
4. **Always keep a class that means "leave it alone", and never let the classifier assign
   an action by default.** Files with no bumper at all exist and are common; a blanket trim
   destroys their opening seconds.

## What `-c copy` actually does

`-ss N -i in -c copy` cannot cut between keyframes. It snaps DOWN to the previous keyframe,
so the effective cut is quantized by the file's GOP length, and an offset below the first
keyframe interval can produce no cut at all. Re-encoding is frame-accurate, at the cost of a
generation loss and a great deal more CPU and wall time.

Measure the quantization on your own library rather than assuming it — it decides which
method is even possible:

    scripts/keyframe_granularity.py FILE [FILE ...]     # or: cat list.txt | ... -

A regular gap across a cross-group sample means copy-path offsets are meaningful for every
file. An irregular one means the copy path is not predictable and you should re-encode.

State the residue before choosing: with a copy-path cut the error is at most one GOP of
leftover bumper or eaten content. Decide per class whether that is acceptable; if it is not,
you have already chosen re-encode.

## Never rewrite in place

The error directions are asymmetric and every dangerous one is silent:

- bumper-only file read as having a bumper -> trims at the short offset, leaves a little
  bumper. Cosmetic.
- longer bumper read as short -> trims late, EATS content. Destructive.
- no-bumper file read as short -> eats the opening seconds. Destructive.
- anything read as "leave alone" -> not trimmed. Safe.

Write into a NEW tree, verify before deleting anything, and keep the masters until the new
tree is spot-checked. If free space covers a second copy, in-place buys nothing and risks
everything — say that instead of optimizing for disk.

## Procedure

1. Quiesce the library first: confirm nothing else is writing into it (`pgrep -fl`,
   `find <root> -newermt '-1 hour' | wc -l`). A concurrent writer invalidates every
   before/after count you are about to take.
2. Inventory and reconcile index against disk. Normalize BOTH sides before comparing
   (`unicodedata.normalize('NFC', path)`): APFS is normalization-insensitive, a JSON index
   is not, and the mismatch reports orphans that do not exist.
3. Measure the copy-path granularity and the disk's real read/write throughput. **Size the
   job from whichever resource actually binds it.** A passthrough rewrite is I/O-bound:
   N GB reads N GB and writes roughly N GB more, and the codec work is negligible. A
   per-frame *inference* edit (face swap, upscale, matting) is not — it costs seconds of
   GPU/CPU per frame and the I/O is noise. Getting this backwards puts the estimate off by
   orders of magnitude, and it is the difference between "overnight" and "next year". For
   inference-bound jobs follow `references/inference-bound-batch-sizing.md`.
4. Run ONE file end to end and verify it before starting the batch.
5. Batch into a new tree, one file at a time, appending every input->output pair to a JSONL
   manifest as you go, so an interruption is resumable and a bad class costs one re-run.
6. Verify the whole output tree against the source with `ffprobe`: expected duration, stream
   count, codec. Compare counts, not just a sample.
7. Only then reconcile the masters.

## Sizing an inference-bound batch (per-frame processing)

When the per-file edit is per-frame inference rather than a rewrite, the I/O sizing above does
not apply. Size it in this order:

1. **Measure s/frame on the machine that will do the work.** Benchmark a short range (a few
   hundred frames); the figure includes model load, so amortise it over the expected run
   length rather than quoting the short-run number.
2. **Count frames by probing every file**, `ffprobe` duration summed across the library,
   multiplied by fps. Do NOT extrapolate from total bytes and a sample bitrate — bitrate
   varies file to file and the error compounds over hundreds of files.
3. **Multiply**: `frames x passes x s/frame`. A second identity, a second processor, or a
   second resolution pass multiplies the whole thing.
4. Compare against local capacity, then rent if the arithmetic demands it.

Depth — throughput figures, provider prices, the box-count arithmetic, and the CPU-starvation
trap that can make the fastest card the wrong buy: `references/inference-bound-batch-sizing.md`.

## Pitfalls

- **Filenames carry `'`, `&`, `|`, `:` and non-ASCII.** A `find ... | while read` loop
  mangles or silently skips them. Use `find -print0` with `read -d ''`, or drive the loop
  from a list in Python. Count files before and after — a silent skip shows up as a count
  mismatch, never as an error.
- **Sequential beats parallel on a spinning disk.** N parallel readers cause seek thrash and
  aggregate throughput lands below a single stream. Benchmark before adding workers, and
  remember that any other process reading the same disk invalidates the benchmark.
- **A sentinel for "could not compute" can compare as a hit.** A helper returning a negative
  number, `None`, or an empty result that is then tested with `< threshold` scores as a
  match and assigns the action — usually the destructive one. Check which way every failure
  value compares, and give a failed probe its own class instead of letting it fall silently
  into another.
- **A run's index bakes ABSOLUTE paths in at write time, so renaming the destination
  invalidates every row.** Machine-written manifests and per-file sidecars are not portable:
  a later move of the root leaves them pointing at the old name, and everything that resolves
  from the stored string silently misses. Join the CURRENT root with the relative tail, or
  rewrite the stem across the JSON after a rename — and re-reconcile after any rename, because
  a stale prefix reports the whole library as orphaned.
- **Per-file sidecars are the audit trail, and they hold fields a derived catalog does not.**
  A `metadata.json` written beside each source typically carries the origin (upstream title,
  author, duration, source id) that no object key or filename encodes, so a catalog built by
  listing keys alone keeps the media and loses the attribution. Before deleting a run's
  bookkeeping as "leftovers", name what is recorded ONLY there, and do not assume a re-scrape
  restores it — the session or credential that produced it may have expired.
- **A `-c copy` metadata pass still rewrites every byte, so a SERVED library has to be re-uploaded.**
  Stamping container tags costs no quality and no re-encode, which makes it look free. It is not: the
  container is rewritten and every ETag changes. Size it as an upload rather than as local I/O, and
  on a live object store order the writes so no key is ever absent. Which layer owns the keys, how to
  fit and validate a slug rule against the FULL listing, and the sidecar schema are in
  `references/library-to-object-store.md`.
- **Never trust throughput, GOP, or bumper-length numbers reported by someone else's run.**
  They were measured on their sample under their contention. Re-measure the two or three
  your plan actually depends on.
- **A rewrite is not idempotent against its own output.** Re-running the classifier on an
  already-trimmed file classifies the trimmed content. If you must re-cut, rebuild from the
  masters, never from the output.
- **A multi-pass pipeline must rebase every frame index and range to the new target.** When
  pass N+1 consumes pass N's output, everything expressed in source-frame coordinates is now
  wrong: a reference frame number needs the trim start subtracted, and a trim range belongs to
  the FIRST pass only — pass 1's output is already trimmed, so repeating the range asks for
  frames that do not exist. The later pass dies within seconds, *after* the long first pass has
  already succeeded, so the failure costs the entire run. Have the wrapper hard-fail when a
  pass writes no output file instead of trusting exit code 0.
- **Subagents do not add compute.** An inference-bound batch is limited by GPU/CPU inference,
  so parallelise *files across machines*, never agents — orchestration does not execute a
  single frame. Before promising N machines, resolve every ssh alias to a distinct host and
  check each one's free space against the install plus model-cache requirement: an alias can
  point at localhost, so "three machines" is often one. Confirm the hardware is actually
  equivalent too — a host with an accelerator but almost no free disk cannot take the job.
- **Name the destination and check its free space before starting.** A host whose boot
  volume is near-full has no landing zone for a library-scale write, and discovering that
  mid-run is how half-written trees happen.
- **Stopping a run mid-file leaves a TRUNCATED deliverable, and killing the driver does not stop
  its encoder.** The driver can spawn its next ffmpeg in the gap between killing the child and
  killing the parent, so re-check for a live writer AFTER the parent is gone
  (`ps -Ao pid,command | grep ffmpeg`) and kill again if one survives. Then deal with the file:
  the half-written output sits in the delivered tree and plays short or broken. Delete it or
  re-cut it at once — an ABSENT output is safe and visible (it surfaces in a masters-versus-tree
  reconciliation), a truncated one is neither. Prefer stopping between files: wait for the child
  encoder to exit rather than trusting the parent's signal to land.
- **"No new log line" is not "stalled".** These drivers print per file, so a log that has not
  moved for a quarter of an hour while the destination file's size and mtime keep advancing is a
  healthy slow encode — concurrent readers on the same spinning disk can double the per-file time.
  Sample the output file's size twice, seconds apart, before concluding anything, and only then
  look at process state.

## Collapsing a finished library into one master folder

When the library must end up in a single folder so that every other folder can be deleted:

1. **Prove the redundant archive is a TRUE duplicate before deleting it.** A zip of the source tree is
   not automatically redundant: list its entries and diff the basenames against the directory. An
   "extra files" alarm of a dozen entries turned out to be entirely `._` AppleDouble stubs plus mojibake
   re-encodings of names already present, i.e. no content at all.
2. **Confirm the index supersedes the originals** - every row's file exists and every file has a row.
   With a full bijection the originals are expendable, and the index still carries each file's original
   name and byte size.
3. **Make the keeper self-contained BEFORE deleting anything**: copy the build/verify pipeline into
   `<master>/_meta/tools/` and write `<master>/_meta/MANIFEST.md` holding the layout, the index schema,
   the verification state, which artifacts still carry names, the deferred work in order, and what was
   removed. State the cost out loud in it: the originals are the only untrimmed masters, so deleting
   them ends any ability to re-cut an item from source. The folder must not depend on session memory,
   or on a folder that is about to disappear.
4. **Guard the deletion in the script, then verify by arithmetic.** Assert that no target equals the
   keeper and that the keeper is not inside any target; after the run the file counts must reconcile
   exactly (media + sidecars + metadata files). A reconciling count is the cheapest proof nothing was
   caught, and it is the check that fails loudly if the keeper ever lands in the list.
5. **Take the reclaim from `df` before and after**, never from estimated folder sizes.
6. **Leave the still-leaking app data inside the master folder as COPIES**, in `todo/` with a README
   naming each file and the regeneration order. Copy, never move: those files are runtime data, and
   removing them from the app takes the members area down before the migration lands.

## The metadata layer is where names hide, and it cannot verify itself

De-identifying a library (replacing real instructor/performer/subject names with pseudonyms in
titles, descriptions, directory names and paths) is the same class of edit as a rewrite and fails
the same way: silently, and only on the rows nobody looked at.

- **Build the name list from the SOURCE tree by grammatical position — never from the credited
  field.** An `author`/`artist`/`contributor` column holds only the people someone chose to credit,
  and only for the rows they did; the prose carries the rest, performers especially. A map curated
  from that field looked complete, passed its own residue check with zero survivors, and had missed
  25 people and 250 occurrences.
- **A map-driven residue check is circular.** Scanning the output for the map's own keys can only
  find names someone already thought to map. Re-derive the list independently. Grepping the *input*
  is the other version of this: it proves nothing about the shipped value.
- **Emit every rule containing an apostrophe in BOTH encodings** (ASCII `'` and U+2019). Prose uses
  U+2019, so a hand-written ASCII rule silently never fires — and its ASCII survivor count is
  genuinely 0, which is why the check passes over live residue.
- **A rule whose pattern ENDS in punctuation can never fire under a trailing `\b`.** See below; it is
  the one rule shape that is inert while looking present and counted.
- **The replacement column is trusted by every check you have.** All the verification below compares
  the output against the sources or the map, and the map's own right-hand column vouches for itself. A
  pseudonym that is an identifiable real person — worst in a credit position, such as "inspired by
  <name>" — makes a specific false attribution that no scanner will flag. Adjudicate the pseudonym
  list by hand, and prefer paraphrasing a credit to inventing a person for it.
- **Plural and apostrophe-less possessive forms are separate entries.** `\bBanana\b` does not match
  `Bananas`; directory slugs hold `kinokos-*`, `dolls-*`. Derive the forms mechanically for every
  person rather than hand-picking a few, and take the name-bearing directory count off the disk.
- **Directory names are slugs, so prose rules do not match them** (`\bGorgone\b` never fires on
  `gorgones`). A rename there breaks any join back to the source tree — keep an old->new dirmap,
  translate through it before the payload lookup, and merge rather than overwrite it.
- **Do not rename object keys as part of a text scrub.** Keys and any id derived from them are
  load-bearing (progress rows join on them); that is a migration with a cutover, not a
  find-and-replace. Say so rather than doing it half-way.
- **Reconcile the file counts, source vs shipped.** A matching index proves nothing: one file can be
  absent from disk and from the store while every remaining row verifies clean.
- **Commission an independent agent to attack the result**, told to build its own name list from the
  source, trust no self-report, check shipped values only, and assume the fix broke something. Then
  spot-check its numbers — but do not assume the verifier is the one that is wrong.

- **Verify the SURFACE a buyer reads, not the metadata tree.** The app reads none of the sidecars: it
  reads a generated catalog plus the object keys. A fully scrubbed sidecar set can therefore ship
  beside a catalog whose credited-author, program and derived-id fields are full of real names, one
  entry per item. Treat the catalog's person fields, the index's key field and the key set as three
  separate surfaces, and regenerate a leaking catalog from the scrubbed index — never delete it,
  because it is the routing table and the product goes empty without it. **Count the surfaces before
  assuming there is one**: this app's data directory held FOUR name-carrying files where the catalog
  was the only one expected - a facets file feeding the member filters, a lesson-metadata file keyed
  BY SOURCE PATH with a source title per lesson, and a course-art file. Grep the whole directory for
  the name list rather than auditing the one file you know about.

Recipe, collision table and the always-on rules: `references/deidentification.md`. Checker:
`scripts/verify_deidentification.py`.

## Support files

- `scripts/keyframe_granularity.py` — reports keyframe spacing across a sample, i.e. the
  quantization of every `-c copy` cut.
- `references/inference-bound-batch-sizing.md` — sizing a per-frame (inference) batch:
  s/frame measurement, frame counting, rented-GPU throughput and prices, the box-count
  arithmetic, and the CPU-starvation trap.
- `references/library-to-object-store.md` — the naming and metadata layer ABOVE the rewrite: which
  layer owns object-store keys, fitting and validating a slug rule against the FULL key listing,
  mirroring sidecar schemas, what a container-tag pass really costs in re-upload, the catalog and its
  sibling app data files as buyer-visible de-identification surfaces, the ordered cutover, and how to
  audit a deletion or handoff list safely.
- `references/deidentification.md` — stripping real people's names out of a library's metadata,
  directory names and paths: building the name list from the source rather than the credited field,
  the collision table of tokens that are also ordinary words, apostrophe-encoding and plural rule
  shapes, path-slug rules and the dirmap join, and the four ways a residue check lies.
- `scripts/verify_deidentification.py` — read-only checker: derives the person list from the SOURCE
  tree, then scans the shipped text fields, path fields and directories for survivors, and
  reconciles the source/shipped file counts. Fails loudly; never trusts the map.
