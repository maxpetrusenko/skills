---
name: uscreen-storefront-library
description: Use when scraping a Uscreen storefront video library.
---

# Uscreen storefront library: enumerate programs, count videos, grab streams

Uscreen (shibaristudy.com, other *.uscreen stores) hides the real catalog behind
client-rendered Turbo frames. Server-side HTML has no video list. These
endpoints do, using a member session.

## Get the session (Brave/Chrome, macOS)

1. Find the login: scan cookie DBs for the store domain. Brave Default is the
   usual hiding spot. Look for `_uscreen2_session`, `ss_auth`, `ss_member`.
2. Decrypt with skill `browser-session-cookies` ->
   `scripts/decrypt_chromium_cookies.py --browser brave --domain <store>`.
   Keychain (`security find-generic-password -w -s "Brave Safe Storage"`) does
   not always prompt; reading it is fine.
3. Build a Cookie header. Verify auth before trusting it: the fetched HTML
   contains `window.ssIsMember = true` (`false` when logged out).
   Pitfall: if the header 400s with "found an invalid character in header
   value", a value still carries 0x10 PKCS7 pad bytes — strip the trailing pad
   (fixed in the script) and retry.

## Endpoints (verified 2026-09)

| What | URL |
|---|---|
| Program universe | `https://<store>/sitemap.xml` -> `/programs/<slug>` (Uscreen sitemaps list every program; no per-video entries) |
| Chapter list + count | `/programs/<slug>/collection_homepage?playlist_position=sidebar&preview=false` |
| Single-video program | `/programs/<slug>/program_content?playlist_position=sidebar&preview=false` |
| Frame router | `/programs/<slug>.turbo_stream?playlist_position=sidebar&preview=false` -> returns the correct inner frame (collection_* for collections, program_content for single videos) |

`collection_homepage` gives a `collection-videos-counter` element reading
"N videos", `data-cid="<id>"` per chapter, and `?cid=` links. `program_content`
for a single-video program has exactly one `<video-player>`.

Dead ends, do not waste time: `/api/v1/*` -> 410, `/api/v2/contents/<id>` -> 401
"Missing store", `/search?q=` -> client-rendered (same refs for every query),
category pages and `api.uscreencdn.com/catalog/*` frames -> 406 or a generic
marketing page when requested server-side (need a real browser).

## Counting videos

- Authoritative count = distinct `data-cid` values inside the
  `id="program_playlist"` block. The "N videos" counter agrees except when a
  program's intro is not counted (seen: counter 2 vs 3 real chapters) — trust
  `data-cid` when they differ.
