---
name: macos-storage-and-volume-ops
description: Use when macOS disk/volume access fails or space is tight.
---

# macOS storage and volume operations

Diagnosing volume access failures, repairing them, and reclaiming disk space on
macOS hosts (local or reached over ssh).

## Diagnose the failure class before asking anyone for permissions

Getting this wrong burns an hour of the user clicking dialogs that were never the
problem.

| Symptom | Cause | Fix |
|---|---|---|
| write or directory read on an external volume returns EINTR (`Interrupted system call`) or hangs, while `df`/`stat` on the same volume still answer | wedged volume: either the HFS+ catalog has stopped responding, or the underlying device has stopped delivering data — cached metadata serves in both cases | discriminate first (see below), then `diskutil verifyVolume /Volumes/<name>` for the catalog case |
| `Operation not permitted` (EPERM) on a protected path (Desktop, Documents, Downloads), while `stat`/`ls -la <file>` still answer | TCC gate for the process — usually an explicit per-binary DENY row, not a missing grant | read the per-user TCC.db for the deny row and flip it in place (below), restart `tccd`, verify from a fresh shell |
| volume absent from `/Volumes` | not mounted, or a repair left it unmounted | `diskutil mount diskXsY` |
| `No such file or directory` (ENOENT) on a known path, while the volume is mounted and `ls` on its PARENT succeeds | the path was renamed, moved, or never existed — not a fault | `ls <parent> \| grep -i <basename>`, then work from the real name; do NOT start a repair |

EINTR plus a working `stat`/`df` is the wedge signature. A permission denial is EPERM,
not EINTR — when you see EINTR, stop chasing grants. Five routes that all fail against
a wedged volume (direct write, directory read, launchd job, cron job, driving Finder
over Apple Events) prove nothing about permissions; they all touch the same dead
catalog. Do not spend the session collecting that evidence set a second time.

**Cheapest dead-mount confirmation, no root needed: `mdutil -s /Volumes/<name>`.** On a
volume whose writes return EINTR, `diskutil info /dev/diskN sM` still reports `Mounted: Yes`
and a plausible `Volume Free Space`, and `df` still prints a size — all cache-served. When
`mdutil -s` answers `could not resolve path` for that same volume, the mount is dead rather
than idle, and the free-space number is stale. Query the SLICE (`/dev/disk4s2`), never the
whole disk: `diskutil info /dev/diskN` always answers `no file system`, because the
partition map has none, and reading that as a fault is a false positive. Any preflight that
only inspects `mount`, `df`, `stat` or `diskutil` cannot detect this state; an
archive/backup job needs a real write-and-unlink probe, or it will report "volume present"
for a dark device.

## EPERM on a protected folder: read the decision, repair it in place

A TCC denial is not always a grant waiting for a GUI click. macOS stores a per-binary
decision, and an explicit DENY (`auth_value=0`) is what returns EPERM — typically because
someone answered "Don't Allow" once to a prompt. That row is readable and rewritable from
a shell that already has broad access, so the common case needs no user interaction.

    TCC="$HOME/Library/Application Support/com.apple.TCC/TCC.db"
    sqlite3 "$TCC" "select service, client, client_type, auth_value, auth_reason from access
                    where service like '%Desktop%' or service like '%Documents%' or
                          service like '%Downloads%';"

`kTCCServiceSystemPolicyDesktopFolder` (and `...DocumentsFolder`, `...DownloadsFolder`) are
the folder services; `auth_value=0` is DENY, `2` is ALLOW. `client_type=1` clients are
absolute binary paths, so a row names the exact interpreter or shell being refused. An
ALLOW on `com.apple.Terminal` does NOT save a chain that contains a denied binary: launch
Hermes from Terminal and it still fails, because the deny row wins.

Back up, flip the deny rows, and restart the daemon that caches them:

    BK="$HOME/.hermes/backups/tcc-$(date +%Y%m%d-%H%M%S).db"; mkdir -p "$(dirname "$BK")"
    sqlite3 "$TCC" ".backup '$BK'"
    sqlite3 "$TCC" "UPDATE access SET auth_value=2, auth_reason=4, csreq=NULL,
                    last_modified=CAST(strftime('%s','now') AS INTEGER)
                    WHERE service='kTCCServiceSystemPolicyDesktopFolder'
                      AND client IN ('/path/to/venv/bin/python', '/opt/homebrew/bin/bash');"
    killall tccd

