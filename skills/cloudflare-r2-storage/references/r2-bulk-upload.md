# R2 bulk-upload recipe (slug keys + manifest + parallel multipart)

For a media set (e.g. a course's videos) that must land on R2 with stable, URL-safe keys and a server-side id→key map.

## Key scheme
- Slug keys: `<module>/<collection>/<NN>-<lesson-slug>.mp4`. The slug is NOT
  `[^a-z0-9]+ → '-'` — that rule is wrong in three ways and each way silently
  mismatches a different set of files:
  ```python
  def slug(s):
      s = unicodedata.normalize("NFKD", s)                              # FIRST
      s = s.replace("&", " and ").replace("'", "").replace("\\u2019", "")
      s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()
      return re.sub(r"-{2,}", "-", s) or "x"
  ```
  - `&` becomes the word `and`, not a hyphen: `Motion & Intention` → `motion-and-intention`.
  - apostrophes are DELETED, not hyphenated: `Gorgo's` → `gorgoes`, not `gorgo-s`.
  - NFKD first, then do NOT strip the combining marks. NFKD splits `ä` into `a` +
    U+0308 and that combining mark becomes a hyphen: `Bänana's` → `ba-nanas`.
    Stripping the marks after NFKD gives `bananas` and mismatches; dropping NFKD
    gives `b-ananas` for a precomposed name and mismatches too. Both halves earn
    their place, and they agree only by accident when the source name is already
    decomposed — which on HFS+/APFS it usually is, so a rule fitted against disk
    names alone looks correct right up until a composed name shows up.
- Build the key from PARSED parts and slug each part — do not slug the whole stem
  in one pass. The ordinal is re-formatted, not passed through:
  ```python
  m = re.match(r"^(\d+)[-_. ]+(.*)$", stem)      # stem = basename minus .mp4
  ordinal = int(m.group(1)) if m else 0           # no number -> 0 -> "00-"
  title   = (m.group(2) if m else stem).strip()
  key = "%s/%s/%02d-%s.mp4" % (slug(module), slug(collection), ordinal, slug(title))
  ```
  A file with no numeric prefix lands as `00-<slug>.mp4`, and the ordinal is
  zero-padded to two digits regardless of how it appeared on disk. One-pass
  slugging agrees for the ordinary `NN-Title.mp4` case and diverges on both edges.
- **Fit the slug against the WHOLE live key list, never a sample.** A deployed
  catalog of 28-38 entries scored a WRONG rule 100%, because none of its entries
  contained an apostrophe or an ampersand. Score the candidate rule against every
  key in the bucket; one unexplained miss means the rule is still wrong, not that
  one file is odd.
- **`videoId` must be copied from what is DEPLOYED, never re-derived.** The key
  generator and the deployed catalog can disagree — `single-hyphens` versus
  `r2_key` with `/` → `--`. Only the deployed shape is live, because that is the
  string already persisted against each buyer in the progress rows; regenerating
  the catalog from the older script orphans every existing record. Read the shape
  out of the deployed catalog before writing code that builds an id.
- Generate a `video-manifest.json` / catalog keyed by the object key with `{module, lesson, size_mb, duration_s}`; idempotent across runs.

## Pick the tool by SET SIZE, not by file size
- **Tens of files** → threaded `aws s3 cp` (below). Simple, no extra install.
- **Hundreds-to-thousands of files / hundreds of GB** → `rclone` against the same S3 endpoint (next section). Resume, real parallelism, cheap re-runs.
- `wrangler r2 object put` for a whole set silently writes the first ~200MB files to LOCAL storage and rejects the rest. Never start with it.

## Uploader (threaded, multipart via aws s3 cp)
```python
import subprocess, os, re, json, glob
from concurrent.futures import ThreadPoolExecutor

ED = "/path/to/_edited"                 # source dir, one subdir per module
BUCKET = "<bucket>"
EP = "https://<ACCOUNT_ID>.r2.cloudflarestorage.com"   # account-level, no bucket
ENV = dict(os.environ); ENV.update(AWS_ACCESS_KEY_ID=..., AWS_SECRET_ACCESS_KEY=..., AWS_DEFAULT_REGION="auto")

def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
def meta(f):
    rel = os.path.relpath(f, ED); folder, lesson = rel.split(os.sep, 1)
    lesson = os.path.splitext(lesson)[0]; mod = folder.split(' - ')[0]
    key = f"{mod}/{slug(lesson)}.mp4"
    dur = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",f],capture_output=True)
    return key, {"module": mod, "lesson": lesson, "key": key, "size_mb": round(os.path.getsize(f)/1e6,1),
                 "duration_s": round(float(dur.stdout.decode().strip()),1) if dur.returncode==0 else 0}

def upload(f):
    key, m = meta(f)
    r = subprocess.run(["aws","s3","cp",f,f"s3://{BUCKET}/{key}","--endpoint-url",EP,"--content-type","video/mp4"], env=ENV, capture_output=True)
    return key, r.returncode==0, m

with ThreadPoolExecutor(max_workers=4) as ex:
    results = list(ex.map(upload, sorted(glob.glob(os.path.join(ED,"*","*.mp4")))))
manifest = {k: m for k, ok, m in results if ok}
json.dump(manifest, open("video-manifest.json","w"), indent=2)
```

## rclone path for a large set

Remote config (S3-compatible; the endpoint is account-level, no bucket suffix):
```ini
[r2]
type = s3
provider = Cloudflare
access_key_id = <id>
secret_access_key = <secret>
endpoint = https://<ACCOUNT_ID>.r2.cloudflarestorage.com
region = auto
acl = private
no_check_bucket = true
```
`no_check_bucket = true` is REQUIRED whenever the token is bucket-scoped: rclone otherwise probes/creates the bucket first and every operation fails with `CreateBucket … AccessDenied`. A denied `rclone lsd r2:` (ListBuckets) is normal for such a token — check reachability with `rclone lsf r2:<bucket>` instead.

Transfer:
```bash
nohup nice -n 10 rclone copy <src_dir> r2:<bucket> --config ~/.config/rclone/r2.conf \
  --copy-links --transfers 8 --checkers 8 --s3-chunk-size 32M --s3-upload-concurrency 8 \
  --stats 60s --stats-one-line --log-file <work>/r2_upload.log --log-level INFO &
```
- Progress/verification: `rclone size r2:<bucket>` (objects + bytes) and `grep -c ERROR <log>`; objects kept climbing while the stats line lagged, so trust `rclone size`, not the log tail.
- Re-running the same `copy` is the re-sync: unchanged objects are skipped by size/mtime, so only what changed re-uploads. Run it again AFTER any writer on the source tree has stopped, and expect that pass to repair mid-rewrite casualties.
- `nice -n 10` keeps the upload from starving a concurrent encoder on the same disk.

### Slug keys with no data copy: a symlink farm
To get URL-safe keys without renaming or duplicating the media, build a farm of symlinks whose paths ARE the keys and upload with `--copy-links`:
```python
# for each source file: compute key, then
os.makedirs(os.path.dirname(dst), exist_ok=True)
os.symlink(src, dst)          # dst = farm/<module>/<collection>/<NN>-<title-slug>.mp4
```
Then `rclone copy <farm> r2:<bucket> --copy-links …`. The farm is tiny, regenerable, and lets the catalog and the upload share one key function. Keep the farm OUTSIDE any tree a concurrent job walks.

### Triage a slow or failing transfer, in this order
1. **Uplink** — `curl -o /dev/null -w '%{speed_upload}\n' -X POST --data-binary @20MB.bin https://speed.cloudflare.com/__up` measures the real path to Cloudflare. ~92 Mbps is normal; if this is fast, the network is not the problem.
2. **Source disk read** — `dd if=<big file> of=/dev/null bs=1m count=300`. On a shared spinning volume with an encoder running, ~8 MB/s is normal and becomes the ceiling.
3. **Flags** — only after 1 and 2: raise `--transfers` / `--s3-upload-concurrency` (stock defaults crawl).
4. **Source churn** — `sizes differ src … vs dst …` in the log means the file was rewritten mid-read; not a transport fault. Re-sync after the writer stops.

### Credentials on the remote host (never in argv, never echoed)
Fetch into a shell variable and pipe the config over ssh — values never appear in a command line, in your log, or in the transcript:
```bash
AK=$(doppler secrets get R2_ACCESS_KEY_ID -p <proj> -c <cfg> --plain)
printf '[r2]\ntype = s3\naccess_key_id = %s\nsecret_access_key = %s\nendpoint = %s\nno_check_bucket = true\n' "$AK" "$SK" "$EP" \
  | ssh <host> 'umask 077; mkdir -p ~/.config/rclone; cat > ~/.config/rclone/r2.conf; chmod 600 ~/.config/rclone/r2.conf'
```
Print only lengths (`${#AK}`) to confirm the fetch worked.

## Verify, don't trust
- Count objects on R2 and reconcile against the manifest: `rclone size r2:<bucket>` (or `aws s3 ls s3://<bucket> --recursive --endpoint-url "$EP"`).
- **Counting objects is not reconciling.** The media tree, the bucket, and any
  per-item metadata payload are three independent records of the same set and they
  drift apart. Join all three into one ledger:
  - **A** walk the tree, parse `NN-Title.mp4` into module / collection / ordinal / human title
  - **B** `aws s3 ls --recursive` for key, size and last-modified (authoritative for keys)
  - **C** the per-program/per-item metadata payload (titles, authors, durations, playback ids)

  Join A→B by slugging A's relative path with the generator's rule, and A→C on
  ordinal-within-collection, falling back to exact basename then humanised title.
  Read the mismatches as defects, not noise: a row matching C but not B is a file
  that was never uploaded; a row matching B but not A is an object whose source is
  gone. A set that had passed several object-count checks still contained exactly
  one file with no object at all — only the per-file join found it. Write the
  ledger OUTSIDE the synced tree so the next upload cannot pick it up.
- **The bucket can serve an OLDER cut of a file the disk has already replaced.**
  Compare `os.path.getsize` per file against the `aws s3 ls` size for its key, and
  find the drifted subset by mtime: files rewritten after the upload window are the
  stale ones. A rewrite still in flight returns garbage sizes if you sample
  mid-write (one file measured 232 MB then 201 MB minutes apart), so wait for the
  volume to be quiet, re-run, and confirm the reading is byte-stable before
  reporting any count. A re-cut does not change keys, so the re-upload is a plain
  overwrite and existing ids survive — only a key RENAME forces a data migration.
- The first manual test upload adds one extra object — account for it or delete it.
- Content-type must be `video/mp4` (set per object; rclone infers it from the extension) or the signed GET returns the wrong type.
- A generated catalog is a SNAPSHOT of what was uploaded at that moment. Regenerate it after the upload finishes and reconcile its count against the bucket, or downstream lookups 404 for everything that landed later.

## Pitfalls
- `wrangler r2 object put` for a whole set will silently upload the first ~200MB files to LOCAL store and reject the rest — do not start with it.
- Set `AWS_DEFAULT_REGION=auto`; a missing/other region makes the presigned URL 403.
- Missing `no_check_bucket = true` on a bucket-scoped token fails even the first object.
- Keep the uploader's endpoint/creds in env, never hardcode the secret into the repo.