- Do NOT count `permalink=` values: related/cross-sell items leak in (a program
  can list another program's chapter). Counting permalinks over-counted 16/295.
- Trailer programs have no `<video-player>` in the frame but a `Duration
  00:00:5x` line — real 1-video items.
- Program frames that 200 with the *whole* program page (no counter, no cids)
  are single-video programs; fetch `program_content` instead.
- Preregistration / live-stream events show a countdown and no video: count 0.

## Bulk download

Per video the playable URL is a signed Mux HLS whose token only exists in that
chapter's player page: `/programs/<slug>/program_content?cid=<chapter_id>&playlist_position=sidebar&preview=false`
-> `<source src="https://stream.mux.com/<playback_id>.m3u8?token=...">` (the
`<video src>` is a `blob:` MSE wrapper, ignore it; the page HTML also carries
the m3u8, so no browser is needed). Tokens expire in hours, so fetch and
download in one pass. `hlsgrab <m3u8> <name>` (`~/bin/hlsgrab`) stream-copies to
MP4 in seconds; Mux static MP4 renditions 404 on Uscreen accounts, so
HLS -> remux is the only path.

ffmpeg needs an explicit `-f mp4` when writing to a `*.part` temp name,
otherwise it fails with "Unable to choose an output format".

### Full-library run, measured (2026-09, Shibari Study)

1018 of 1020 videos, 255 GB (238 GiB), 5 h 15 m at 3-6 workers, 2038 HTTP
requests all 200 - no rate limiting at any point. Layout used:
`<out>/<module>/<program>/<NN>-<title>.mp4` plus per-program `metadata.json`,
a master `_index.jsonl` (one row per video: cid, title, program, author,
categories, duration, playback id, bytes, path, timestamp) and a `_state.jsonl`
resume ledger that only counts `status=ok`, so restarts never re-download.

Two limits to expect: standalone trailer program pages
(`<slug>-trailer`) return a ~15 KB detail modal with **no** stream anywhere in
the HTML or on any guessed endpoint - those need a real browser session and are
not worth blocking a run on. Live-stream/pregistration programs have no video
at all.

### Destination volume on macOS

An external volume on the download host can be mounted and readable while every
write and directory read returns `Interrupted system call` (EINTR). That is a
**wedged filesystem**, not a permissions or TCC problem: `stat` answers from the
VFS cache while fresh lookups and writes fail, and no TCC denial appears in the
log. Fix without admin or reboot:

```bash
 diskutil verifyVolume /Volumes/NAME   # unmounts, runs fsck_hfs, remounts
```

After it returned, readdir/write/mkdir all worked. Note it can leave the volume
unmounted - check `df -h /Volumes/NAME` afterwards and `diskutil mount diskXsY`
if needed. Granting Full Disk Access to `/usr/libexec/sshd-keygen-wrapper` is
unrelated and will not fix this (and needs an sshd restart or reboot to apply).

For a multi-hour run on such a volume, run a watchdog: every few minutes probe
with a `perl -e 'alarm 30; exec @ARGV' ls /Volumes/NAME` (a bare probe can hang
forever), and on failure kill the downloader, `diskutil verifyVolume`, remount,
then relaunch it - the resume ledger makes that safe.

## The R2 key slug rule (pinned against 1016 live keys)

R2 object keys are not the disk names. The uploader slugifies the basename stem:

```python
def slug(s):
    s = unicodedata.normalize('NFKD', s)   # FIRST, and do not strip marks after
    s = s.replace('&', ' and ')                                       # not a hyphen
    s = s.replace('\u2019', '').replace('\u2018', '').replace("'", '')  # deleted
    s = re.sub(r'[^A-Za-z0-9]+', '-', s).strip('-').lower()
    return re.sub(r'-{2,}', '-', s) or 'x'
```

Three behaviours a naive slugifier gets wrong, each breaking a different set:

- `&` becomes the word `and`: `Motion & Intention` -> `motion-and-intention`
- apostrophes are deleted, not hyphenated: `Gorgone's` -> `gorgones`
- normalise **NFKD first**, then let the combining mark become a hyphen:
  `Bänana's` -> `a` + U+0308 -> `ba-nanas`. Do not strip the marks after NFKD
  (that gives `bananas`) and do not skip the normalise step (an NFC source would
  slug to `b-ananas`). Both wrong paths silently mismatch files.
- The authority for this rule is `~/bin/build_shibari_r2.py` on the download
  host, the script that generated the keys. Read it instead of re-deriving.

Directory components are already slugs on disk and pass through unchanged.

Fit the rule against the WHOLE live key list, never a sample. The deployed
`lib/shibari-catalog.json` holds only 38 entries and it validated a wrong rule
38/38, because none of the 38 contained an apostrophe or an ampersand. Against
all 1016 live keys the rule above scores 1016/1017 with zero false positives.

`videoId` = `r2_key` minus `.mp4` with `/` -> `--`. It is derived, not stored,
and it is the join key for buyer progress rows (`POST /api/public/course/progress
{videoId}`), so the R2 keys are load-bearing and the local paths are not.
Renaming or moving the disk copy breaks nothing: the repo contains zero
references to `/Volumes` or any local media path.

## Never re-derive an R2 key from the on-disk filename

Once the disk names differ from the keys, `r2_key` and `videoId` are **state**, not
derivables. A builder that regenerates them with `slug(basename)` is correct exactly
once, on the original Title Case names, and silently destructive afterwards: on a
randomised tree it scores 0/1017 and writes `r2_key: null` into all 1017 rows, which
orphans every buyer progress row keyed on `videoId`.

Rules:
- Resolve the key from the previous ledger first (join on `local_rel`), fall back to
  `slug(old_rel)` via the `_randmap.tsv` old→new manifest, and only then to the legacy
  `slug(basename)` path. Carry the full payload forward, never recompute it.
- Call the key join **load-bearing** in the script's docstring, so the next editor does
  not "simplify" it back.
- Before any run that rewrites the ledger, snapshot `sizes`, `r2_key`, `videoId` and
  `stale_in_r2` to a file. That snapshot is the only oracle that can prove a rerun did
  not corrupt the bindings.
- Verify with a second script that does not trust the builder's own report and checks
  three independent things: the key is non-null, it exists in the live bucket, and it
  equals a fresh `slug()` of the **original** name. Non-null is not enough.

## Renaming the disk copy to opaque names (safe, and free)

The app never reads the disk: it serves from R2 and joins on `videoId`. So the local
names can be randomised at zero production risk, and it is a useful hygiene step when
the titles carry instructor names.

```
new basename = f"{ordinal:02d}-{token}.mp4"
token = hashlib.blake2b(original_rel.encode(), digest_size=4).hexdigest()
```

Deterministic, so a rerun reproduces the same map instead of renaming twice. Keep the
`NN-` prefix or lesson order becomes unrecoverable from the filenames alone. Write the
`old_rel<TAB>new_rel` manifest **before** the first `os.rename`, then update the ledger
and the sidecars in the same pass. Constraints that must hold: R2 untouched, no file
content modified, no file moved between directories, `r2_key`/`videoId` byte-identical,
and `metadata.json` no longer in this tree.

Note the leak this does *not* fix: the keys themselves still read
`basic-knots-by-gorgone`, so randomising them is a separate job that rewrites 1017
`videoId`s and needs a progress migration in the same release.

## Disk vs bucket drift (check before trusting either)

The trimmed copy on disk and the bucket that serves production can disagree.
Compare `os.path.getsize` per file against the `aws s3 ls` size for its key:

```
1017 local mp4, 1016 R2 objects -> 552 byte-identical, 464 different
```

A re-cut that runs after the upload leaves the bucket serving an older version.
Find the drifted set by mtime: files rewritten after the upload window are the
drifted ones. A rewrite in flight gives garbage sizes if you sample mid-write
(one file read 232,082,976 then 201,276,009 minutes apart), so wait for the
volume to be quiet, re-run, and confirm the output file is byte-stable before
reporting any count.

Keys do not change when content is re-cut, so the re-upload is a plain
overwrite and existing `videoId` progress rows survive untouched. Only a key
rename forces a progress migration.

## De-identifying the instructor and model names

The `author` field is the curated list (22 values, 800 of 1017 rows named); the prose
is much wider. Extract the people by grammatical position, never by capitalisation or
token frequency: `by X`, `her/his/their model X`, `X teaches|discusses|shares`, `X and Y`,
`X's`. On Shibari Study that yields ~40 people including models (Briki, Freya, Marion,
Enna, Cat, Lavender, Irkalla, Dantianshi, Cutebutdeadly) who appear only in prose.

**A blind find-and-replace corrupts the text.** Real collisions found in this corpus:

| token | why it is dangerous |
|---|---|
| `Bones` | `Bones & Ropes Third Rope` is a TIE NAME, not Anna Bones |
| `Fred` | bare `Fred` is Bänana's **model**, a different person from Fred Hatt |
| `Cat` | `model Cat` is a person; `cat` is otherwise an ordinary word |
| `Lavender` | both a model and the public `Lavender Harness` tie name |
| `Doll` | `Kissmedeadlydoll` yes, bare `doll` no |
| `Diamond`, `Bamboo`, `Basket`, `Tengu`, `Mermaid` | rope vocabulary and tie names |

So: map file, one `<original><TAB><replacement>` per person, applied **longest pattern
first** so `ms-reemah` wins over `reemah`, `fred-hatt` over `fred`, `hajime-kinoko` over
`kinoko`; and word-boundary anchored so phrase entries like `model Cat` only fire in
context. A trailing possessive needs no special case: the boundary rule turns
`Gorgone's` into `Vera's` on its own. Document the non-mapped tokens in the map file's
comments or someone will "fix" them later.

Two forms per person: the display form for prose (`Fred Hatt`) and the slug form for the
`author` field (`fred-hatt`). `author` is a slug, not prose, so normalise it to lowercase
kebab after scrubbing or the field ends up mixed (`Vera` beside `otto-brandt`).

Apply the map **inside the builder on every write**, not as a one-off pass over the
output: the builder reads the unscrubbed originals, so a rebuild silently restores every
name you just removed.

Verify by scanning the **output** for each original pattern and requiring 0 survivors, and
by re-scrubbing: `scrub(scrub(x)) == scrub(x)`. A residue check that greps the *input*
passes trivially and proves nothing — that mistake was made here and reported a clean
result off an untouched file. Finish with a scan for capitalised person-like tokens that
are not in the map, to surface the tail.

On a remote host, `scp` the patched script **before** `cp` it into place; copying a stale
local file and re-running reports the old behaviour and looks like a no-op.

## De-identifying the directory names (second pass)

Cleaning only the text fields leaves the names in the trees: 24 of 307 program dirs
were named after their instructor or model (`gorgones-hip-harness`, `ropunawas-strappado`,
`session-with-banana-and-fred`), leaking through `program`, `local_rel` and `local_path`.

Directory names are **slugs**, so the main word-boundary map does not match them:
`\bGorgone\b` never fires on `gorgones`. They need their own rules, scoped to path
components only (so bare `lavender` is safely the model inside a path, while in prose it
still is not), covering the possessive/plural forms: `gorgones`, `ropunawas`, `gestaltas`,
`kissmedeadlydolls`, `ickys`, `freds`.

**Disambiguate a bare first name from the `author` field, not from the string.** `freds-leg-ties`
and `Fred's Leg Ties` look like the standalone model Fred, but that program's author is
`otto-brandt` (Fred Hatt), so the possessive belongs to Fred Hatt while the unqualified
`Fred` in `session-with-banana-and-fred` is the model. Mapping on the possessive alone
gets it backwards. Order longest-first: `Fred Hatt` -> `Fred's` -> `Fred`.

Then:

- **Renaming a program dir breaks the builder's payload join**, because the ORIGINALS keep
their original directory names forever. Keep an old->new dirmap and translate the program
dir back before `payload.get(...)`, or every renamed program silently loses its titles.
  The `NO PAYLOAD MATCH` count is the tell: 0 means the map is wired correctly.
- **Merge the dirmap manifest, never overwrite it.** A later run renaming one more
directory must not erase the mapping for the earlier ones.
- **Program identity must come from the ledger entry, not from the payload join.** Building
  the sidecar row from `payload` alone writes rows with no `program`/`author`/`program_title`
  whenever the payload lookup misses, and nothing errors.

### Every checker keyed on the old paths goes stale

After a directory rename, the pre-rename snapshot and the randmap still hold the old paths,
so the verifier reports `NO LEDGER ROW` for exactly the files in renamed dirs. That looks
like data loss and is not. Translate the old path forward through the dirmap before joining.
Do not "fix" the data to satisfy the checker: check whether the failure count equals the
number of renamed directories, which is the signature of a stale join.

The residue scan must test the **bare person names**, not just the left-hand side of the map.
A scan driven by the map keys passes while `Fred`, `Lavender` and `TrueBlue` sit in the text,
because those were only ever mapped as phrases (`model Fred`, `Lavender Harness`) and their
bare forms were never keys. Keep one canonical list of the people and scan for all of them.

## Never verify a scrub against the map that produced it

Checking the output for the names in `_name_map.tsv` is circular: it can only ever
confirm the map, and the survivors are by definition the map's gaps. A scrub passed
its own check twice and both times an independent verifier found real names still in
the shipped text, 25 people and then 10 more. Re-derive the person set from the
ORIGINALS independently, by grammatical position, then diff that set against the map.

Where the names hid, in order of how easily each is missed:

- **Curated from one field.** Building the map from the `author` field plus the
  obvious prose names skipped 25 people who only ever appeared as "their model X" in
  a description. Sweep every text field, not the one that looks authoritative.
- **Compound but not bare.** The map had `Shakti Bliss` but not bare `Bliss`, `Anna
  Bones` but not `Anna Bone`. Add both forms; longest-match-first makes the ordering safe.
- **Reversed order.** `Hajime Kinoko` was mapped, `Kinoko Hajime` was not, so the
  replacement produced the hybrid `Mori Hajime` and left the first name exposed.
- **Misspelling.** The source contains `Datianshi` for `Dantianshi` and `mode` for
  `model`. Map the typo variant or it survives untouched.
- **Apostrophe encoding.** A rule written with ASCII U+0027 never fires on text using
  U+2019. Generate both variants of every rule, in both directions, at load time.
- **Unlisted guests.** After mapping three Consent Dojo guests, the remaining five
  looked like deliberate exclusions. If one name in a position is in scope, all of
  them are.

Before declaring a scrub complete, run a scan for capitalised person-like tokens in
the scrubbed output and eyeball the list. Pseudonyms and rope vocabulary should be all
that appears; anything else is a name the map missed.

## The five sweeps that actually find survivors

Checking the shipped text against the map is circular and will always pass. These four
independent methods have each returned findings the map could not catch (37 names over four
passes):

1. **Grammatical extraction from the ORIGINALS.** Pull names out by position — after "by ",
   after model/models/guest/friend, before teaches/discusses/shares, in "X and Y" and
   "X, Y and Z" lists, in possessives — then diff the result against the shipped text.
2. **Prefix/truncation sweep.** For every real-name token, test EVERY prefix of length >= 5,
   word-boundaried, against the shipped text. This is the only sweep that catches a truncated
   source form: a word-boundary rule for `RopuNawa` cannot match `RopuNaw's`, and the
   truncation is in the ORIGINALS, so nothing "broke" — it simply passed through untouched.
3. **Reverse extraction from the SHIPPED text.** Extract person-like strings from the shipped
   fields by those same grammatical positions and assert every one is a known pseudonym. Any
   non-pseudonym that falls out is a survivor.
4. **Capitalised-sequence intersection.** Capitalised multiword sequences present in BOTH
   originals and shipped, minus the deliberately-kept vocabulary (brand, tie names, rope
   vocabulary). Noisy, but it catches unlisted full names.
5. **Enumeration-free substring sweep — the one that ends the game.** Take the tokens that
   ACTUALLY appear in the shipped text and ask whether each CONTAINS a known real-name string
   as a substring, case-insensitively. Boundaries, apostrophes, possessives, plurals,
   truncations and concatenations all collapse under substring matching, so this closes the
   entire class in one pass instead of one shape per round. Noise-control it three ways or it
   drowns you in ordinary English: drop name fragments under 4 chars ("and" from an "X and Y"
   rule otherwise matches inside "Handling"); skip any token whose possessive stem is an
   allowed pseudonym or tie word; print the rest with context for adjudication. Expect false
   positives from component-splitting (`Harness`, `Bones` fall out of tie-name rules such as
   "Xana Harness") and from bare substrings (`lexi` in "Complexity", `rene` in "Awareness").

## The shibari library: where its state lives

Master folder is `/Volumes/4TB/shibari-tantrastudio` on the mini: 1018 lessons in 33 module
folders, `_meta/_index.jsonl` as the ledger, and `_meta/MANIFEST.md` documenting the layout,
the verification state and the deferred re-key order. Read that manifest before touching the
library. The pipeline that built it is in `_meta/tools/` and in `~/bin`.

Disk reality, because it decides what is possible: the main Mac has ~60 GB free and the
mini's internal disk ~4 GB, against a 193 GB library. A local mirror cannot fit on either,
so treat R2 (which already holds all 1018 verified copies) as the durable copy.

## Two failure modes no map-driven check can see

**A rule that can never fire.** Rules are typically compiled as `\b` + escaped + `\b`. A
trailing `\b` demands a WORD character after a non-word one, so a rule whose pattern ends in
punctuation — `Anna Bones'`, from a source that writes the apostrophe-only possessive — can
never match when the next character is a space. The rule sits in the map, is counted in the
rule total, and does nothing. Compile the trailing guard as `(?!\w)` instead: identical for
every pattern ending in a word character, and it lets punctuation-terminated rules fire.
Verify such a change by enumerating the rules whose LHS ends in a non-word character — that
list is the entire blast radius — then grep for doubled-suffix artifacts.

**The replacement column is trusted.** Every automated check compares shipped text against
either the originals or the map, so a real name sitting in the map's RIGHT-hand column
passes every one of them. Only domain knowledge catches this class: a pseudonym that happens
to be an identifiable real person. Prefer paraphrasing over inventing a person for a credit
position, because "inspired by <name>" makes a specific false attribution to a stranger.

## Source typos: one cheap pass

Compare each `program_title` against its own program slug, token by token, and flag tokens
that differ by one or two edits. Possessives fire constantly (`Mori's` against slug `moris`)
and singular/plural pairs are noise, but genuine typos fall out: `Diamand Hip Harness` sat
under slug `diamond-hip-harness`, customer-visible in three titles. Keep such fixes in a
clearly labelled typos section of the map so they never get confused with name rules.

Test every time: bare single tokens, reversed token order, hyphenated forms, possessive and
plural slugs, ASCII vs U+2019 apostrophes, and the source's own typos (map the TYPO, not just
the correct spelling). Report each method's limits rather than calling an unreachable class a
pass.