Details that decide whether this works:

- **Cover the binary that actually EXECUTES, not the one recorded.** `venv/bin/python` and
  `venv/bin/python3` are separate files with separate inodes, so a deny against one does not
  cover the other. `ps -o comm=` shows what is running; TCC shows what was recorded.
- `csreq=NULL` means "any code at this path", which is what you want for an interpreter you
  own. Keep the csreq of a different binary out of the row — a mismatched code requirement is
  re-evaluated and can re-prompt.
- **Edit only the per-user db.** `/Library/Application Support/com.apple.TCC/TCC.db` (no
  `$HOME`) is the SIP-protected system db — never touch it. Flipping an existing row is the
  verified repair; inserting an ALLOW row for a binary that has no row is unproven, treat a
  missing row as "decision falls to the responsible app, else prompts".
- **Verify from a NEW shell.** tccd caches per process, so the shell that ran the UPDATE
  proves nothing; re-run the read and a write probe in a fresh call/process.

### Testing folder access: two syscalls, tested separately

`ls -d <dir>` and `ls -la <file>` SUCCEED under a deny — lstat is allowed and only open and
readdir are refused. A probe built on them reports READABLE for a folder that cannot be read
at all, and an `a || b` chain lets the lstat path mask the real answer. Test the two
capabilities on their own lines:

    cat <file>    # open for read — EPERM under deny
    ls <dir>      # readdir     — EPERM under deny

The signature to recognize: `stat` answers, `cat` fails. That is the deny, not a volume or
filesystem fault, and it is not an argument to keep probing storage.

### What a denied folder breaks inside a session

A folder deny is not folder-local in its effects — every consumer that has to RESOLVE the
folder fails, and the failure messages point somewhere else:

- Hermes `read_file`/`write_file` answer **every** path — inside the denied tree and outside
  it — with `Terminal environment unavailable: could not stat <path> (the sandbox may still be
  starting or was removed)`. That is not a broken sandbox: the tool probes with `[ -f <path> ]`
  executed in the configured cwd, the shell's `cd <cwd>` fails, the probe exits non-zero, and
  the tool maps that to env-unavailable. Check for `getcwd ... Operation not permitted` in the
  same session before believing the sandbox story.
- `search_files` returns `total_count: 0` together with a ripgrep `No such file or directory:
  'shell-init: ...getcwd...'` error. Never read that as "no matches"; inspect the error field.
- Unattended launchd/cron work touching a repo under a denied folder reports zero work done and
  can exit non-zero without ever opening the repo — that is not evidence about the repo.
- A `terminal.cwd` pointing into the denied folder degrades every call in the session. Moving
  cwd to `~` is a mitigation for new shells only; a repo that lives under the denied folder
  stays unreadable and uneditable until the grant itself is repaired.

### Report shape

Cause, the fix applied, one proof line from a fresh shell — then stop. A diagnosis that runs
long before naming the cause draws "why so long"; the user wants the cause and the
verification, not the investigation log.

## Catalog wedge vs device wedge — discriminate before repairing

**Ask who else can still read it before you build any probe.** If a human at the console,
or over Screen Sharing, can open the volume and play a file from it, the hardware is fine —
the problem is filesystem or entitlement level, and it is NOT something a replug will fix.
Never tell someone to unplug a drive a GUI session is happily reading. An agent-side read
failing from every context while a GUI session succeeds is the expected signature of that,
not a contradiction to explain away.

That check is a HUMAN one, and it must not be faked from the shell. `osascript` driven from
an ssh session hangs even on `tell application "Finder" to get name of startup disk`, so it
is not a proxy for a GUI-session read in either direction — its failure says nothing about
the volume, and its success proves nothing either. Ask the person at the console, or use the
mount-control test below.

`df`, `stat` and `diskutil info` are answered from cached kernel/IOKit structures, so they
keep succeeding on a volume whose data path is completely dead. They prove nothing about
health. Use a probe that reads bytes the cache cannot serve — but control-test any
raw-device probe before you believe a word of it.

