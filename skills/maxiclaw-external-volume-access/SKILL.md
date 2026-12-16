---
name: maxiclaw-external-volume-access
description: Read files on maxiclaw's external 4TB volume.
---

# maxiclaw external volume access

Reading `/Volumes/4TB` (the WD Elements media store) on maxiclaw from an agent context.

Full Disk Access is **already granted** to `/usr/libexec/sshd-keygen-wrapper`, which
covers ssh sessions and therefore covers every tool below. Do not ask the user to
approve disk access again, and do not add sshd to Full Disk Access as a "fix" — it is
already there.

## Use the tool, not ad-hoc commands

All access goes through one read-only helper on maxiclaw:

    ssh mini '~/bin/4tb probe'                     is the volume answering reads?
    ssh mini '~/bin/4tb check'                     probe + index rows + video count
    ssh mini '~/bin/4tb ls shibari'                list a directory
    ssh mini '~/bin/4tb read shibari/_index.jsonl 4096'   read bytes to stdout
    ssh mini '~/bin/4tb size shibari'              tree size + file count
    ssh mini '~/bin/4tb stat <path>'               size / mtime / NFC check
    ssh mini '~/bin/4tb find shibari -name "*.mp4"'  walk and print paths
    ssh mini '~/bin/4tb -t 240 find shibari -name "*.mp4"'  long walks; raise the timeout

It is read-only by construction and never opens the volume for writing, so it needs no
approval. Paths are relative to `/Volumes/4TB` unless absolute, and output paths are
NFC-normalised so they compare cleanly against the library index.

## Do not diagnose the volume from the wrong signals

Three signals that look like evidence and are not:

1. **Raw device reads.** `/dev/rdisk*` is `crw-r----- root:operator`, and `maxsmacmini`
   is not in `operator`. `dd if=/dev/rdisk4` fails with `Interrupted system call` — and
   so does `dd if=/dev/rdisk3`, the internal disk. A raw-read failure proves nothing
   about the 4TB and must never be used as a hardware verdict.
2. **`df`, `stat`, `diskutil info`.** They answer from kernel cache. During the
   2026-09-11 incident they kept reporting a healthy mounted volume, with correct free
   space and correct file size, while every real read failed. `4tb probe` performs an
   actual 512-byte data read; use it.
3. **`diskutil verifyVolume` / `repairVolume`.** They return "This operation is restricted
   by Sandbox; check your settings in System Settings > Privacy & Security > Files and
   Folders (-69464)" from an agent shell. That is a restriction on the *caller*, not a
   diagnosis of the disk, and not something to ask the user to approve mid-incident.

## When a read really does fail

Symptom set from the 2026-09-11 incident (~4.5 h): every data path returns `Interrupted
system call` after ~5 s; `ls`/`find`/`du` fail; `mdutil -s` says "could not resolve
path"; cached metadata still answers. Kernel showed `(HFS) hfs_clonefile: cluster_write
failed` on the volume shortly before reads broke.

Sequence that respects the user's time:

1. `4tb probe` to confirm the current state — never trust a stale failure.
2. Establish who can still read it. If a GUI session on maxiclaw can read the drive, the
   hardware is fine and this is contextual or filesystem-level, not a dead disk.
3. Report that distinction before recommending anything. Never tell the user to unplug or
   replug a drive that a GUI session is happily reading.
4. Only once access is confirmed broken for every context, escalate to a filesystem check
   (First Aid, or `sudo fsck_hfs -y` with the volume unmounted).

## Filenames in this library

Some paths contain `'` and `&`. A naive shell `find | while read` mangles them (`'`
becomes `39`, `&` becomes `amp`) and silently skips roughly 16 files. Always go through
`4tb find`, which handles them.