Two limits worth stating out loud rather than fixing by assumption. The map files in `_meta/`
hold the real names in their left column, so the de-identification is trivially reversible for
anyone who can read the working volume — keep `_meta/` out of whatever artifact you hand to a
third party (the R2 bucket carries only `module/program/NN-slug.mp4`, so it is already clean).
And a tie name that embeds an instructor's surname ("Bones & Rope" under Anna Bones) stays a
soft linkability signal even once the display name is scrubbed — the tie name is the correct
thing to keep, so record it as a known residual, not a bug.

## Landing a file the first scrape missed

A program can ship with a lesson missing and nothing warns you — the sidecar just has one
fewer record. Confirm it is genuinely absent (exists in the originals, absent from the
shipped tree, absent from the bucket) before treating it as a gap.

1. Derive the shipping name with the SAME deterministic function the randomiser uses —
   `blake2b(old_rel, digest_size=4)`, i.e. `01-<8 hex>.mp4`. Never invent a name by hand:
   re-running the randomiser must stay a no-op.
2. Decide the cut from the MASTER, not from the file you are adding. Probe the head of a
   sibling whose cut is already known (`verify_trim.py MASTER OUT <known cut>` prints
   `first_frame_matches_master_at_cut`). A lesson and its program promo often share the same
   B-roll, so "live-looking footage in the head" is NOT proof the branding has ended.