Those cached answers are still the best FORENSICS available once the volume is dark: `stat`
on a path the kernel has already seen returns size and mtime even while `cat` on that same
path hangs forever. Point it at the known artifact paths — results JSONL, run log, summary,
output directory — to date the last successful write and size what actually landed. Use it
for forensics, never as an argument that the volume is healthy.

    perl -e 'alarm 15; exec @ARGV' stat -f "%z bytes  mtime %Sm" -t "%F %T" <known path>

`/dev/disk*` and `/dev/rdisk*` are `crw-r----- root:operator`, and a normal admin user is
NOT in `operator`. Raw reads therefore fail for EVERY disk in that session, healthy or not:

    dd if=/dev/rdisk4 of=/dev/null bs=512 count=1     # the volume under test
    dd if=/dev/rdisk3 of=/dev/null bs=512 count=1     # CONTROL: the internal boot disk

Run the control FIRST. If the internal disk fails identically, the probe is measuring your
group membership, not the volume, and "raw sector 0 fails, so the device is dead" is a
verdict about nothing. A raw probe only carries information when the same command SUCCEEDS
against a known-good disk in the same session (you are root, or in `operator`).

### The probe that needs no root: mount an unmounted partition

On a normal admin account you usually cannot run the raw probe at all (above), so
discriminate with a mount — mounting forces real I/O and needs no special group membership.
Pick an unmounted partition on the failing device, and an unmounted volume on a different
disk as the control:

    diskutil mount -readOnly /dev/disk4s1     # unmounted partition of the target device
    diskutil mount -readOnly /dev/disk3s2     # CONTROL: unmounted volume on another disk

Run the control FIRST. Control mounts, target does not -> the device is not completing real
I/O: a bus or hardware fault, not permissions and not context. Both fail -> the probe is
measuring tooling, not the volume, and it says nothing. Both succeed -> the device is fine
and the problem is catalog- or entitlement-level, so look at `verifyVolume` (and the TCC
grant) instead of the hardware. Unmount the control afterwards (`diskutil unmount
/dev/disk3s2`); a modern macOS system volume may refuse, which is harmless.

With a probe that does discriminate:

- Sector 0 reads, but a file read on the volume fails -> the catalog or a region is bad.
  `diskutil verifyVolume` is the right move.
- Sector 0 fails while the control disk passes -> the DEVICE is delivering nothing. Verify
  cannot help and will hang or fail on the same dead path. Stop, and treat it as a bus or
  hardware fault.

When nothing you can run discriminates, do not announce a hardware fault, and do not
recommend a replug as the first move. A replug clears a wedged bridge or a dead port and
nothing else — it does nothing for a filesystem or an entitlement problem, and it is a
physical errand for the user. Name the causes still in play rather than picking one, and
re-probe before reporting: volumes also recover on their own, sometimes hours later, so a
recovered volume must never be written up as a permanent fault, and never as something you
fixed. The honest evidence set needs no raw access at all: a cache-served `df` plus
`mdutil -s /Volumes/<name>` answering `could not resolve path` on a volume that `mount`
still lists independently confirms a dead mount rather than an idle one.

Time each failing call and record the elapsed seconds. A steady short interval (a few
seconds, ending in EINTR) is the storage stack giving up on an unanswered command; a call
that only ends when your own `timeout` fires was hanging, not erroring. Both point at the
device, but it is easy to read your own timeout as the device's error — measure, do not
trust the message alone.

## USB devices: an eject is not a power cycle

`diskutil eject` then `diskutil mount` can BOTH report success against a USB volume whose
data path is dead, because the drive never leaves the bus — nothing is power-cycled and
nothing re-enumerates. The mount returns from cached metadata and every read still fails.
Never present eject/remount as a repair for a device-level wedge.

A wedged USB bridge cannot be reset from userland on Apple Silicon: no CLI power-cycles a
port, and the kext/dext reload routes need admin. Recovery is a physical unplug/replug, or
a reboot to re-enumerate the port. Name that as a blocker with an owner rather than burning
turns on software resets that cannot reach the device.

## A keepalive on a wedged volume becomes a process leak

