# Verifying an unattended batch: "is it done?"

Run this battery before answering any progress question and before calling a library finished.
Everything here is read-only; it never touches the masters or the outputs.

## 0. Rule zero

Do not answer from a status report you were handed, and do not answer from the run's own
completion claim. Read the artifacts. A snapshot's numbers are a fingerprint, not a state:
match the launch free-space probe line, the queue size, and the notify-log entry count against
the supervisor log to date it, then report the run's FINAL summary and say how old the snapshot
was.

## 1. Liveness

    ssh <host> 'ps aux | grep -iE "ffmpeg|driver|<chain>\.sh" | grep -v grep'
    ssh <host> 'tail -3 <lane>/chain<N>.log'

No encoder plus a terminal `chain<N> done` line = finished. No encoder and no terminal line =
killed; go to the driver log tail and the results row count and reconstruct where it stopped.
Never `pkill -f <driver>.py` to tidy up — that orphans the live encoder (see SKILL.md).

## 2. What the run itself concluded

    ssh <host> 'tail -3 <lane>/chain<N>.log; cat <lane>/STATUS<N>.txt'

Gives rc, attempted count, per-status tally, snap statistics. This is the run's claim about
itself — treat as unverified until steps 3-5 pass.

## 3. Per-record integrity

One pass over the results JSONL. Print lists, not booleans:

    rows = [json.loads(l) for l in open(results) if l.strip()]
    missing = [r["dst"] for r in rows if not os.path.exists(r["dst"])]
    bad     = [(r["rel"], r["src_dur"], r["intro_end_s"], r["out_dur"]) for r in rows
               if abs((r["src_dur"] - r["intro_end_s"]) - r["out_dur"]) > max(1.0, 0.01*r["src_dur"])]
    print(len(rows), len({r["path"] for r in rows}), len({r["dst"] for r in rows}))
    print(collections.Counter(r["status"] for r in rows).most_common())

Tolerance is ~1 s or 1 % of source duration, whichever is larger: a mismatch means a truncated or
wrong-tail output, and a stream count below 2 means a silent audio drop.

## 4. Masters untouched

    newest_master_write = max(os.path.getmtime(p) for p in walk(master_tree) if p.endswith(".mp4"))

Anything above the run's start time was opened for write. Counts prove nothing here (see the
mtime pitfall in SKILL.md).

## 5. Whole-tree reconciliation — the only completeness proof

    masters = {os.path.relpath(p, M) for p in walk(M) if p.endswith('.mp4') and '/_cache' not in p}
    outs    = {os.path.relpath(p, O) for p in walk(O) if p.endswith('.mp4') and '/_cache' not in p}
    print(len(masters), len(outs), sorted(masters - outs), sorted(outs - masters))

The `masters - outs` list is the deliverable of this step: files with no output at all. A queue
built from re-cut candidates will not contain them, so a green per-row tally can coexist with a
library that is missing whole families.

## 5b. Outputs that were NEVER CUT — the duration-identity sweep

The relpath diff in step 5 proves an output EXISTS. It cannot see an output that is a copy, or one
written by an earlier pass on a rule that has since been superseded. Durations can, with no detector
and no decode:

    def dur(p):                        # metadata only: milliseconds per file
        r = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", p], capture_output=True, text=True)
        return float(r.stdout.strip() or 0)

    for rel in sorted(masters):
        d_s, d_o = dur(M + "/" + rel), dur(O + "/" + rel)
        json.dump({"rel": rel, "src": d_s, "out": d_o, "never_cut": abs(d_s - d_o) <= 0.5,
                   "delta": round(d_s - d_o, 3)}, fh)
        fh.write("\n"); fh.flush()     # flush per row: the sweep must be observable

`abs(src - out) <= 0.5 s` is the test, and it is the fastest honest answer to "not all the videos are
edited": it is blind to branding, so it catches every variant, every family the detector never
queued, and every output written before the current rule. Report `never_cut` as a THIRD class beside
written and missing, because a results file reporting every row OK is fully consistent with a master
whose output still carries the intro. Cut the offenders from the masters and re-run until the list is
empty — this set shrinks as a by-product, so never treat a non-empty one as a to-do for later.

## 5c. Batch verification is a RE-RUN, not a re-read

Verifying a finished batch means re-running the INDEPENDENT checker over every row of the results
file and keeping its own JSONL — not reading the writer's `status` field back:

    for r in [json.loads(l) for l in open(results) if l.strip()]:
        v = check(r)   # PCM md5 of the output head against the master at the cut point, duration vs
                       # (src - cut), moov atom at head (faststart), head-frame MAD vs the master
        json.dump({"rel": r["rel"], **v}, out_fh); out_fh.write("\n"); out_fh.flush()

Two mechanics matter. Chain it behind the encoder — wait on the driver PID, do not start it beside a
live encode on the same volume — and give it its own file so a partial verify is still evidence. A
batch is verified when every row carries a verdict from a checker that does not share the writer's
code path, not when the writer says OK.

## 6. Trace an excluded row back to its verdict

    ssh <host> 'cd <lane> && grep -l "<distinctive filename stem>" *.jsonl'

Detection artifacts answer "why was it skipped": read its `verdict` and `note` fields. Verdicts of
the `no_mark_found` / `no_boundary` family are claims by a detector with ONE template shape, so
they are the first rows to frame-check — never the rows to accept.

## 7. Frame-check by pulling frames to the controller

Extract on the host, view on the workstation; do not ask the remote box for an opinion about its
own output.

    FF=/opt/homebrew/bin/ffmpeg            # non-interactive ssh has no login PATH: use the
    for t in 1 3 7; do                     # absolute binary the driver scripts themselves use
      $FF -v error -y -ss $t -i "$f" -frames:v 1 -vf scale=640:-1 f$t.png
    done
    scp <host>:<lane>/spot/*.png /tmp/check/ && <view them>

Read the result as a classification, not a yes/no: identical frames at 1/3/7 s is a held shot or
long card; a series that changes is a dissolve or live footage. Branding that is text over the
picture (corner lockup, script watermark) is overlay territory — clean plate or inpaint, see
`references/overlay-removal.md` — not a cut, and it will never be found by a plate-shaped detector.

## 8. Space, on both disks

    df -h /            # boot disk: scratch, TMPDIR, caches — the one that fills silently
    df -h <media vol>

Compare against the run's own launch probe line to see how much the batch actually parked and
where. A healthy destination volume with a boot disk at a few GB is not a healthy run.

## 9. Reporting shape

1. Run state first: finished/killed, rc, attempted, status tally, when the last write landed.
2. What YOU verified, listed as checks performed (mtime, duration, tree diff, frames looked at).
3. Corrections to any snapshot you were handed, with the corrected figures and the real rate
   (files per hour between first and last output mtime).
4. Open items with counts, each labelled as measured or estimated, and give the two defect classes
   SEPARATELY — a master with no output (nothing was attempted) and a master whose output was never
   actually trimmed (something was attempted, wrongly or not at all) have different fixes. Never
   close on "done" while either set is non-empty.