3. Trim, then `verify_trim.py MASTER OUT <cut>` — duration delta, streams, faststart,
   audio-sample MD5, first-frame MAD. For a file with no branding card at all,
   `-c copy -movflags +faststart` with cut=0 is correct and lossless.
4. Append the randmap line, rebuild, upload, then refresh the R2 listing cache.
5. Re-run BOTH verifiers and check the counts moved by exactly one.

Two silences, both cost hours:

- **`human_title` is a PRESERVED field.** The builder carries it forward from the previous
  ledger row. A new file has no previous row, so it falls back to its own filename — and the
  filename is now a random token, so you ship `human_title: "eb95bba0"`. Derive it from the
  randmap's `old_rel` instead. If a bad value already landed, null it in the ledger and
  rebuild, or the preserved field keeps it forever.
- **Verifiers that hardcode the row count.** A checker asserting `== 1017` fails the moment
  the library reaches 1018. Assert that ledger, randmap, R2 keys, sidecar rows and on-disk
  mp4s all AGREE with each other, plus a non-trivial sanity floor on the total. Never "fix"
  the constant.

## Verified result, Shibari Study (2026-09-09)

312 programs, 309 with video (3 upcoming live streams), 1020 videos (1007
chapter videos + 11 single-video programs + 2 unreachable trailer pages), 72 of
them in free programs. 33 modules, 801 videos with an author. Per-program table:
`~/Downloads/shibari-catalog/{counts.csv,programs.json}`; the finished library
index is `~/Downloads/shibari-catalog/library-index.jsonl`.

When grepping a run log for rate limiting, do not match bare numbers: video
counters like `ok 429` and `ok 503` false-positive against `429|503`. Match
`RATE LIMIT` alone.