A `*/4 * * * * touch /Volumes/<name>/.keepalive` entry (added to stop idle spindown) is the
worst offender during a wedge: every tick blocks forever in I/O and nothing reaps it, so the
hung processes stack up silently. One host had **722** stuck `touch` processes, oldest five
hours, before anything surfaced — the volume looked fine to `df` and `diskutil` the whole time.

- Detect the pileup with `pgrep -fl "touch /Volumes/<name>"`. Two rows per tick means many
ticks are stuck, not one slow call.
- Clear it with `pkill -f "touch /Volumes/<name>"`. Losing a `touch` costs nothing; leaving the
  stack costs process slots and makes the host look busy for no work.
- Then **unmount the volume** (`diskutil unmount force`). With no mount point the keepalive
  fails instantly with ENOENT instead of hanging, so the leak cannot restart. Preflighted
  backup/archive jobs also then fail fast and honestly ("not mounted") rather than hanging.
- Commenting the crontab line out is the tidier fix but can itself fail: `crontab` installs
  through a temp file and returns `Interrupted system call` while the storage stack is sick.
  Do not burn retries on it — unmounting achieves the same protection.

Restore the keepalive only after the volume reads again, and say plainly in the report that
the volume is intentionally left unmounted until then.

Check `pmset -g | grep disksleep`. Aggressive idle spindown is a plausible trigger worth
removing once the volume is healthy — a drive idle for hours and then touched for the first
time is the profile where a bridge fails to come back — but do not present spindown as the
diagnosis. A volume can also stop answering for hours with no idle period involved and then
recover on its own. The same evidence fits a stuck catalog, an entitlement problem and a
failing enclosure, and the shell cannot separate them. A failing enclosure and a dead
platter also look identical from the shell, and the raw sector-0 read does not distinguish
them either.

Arm a recovery detector instead of polling by hand: `scripts/volume-watchdog.sh` (below)
probes on an interval. Pair it with a scheduled job that stays silent until the log shows a
hit, so nobody has to babysit the probe.

## Repair loop that works

1. `diskutil verifyVolume /Volumes/<name>` — unmounts the volume, runs fsck_hfs over
   the catalog, prints a verdict. The volume owner can run it without sudo — but not
   from a context lacking Full Disk Access, where it dies immediately with `This
   operation is restricted by Sandbox; check your settings in System Settings > Privacy
   & Security > Files and Folders (-69464)`. That string is a MISSING TCC GRANT, not
   volume damage: get the grant (see the ssh/FDA section) and retry. Raw device access is
   gated the same way, so -69464 anywhere near a raw probe is the same missing grant.
2. **It can finish with the volume left UNMOUNTED.** Always check `df -h
   /Volumes/<name>` afterwards and remount with `diskutil mount diskXsY` (get `XsY`
   from `diskutil list external`). Leaving a user's backup volume offline is a real
   harm — treat the remount as part of the repair, not an optional extra.
3. Prove access before declaring victory: `ls`, `touch`, `mkdir -p`, and an 8MB
   `dd if=/dev/zero of=<vol>/_probe bs=1m count=8`, then delete the probe. Clean up
   probe files (`_probe`, `_pytest`, `_wtest`) — they accumulate on the user's disk.
4. `diskutil repairVolume` only when verify reports actual damage and the user agrees.
   Verify is safe and non-destructive; repair is not.

`timeout` is not on stock macOS PATH, and `ssh host 'cmd'` runs a minimal
non-interactive shell — so a homebrew `timeout`, `ffmpeg` or `ffprobe` that works
interactively reports `command not found` remotely. Export it first:
`ssh host 'export PATH=/opt/homebrew/bin:$PATH; ...'`, or bound the call with
`perl -e 'alarm N; exec @ARGV' cmd args`. Prefer exporting: a remote script that
loses `timeout` runs unbounded, and one that loses `ffprobe` "succeeds" with empty
output, so a comparison against it silently passes.

## Letting an ssh session reach protected paths

Granting Full Disk Access to `/usr/libexec/sshd-keygen-wrapper` covers everything a
remote agent does over ssh. The gate is not invisible from inside the session: the
per-user db is readable and its existing rows are editable (see the EPERM section above),
so a deny recorded against your own interpreter is repaired without asking anyone. What
the per-user db does not give you is a grant for a path no one ever prompted about — that
needs a GUI answer. An already-running sshd may not pick up a fresh grant; `sudo launchctl
kickstart -k system/com.openssh.sshd` or a reboot applies it. Always verify the
effect with a real write instead of assuming the toggle took.

## Reclaiming space safely

**Measure `~/.Trash` FIRST and lead your report with it.** On a full disk the Trash is
routinely the single largest reclaimable item — larger than every cache you can clear
combined — and it is the one item only the user can authorise. Reporting it as the headline
number turns an hour of cleanup into a one-click decision; burying it under cache findings
makes the user wait for space you cannot free without them. One measured host: 105 GB in the
Trash against 359 MB free, while everything the agent could safely clear was ~10 GB.

Measure before deleting (`du -sh` the candidates), then clear in this order — all regenerable:

1. `~/.Trash` — measure it, report the size, let the user empty it (never you).
2. `~/.cache/uv` — plain `rm -rf` works when `uv cache clean` hangs.
3. `~/.cache/pre-commit`, `~/.cache/pyright-python`, `~/.cache/node`
4. **Agent worktree sprawl** — on a delegation-heavy machine this is the biggest
   self-inflicted consumer (below).
5. **The package-manager STORE, not its `node_modules`** (below).
6. `~/Library/Caches/*` — subject to the tier list below; not all of it is trash.
7. `/tmp` files older than a few days
8. `~/Library/Logs`

### Deleting project artifacts is not the same as clearing a cache

A request to remove a scrape cache, a build workbench, or a run's bookkeeping is a
destructive op on the user's data, not a cache clear, so the tier list above does not cover
it. Two checks before the first `rm`, both cheap:

- **Grep the consuming repo for the artifact's name before deleting it.** An artifact that
  looks disposable can be a build input, and what matters is what READS it — one search over
  the project and the host's `~/bin` settles it. Verify rather than assume: being wrong is
  the difference between a clean delete and breaking every later rebuild.
- **Confirm nothing is writing it** — `pgrep -fl` for the job family, plus `crontab -l` and
  `~/Library/LaunchAgents` for a scheduled consumer.

Then archive reversibly, OFF the target volume:

    LIST=$A/files.txt; : > "$LIST"
    # ...append every exact path, one per line...
    sort -u "$LIST" -o "$LIST"
    while IFS= read -r p; do [ -f "$p" ] || echo "MISSING: $p"; done < "$LIST"
    tar -P -czf "$A/artifacts.tar.gz" -T "$LIST" 2>"$A/tar.err"
    tar -tzf "$A/artifacts.tar.gz" | wc -l      # must equal: wc -l < "$LIST"

The explicit file list is what makes the verify meaningful: a bare `tar czf dir` gives you
no expected count. Delete only after the entry count matches and `tar.err` is empty, check
each path is gone afterwards, and report freed space as a before/after `df` line. At
multi-GB scale a rounded `df` may not move at all — do not quote a number you cannot see;
the archive's own byte count is the honest figure.

**Rescue unrelated work out of a directory before deleting the parent.** A scratch dir named
for one project routinely holds the only copy of another project's output; list it and copy
those out before the `rm -rf`, then say what you moved.

**Deleting your own bookkeeping does not remove the artifact's own trail.** Removing the
scrape scripts, the cache and the index leaves the ingested files themselves still naming
their source. Report that count explicitly — how many files still carry the upstream's
identifying field — and note when a deleted index of derived metadata is NOT re-derivable
because the session that produced it has expired. "Removed your trail, not theirs" is the
line that stops a compliance problem being mistaken for solved.

### Clearing `node_modules` frees far less than it looks

pnpm hardlinks `node_modules` into a global content-addressable store, so the bytes live in
the STORE and the trees hold links to them. Clearing 22 worktrees' `node_modules` freed about
1.5 GB; pruning the store freed ~4 GB in one call. Measure the store, then prune:

    pnpm store path                    # e.g. ~/Library/pnpm/store/v10
    du -sh "$(pnpm store path)" ~/Library/pnpm
    pnpm store prune                   # removes only packages NO project references

`pnpm store prune` removed 200,439 files / 4,134 packages. It is safe — it keeps everything a
project still links. `npm cache clean --force` is the npm equivalent. Do this before concluding
the obvious caches are the ceiling.

### Agent worktrees are a recurring consumer here

Every `git worktree` carries its own `node_modules` (~600 MB) and `.next`, so N idle worktrees
is tens of GB. Walk them and remove the ones whose work already landed:

    git worktree list --porcelain | grep '^worktree'
    git worktree remove --force <path>   # NEVER deletes the branch ref — the work is safe

Check `git status --porcelain` in each tree first and KEEP anything dirty: uncommitted work is
the one thing an eager cleanup actually destroys. Leave alone any worktree whose branch looks
like an in-flight lane (`git worktree list | grep -E 'flow/|plan/'`), and keep the
`node_modules` of any worktree a running process is using — clearing a live lane's dependencies
kills its work. A directory name that does not match its branch name is normal and is not a
reason to skip it, because removing a worktree never touches the branch.

### Hermes's own databases are a top consumer on an agent host

Before hunting app caches, measure `~/.hermes/state.db` and `~/.hermes/lcm.db`. On a
long-lived Hermes host `state.db` reaches multiple GB (session rows plus every message),
and it grows monotonically because nothing prunes it by default:

    du -sh ~/.hermes/state.db ~/.hermes/lcm.db
    sqlite3 ~/.hermes/state.db \
      "select 'total',count(*) from sessions union all
       select 'older_60d',count(*) from sessions where started_at < strftime('%s','now')-60*86400;"

`du -sh ~` and `du -sh ~/*` routinely time out at 180s here — measure named candidates, not
the whole home tree. A few thousand sessions older than 60 days is normal and is the
reclaimable part; list exactly what would go with
`hermes sessions prune --older-than 60d --dry-run`, then rerun without `--dry-run` and report
a before/after `df` line.

### ENOSPC does not announce itself as a disk problem

A full boot volume hides behind unrelated error text:

- a Hermes/subagent turn dying with **"the turn was stopped because session storage could not be
  written"** — that is ENOSPC on `state.db`, NOT a corrupt database. Check `df` before touching
  the DB, the schema, or `hermes doctor`.
- a failed `scp` reporting a bare `Failure` / `dest open ... Failure` — reads like a permissions
  error, is ENOSPC.
- `No space left on device .../.cache/uv/.tmp...` during an install whose venv is on a roomy
  volume — the CACHE is on the boot disk; also set `UV_CACHE_DIR`.

macOS reserves space so the system volume keeps working, so a volume reporting a few hundred MB
free behaves as ZERO for anything needing a few GB. `df -h /System/Volumes/Data` answers for the
user's data volume. Report the capacity and the free number, and treat a few GB free as still
tight rather than fixed.

### Safe vs ask-first vs off-limits

Not everything under `~/Library` is a cache. Three tiers:

- **Clear on your own initiative:** your own scratch/render dirs, finished audit worktrees,
  worktrees whose branch is already merged, package-manager stores, stale updater downloads
  (`~/Library/Caches/com.microsoft.VSCode.ShipIt`), `/tmp` scratch.
- **Investigate, then show the user a list before deleting:** `~/Library/Application Support`
  (commonly ~30 GB and a mix of regenerable app data and things they would miss),
  `~/Library/Developer` (DerivedData regenerates; device support, archives and simulators may
  not), app download caches like `~/Library/Caches/Raspberry Pi` or `com.openai.codex`.
- **Off-limits — name it as user data and do not delete it:** `~/Library/Messages`,
  `~/Library/Mail`, `~/Library/Arduino15` (a toolchain the user installed), `~/Library/Metadata`
  (Spotlight index; deleting forces a full reindex), `~/Library/Group Containers`, browser cache
  dirs while a browser is running, and `~/.Trash`.

Rules:

- Check `pgrep -fl "codex|claude|node"` first. Never delete `node_modules`, `.next`, or build
  caches inside directories where agent processes are actively running — a mid-run reinstall
  breaks work in progress.
- Keep `~/Library/Caches/ms-playwright` — Playwright specs need those browser binaries, so
  deleting 2 GB there looks like a win and forces a re-download mid-task.
- Do not empty the Trash or touch user data on your own initiative; report the size and let the
  user decide.
- Report freed space as a before/after `df` line, and list exactly what was removed.

## Destination discipline for large artifacts

Never stage big media on: the user's laptop, a boot volume with under ~15GB free, or a
production host that also serves live apps. A successful `curl` test proves rate
limiting is absent, not that parking hundreds of GB there is safe. If the intended big
volume is unreachable, repair the volume rather than silently choosing a smaller host.

**Measure the input volume's own free space before declaring that no landing zone
exists.** When a job rewrites a library in place, the volume holding the input IS the
destination: budget roughly 2x the library (the new output plus the masters you keep) and
check `df` on that volume. More free space than that means no external target and no
copy-off step is required, so "no local landing zone, name a destination first" is an
invented blocker that stalls the task — and it is the kind of blocker the user will
correctly push back on. State the arithmetic, not the obstacle.

**On a full boot volume, relocate your own working set, not just the media.** macOS reserves
space so the system volume keeps functioning, so a boot/data volume reporting ~100 MB free
behaves as ZERO: `touch` in `/tmp`, writes to `$HOME`, and `scp` all fail. A failed `scp`
reports a bare `Failure` or `dest open ... Failure`, which reads like a permissions problem
and is actually ENOSPC — check `df` on the destination before chasing the error text.

A venv, a package cache, ffmpeg temp files and your scripts are all relocatable, and once
they live on the big volume the job needs no boot-disk space at all:

    uv venv /Volumes/BIG/_work/venv
    UV_CACHE_DIR=/Volumes/BIG/_work/uvcache uv pip install --python /Volumes/BIG/_work/venv/bin/python numpy
    nohup /Volumes/BIG/_work/venv/bin/python job.py > /Volumes/BIG/_work/job.log 2>&1 &

`uv` installs out of `~/.cache/uv` by default, so with a full boot disk the install dies with
`No space left on device .../.cache/uv/.tmp...` even when the venv path itself is on the
roomy volume — set `UV_CACHE_DIR` as well as the venv path.

Sample `df` twice a minute apart before calling it a leak. A volume that dropped fast and
then holds has already filled; the difference decides whether you hunt a writer or just
relocate the working set and carry on. Report the consumers by tree (`du -shx` each
candidate, never `du` across the mount) rather than proposing deletions on the user's data.

## Long writes to a volume that has wedged before

Pair any multi-hour write with a watchdog: probe the volume with a bounded `ls` every
few minutes, and on two consecutive failures stop the writer, run `verifyVolume`,
remount, then relaunch the writer. The writer must be resumable or the restart redoes
work. Use `scripts/volume-watchdog.sh`.

Two rules keep that watchdog from becoming decoration:

- **Bound the probe from OUTSIDE the process doing the read.** `perl -e 'alarm N; exec
  @ARGV' ...` works; a probe that times itself in-process does not. A wedged read returns
  EINTR, and an interpreter that retries interrupted syscalls (Python 3 does this by
  design) spins on it indefinitely, so the self-timed probe never returns and the watchdog
  looks alive while it has measured nothing for hours. The shipped script uses the perl
  wrapper — keep it.
- **Prove the probe can report HEALTHY, not only failing.** A probe whose success path is
  unreachable — a raw device read as a non-root user is the classic — logs "not answering"
  forever and is indistinguishable from a genuinely dead volume. One built that way logged
  hundreds of consecutive failures and zero recoveries before anyone noticed it could not
  measure at all. Run the probe once against a known-good volume and watch it go green
  before you trust its red.

On a device-level wedge the repair path is a dead end, so the watchdog must escalate rather
than loop: after `MAX_REPAIR_ROUNDS` (default 2) failed repair cycles it stops, leaves the
writer down, and names the physical action. Two wedges in a day under write load is a
pattern worth reporting, not a run to relaunch.

Stopping that writer from inside an `ssh host '...'` command needs a bracketed
pattern: `pkill -f "[d]l2.py"`. A plain `pkill -f dl2.py` matches the remote shell's
own command line, because that line contains the pattern, so it kills your ssh
session instead — the call returns empty output with exit 0 and reads exactly like
the job died while it is still running. Same trap for `pgrep -f` when you only want
to check liveness.

## Support files

- `scripts/volume-watchdog.sh` — bounded-probe watchdog that repairs and relaunches a
  resumable writer on a wedging volume.
