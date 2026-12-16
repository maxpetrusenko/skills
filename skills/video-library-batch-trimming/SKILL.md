---
name: video-library-batch-trimming
description: Trim a video library to a detected boundary in batch.
---

# Batch video library trimming

Class of task: a directory tree holding many videos, each with a leading section to remove
and a real content start you want to cut to exactly — branded intro, logo stings, slates,
dead air. Output is one trimmed file per input, at scale, unattended.

This is NOT per-subject segmentation (see `video-segment-editing`). There the cut points
come from watching one source; here they come from a detector run over hundreds of files,
so the detector is the thing that has to be right and the batch mechanics are what keep a
wrong detector from destroying anything.

## Settle what "the intro" IS before measuring anything

The target block is a DECISION, not a measurement, and it differs per library — so fix it before
the first cut and check every later rule against it. A file the user trimmed by hand outranks any
rule the batch derived: treat it as the spec, and check an output's mtime before re-cutting a file
they named (a write in the last hour is probably their own edit). On this library the settled rule
is **the branded CARD block goes — black leader, safety/legal slate, logo card, photo title card
— while an episode-title lockup sitting over live lesson footage STAYS**. Cutting at the first
live frame and cutting past the last card therefore differ by seconds and are both defensible
answers to different questions: choose one deliberately, and state in the report which side the
batch landed on so the choice can be reversed from the masters.

## Order of work

1. **Decide copy vs re-encode first — it sets the entire design.** `-ss N -c copy` snaps
   DOWN to the previous keyframe, so effective cut points are the keyframe grid and nothing
   between: the cut can leave seconds of the thing you are removing, or eat seconds of
   content. Measure the grid, then choose:

       ffprobe -v error -read_intervals "%+21" -select_streams v:0 \
         -show_entries frame=key_frame,pts_time -of csv=p=0 <file>

   `-read_intervals` is mandatory. Without it ffprobe walks frames to EOF, and one such
   probe across a library takes hours instead of a second. Keep the `key_frame==1` rows and
   diff their `pts_time`: a constant delta is the grid. If the wanted cut cannot land on the
   grid, the cut must be re-encoded. Some files carry their first keyframe at a small
   non-zero offset (e.g. 0.064 s), so the grid is `first_keyframe + n*delta` — an apparent
   outlier in the FIRST interval is that offset, not a broken GOP, and it is worth saying so
   rather than re-deriving the whole plan.

2. **Get timestamps from the decoder, not from arithmetic.** Frame index divided by average
   frame rate drifts across a scan window (a 0.01 fps mismatch is roughly 4 frames over
   14 s) and will not land on the frame you chose. Put `showinfo` in the filter chain and
   parse `pts_time` off stderr — one ffmpeg process streams raw frames on stdout for
   analysis and PTS on stderr for the timeline, no second pass.

3. **Detect per frame, not at sampled instants.** A handful of sample timepoints cannot
   tell "content started at 2.2 s" from "the card is still up at 7 s", and a rule keyed on one
   of them flips whole classes of file on a small threshold nudge. Score EVERY frame against a
   reference set of the thing being removed. Working recipe and thresholds:
   `references/boundary-detection.md`.
   **Prefer measuring the mark itself to thresholding a proxy for it.** A score built from how
   UNLIKE a reference set each frame is has no resolution where the decision is actually made: a
   frame still carrying the fading wordmark scored 11.59 and a frame 0.75 s later, with nothing
   visible on screen, scored 11.97 — a 0.4-unit gap, so every threshold on that signal is wrong
   in one direction or the other, and no row-level feature separates the ghost rows from the
   clean ones. Measure the mark's own OPACITY instead (project each frame onto a layer built from
   the mark's own opaque frames; the series falls monotonically to zero) and cut where it reaches
   zero and stays there. Same reference file, section "Measuring the mark's own opacity".

4. **Validate against files whose answer you already know, and check the DIRECTION of the
   error — the two directions are not symmetrical.** Include files where the boundary was
   measured by hand and files that legitimately have nothing to remove. The boundary is where
   the OUTPUT STARTS, so state the sign of every error: `predicted - truth` NEGATIVE is an
   early cut, which keeps a moment of the intro (cosmetic, and fixable later from the master);
   POSITIVE is a late cut, which removes content that only the master still has and is not
   recoverable in the output. Never report a validated set without the sign.
   **Which direction is safe is set by what sits AT the boundary, not by a blanket rule.**
   Against a full-screen card, cutting early keeps a moment of card — cosmetic, and fixable
   later from the master — so aim early. Against a mark that FADES OUT over live footage,
   cutting early leaves the mark visible on top of the picture, which is the defect that sends
   the file straight back, so there you land just past the last visible trace and accept losing
   up to ~1 s of content. Establish which of the two you are looking at before choosing a side,
   and state in the report which side the batch landed on and what the residual is. Also re-establish the truth yourself before trusting it: a file labelled
   "NO_INTRO (expected)" by an earlier pass turned out to carry a six-second branded block,
   so the mistake was enshrined in the validation set as a passing case. If any known-clean
   file gets a cut, the rule is not ready — fix the rule, not the test set.
   **Stratify the set, and pick controls from the bands either side of any threshold you
   trust.** Six hand-picked files, all drawn from the same well-behaved family, passed every
   check while a third of the library was being cut wrong — the failures lived in the tail of
   the boundary distribution, which the picked files did not represent. Build the sample from
   the detector's OWN output, not from the files that first looked suspicious: the extremes of
   the distribution, files on both sides of every boundary you are tempted to hard-code, and
   the cases the rule finds most comfortable. A short audit aimed at the tail is worth more
   than a larger hand-picked set.

5. **Run into a NEW tree; never in place.** Masters stay. Budget roughly 2x the library and
   check `df` on the destination; if that volume holds the input, it IS the destination.

6. **Encode sequentially.** Parallel ffmpeg was measured SLOWER than a single stream on a
   spinning external disk — the bottleneck is write bandwidth, not CPU. Time one real file,
   then extrapolate the ETA before committing to the batch.
   **An ETA from the first file, or from the first hour, is optimistic — quote a range, and
   re-derive it mid-run from elapsed time over COMPLETED files.** Throughput falls as the queue
   advances (longer files surface later, the destination fills), so a rate measured over the
   first few percent of the queue can overstate it by a third or more and place the finish hours
   early. The real number is only available after the fact: files written divided by the wall
   time between the FIRST and the LAST output mtime, not the run's nominal length or its own
   projection.

7. **Verify each output as it is written, and append one JSONL record per file.** Compare
   output duration against `src_duration - cut` within a tolerance, and require both a video
   and an audio stream. JSONL means a crash costs one file instead of the batch, and leaves a
   per-file audit trail. Chain detection into the trim with a small supervisor script so the
   run proceeds unattended and writes a final summary. A duration comparison proves the file
   is intact, NOT that the right thing was cut; add the two independent checks that do — hash
   the first seconds of output audio against the master at the cut point (identical PCM proves
   a sample-accurate cut and streams in sync), and look at a contact sheet of the output's
   head. Everything the trimmer itself reports shares the detector's blind spot.

8. **Give the unattended run a stop-on-wedge guard.** A multi-hour batch holds a write lock
   on a volume that can drop out mid-run; with no guard, writes either keep going into a
   device that has stopped answering or die silently, and nothing in the run tells you which.
   The guard must probe with a REAL data read — cached metadata (`df`, `stat`, `diskutil
   info`) reports a mounted, healthy, correctly-sized volume while every read fails — and the
   read must be bounded by an EXTERNAL kill (`perl -e 'alarm 45; exec @ARGV' <probe>`). An
   in-process alarm never fires on a wedged volume: the read returns EINTR forever and
   interpreter-level retry loops spin on it indefinitely, so the probe hangs instead of
   timing out. On a wedge the guard STOPS the writer and logs loudly; it never attempts
   repair. Probe, watchdog and guard design: skill `maxiclaw-external-volume-access`.
   **Validate the probe both ways before trusting it, and audit the monitor's own history for
   successes.** A probe that can never succeed reads as a permanent outage: a watchdog testing
   the device with a raw block read answered "denied" every time (`/dev/rdisk*` is
   `root:operator`, so a normal user can never read it, on ANY disk) and so logged nothing but
   "still wedged" for a day while the volume was fine. A monitor log with failures and zero
   successes ever is evidence about the probe, not about the thing it watches — exercise the
   success path once before believing either state.

9. **Land ONE file and let the person who asked verify it by name before any batch runs.**
   Report the exact path and filename, wait for their confirmation, then scale. The same gate
   applies every time the boundary method changes mid-run: kill the in-flight batch rather
   than writing hundreds of files on a method that is about to be superseded, and re-pilot.
   One named file the user has opened is worth more than any volume of internal validation,
   and it is the default this user asks for.
   **A batch that gates itself after N files must run its RISKIEST rows first, with a control.**
   Pausing after five files proves nothing if those five are the ones the method is already sure
   about; order the queue so the front is the classes nobody has frame-checked yet — the rows
   whose boundary was bounded rather than measured, the late outliers, the weak-contrast rows —,
   plus one ordinary row as a control, and hold everything else behind an explicit release file.
   The gate then tests the method's edges while redirecting it is still cheap, and releasing is a
   one-file decision instead of a re-run.
   Push that confirmation to where the user actually is: a phone message with the paths, sent by
   the machine doing the work, not only a line in a terminal they may have walked away from.

10. **Place the cut in a pause, not in the middle of a word.** The visual boundary is an
   arbitrary instant with respect to speech, so a cut placed there clips the first syllable of
   the lesson and sounds broken the moment anyone plays it. Once the boundary is decided and
   before the batch runs, read the audio either side of it and move the cut to the start of the
   nearest pause. Move FORWARD only — backward can re-enter the branded block and reinstate the
   mark — and cap how much leading silence you keep. Full recipe, thresholds and the no-audio
   fallbacks: `references/audio-cut-placement.md`. This is a standing user requirement, not a
   nicety: a cut that costs a word or two of greeting is acceptable, one that costs seconds of
   lesson is not.

11. **Run the batch detached, and hand the long or exploratory legs to agents.** A multi-hour
   encode belongs in a `nohup` process on the host that owns the media, with the local call only
   launching it and reading status — never one blocking tool call, and never the main context
   idling on it. This user asks for that explicitly, to keep the main session free for
   conversation: one agent owns the write tree, a separate one does read-only investigation, and
   they must not both hit the same volume at once.
   **Assume the agent is killed at its wall clock, and build for that.** A lane given a multi-hour
   job should spend its life BUILDING and LAUNCHING a detached supervisor, then reporting — the
   supervisor has to carry the guard, the gate, the notifications and a status file itself,
   because the agent will not be alive when the interesting events happen. Its notifications must
   be calls inside the supervisor loop, never the agent's own turns. When a lane does time out, do
   not re-dispatch the same brief by reflex: read the tail of its transcript to see where it
   stopped, then look for its artifacts on disk (the supervisor script, its list, its logs, any
   process still running) — the work is usually further along than the empty summary suggests, and
   re-running it duplicates a job that is already writing to the same volume.

12. **Reconcile the MASTER tree against the OUTPUT tree by relative path, and account for every
   master, as the last step.** Walk both trees, compare `os.path.relpath` sets (skipping scratch
   and cache dirs), and require each master to land in one of three buckets: written by this run,
   deliberately kept from an earlier pass, or excluded with a stated reason. A queue built from
   re-cut candidates is complete by its own definition while the library is not: a results file
   reporting every queued file OK is fully consistent with masters that have no output at all and
   were never queued. Row count and per-row status answer "did what I ran succeed", never "is the
   library done".
   **A master can have an output and still never have been trimmed — test that with DURATIONS, not
   relpaths.** The comparison above only proves an output EXISTS. A pass that copied a file, or wrote
   it before the current boundary rule existed, leaves an output whose duration matches its master's to
   within a frame, and no relpath set can see it. `abs(out_dur - src_dur) <= 0.5 s` is the whole test:
   detector-free, one ffprobe per file, and it catches every branding variant at once because it never
   asks what the branding LOOKS like. Report it as its own class beside `masters - outs` — "the run
   reported OK" and "the file was trimmed" are different claims. Expect the user to find these before
   you do: they browse the output tree by eye, so run this sweep proactively rather than waiting to be
   told "not all videos are edited". A file the user names is a SPECIMEN of a class, not the job —
   scan the library for the class, cut the offenders from the masters, and re-run the sweep until it
   comes back empty. Fixing the one named file and reporting success is the failure mode.
   Recipe plus the rest of the post-run battery: `references/run-verification.md`.

## Pitfalls

- **Cut where the card has FINISHED leaving, not where it starts to leave.** The first frame whose
  picture has changed is the START of the dissolve: on one file the card ran to 13.56 s and the
  picture only settled at ~14.6 s, so a rule keyed on "the card stopped being static" wrote a ~1 s
  ghost of the title over the lesson — and a 15-file follow-up run plus a 686-file batch were both
  cut on that rule. Measure the card's own layer against the frames: `D(t) = mean|frame(t) - card|`
  rises from ~0 to the settled live level, and the boundary is the first frame where
  `D >= 0.95 * settled_level` holds for ~0.25 s (that is residual mark opacity <= 5%). Build the
  card layer from the tail of the frozen run, and let the frozen run START up to ~2 s in: a card
  that opens with a fade from black measures steps of 3-5 in its first 0.6 s, and a scan that
  demands frozen-at-frame-one reports NO_CARD for that whole class.
- **Estimate the settled level as the MAX of two medians — right after the transition, and at the
  end of the decode window.** Sampling only the window end can land BELOW the level the picture
  settles at immediately after the cut, and a threshold anchored there refuses to fire for a second
  or more: a hard cut at 30.5 s (card gone inside 0.4 s) was reported as 32.4 s, i.e. 1.7 s of
  lesson eaten. Sampling only just-after-transition has the mirror failure on a slow dissolve.
- **A frozen first shot followed by a scene change is not an intro.** Two of nineteen files in a
  re-cut queue measured "TRIM" on nothing: one opened on an interview shot (a man on a stool with
  burned-in subtitles) and one on a wide studio shot of two presenters; in both, the "transition"
  was an ordinary cut between shots 2-4 s in, and cutting there deletes real content. Require frame
  evidence of a brand plate or title text before a file enters the cut queue, and send anything that
  fails that test to a human — no step/level rule can tell a title card from a static lesson shot.
- **A burned-in corner wordmark that runs the whole lesson is not a trim.** One library carries a
  "Shibari Study" mark bottom-right over the letterbox bar at 30 min and at 60 min, in the masters
  AND in the outputs. No cut removes it; every file that "passes" still carries it. Look at one
  frame from deep inside a lesson before calling a library clean, keep that finding separate from
  the intro work, and note that a mark sitting on a solid black bar can be covered by a drawbox or
  crop pass instead of inpainting.
- **One template is not "the branding" — expect asset VARIANTS.** A matcher keyed on a single
  branded asset (fingerprint + template) reports CLEAN for every file wearing a sibling variant,
  and those files never reach a human. A plain logo card and a card carrying the safety-slate text
  are different assets with unrelated fingerprints (measured 44.9/18.6 luma/chroma against
  34.4/20.3), and a whole family of outputs walked past the matcher while the run reported its
  usual success counts. Enumerate variants by frame-checking the files the matcher EXCLUDED, and
  carry one template per variant. A successful run never tells you which variant it missed.
- **Never seed a reference frame or fingerprint from an OUTPUT file.** Outputs are the thing being
  rewritten: a re-cut changes the frame you sampled, so the next template build keys on live
  footage instead of the card — a rebuild from a just-re-cut output returned gray 13.3 where the
  asset measures 44.9, and then "found" 44 frames of ordinary footage. Seed from masters only, and
  re-measure a new fingerprint against the probe value before trusting a scan built on it.
- **Calibrate the "followed by live footage" bar just above the card's own level, not at a round
  number.** Cards measure frame-to-frame steps of 0.01-0.06; a bright studio lesson measures
  0.2-1.2, so a bar of 0.5 sits INSIDE the legitimate range, rejects genuine live starts, and makes
  the walker return REVIEW on whole families whose heads are perfectly ordinary. Measure both
  populations on the library and place the bar in the gap (~0.12 here). Too low and a static lesson
  shot reads as a card; too high and real cut points vanish into REVIEW.
- **Build the candidate list from the run RECORDS before building another detector.** Diff the
  per-pass results files to find every master no correct-method pass ever touched — complete by
  construction, zero decode cost. A new detector's hit list is a guess about coverage; the absence
  of a row in a results file is not.
- **Validate any cheap ranking metric against labelled files before acting on its counts.** A head
  audit built from "frozen run length" plus "head edge energy" flagged 94% of a library as suspect,
  because both thresholds sat inside the natural variation of legitimate lesson heads. A metric that
  cannot separate files already known bad from files already known clean is not a detector — at
  best a ranking to eyeball, and its totals must never be reported as findings.
- **A verification helper that hardcodes a resolution turns a good cut into a FAIL.** A frame
  comparison that reshapes the raw decode to 1920x1080 returns nothing for a 720p or cropped source
  and reports "first frame does not match" on a correct file. Read width/height from the file
  (ffprobe) before reshaping, so the check can only fail for a real reason.

- **A failed measurement must never score as a positive detection.** A frame grab that errors
  and returns a sentinel like `-1.0` compares as "below threshold" and drives the DESTRUCTIVE
  branch. Make "could not measure" a distinct third state that resolves to REVIEW and never
  to trim.
- **Require a contiguous leading run, not a count of matches.** Dark, bright or low-contrast
  content matches a card/logo template from time to time. A rule asking "were there N matches
  before content started" trims files with scattered false positives; a rule asking "was
  there an unbroken run at the very start of at least ~0.2 s" does not. This single change
  removed every false trim in validation.
- **Keep a REVIEW verdict and actually honour it.** Files the detector cannot call go to a
  human-readable list with a reason and are skipped. A binary trim/skip rule silently guesses
  on exactly the hard cases, which is where destructive errors live.
- **Reproduce reported class counts from the artifact before acting on them.** A summary can
  come from a different threshold sweep than the file it claims to describe, so a headline
  distribution may not be reproducible from the data shipped alongside it. Measure it. The
  sharpest form: a status report written while a run is still in flight quotes the PREVIOUS
  sweep's distribution, because the new artifact is only part-written. Compare the detection
  file's row count against the library's file count as of the moment the report was written
  (the supervisor log records both, e.g. "waiting for detection: 117 rows"); fewer rows than
  files means no distribution for the new sweep can exist yet, whatever the report says.
- **Leave a gap between the "reference" band and the "content" band.** Reference frames score
  low and real content scores high, but content whose palette sits near a template lands
  between; pinning the content bar just above the reference bar makes crossfades and
  low-contrast footage read as content too early, and moves files into trim. This is a
  threshold that needs a deliberate margin, and it is the first thing to re-check when a
  large REVIEW set appears.
- **Bound the detector's decode.** Detection decodes every file in the library; cap each one
  and analyse at a small resolution (`scale=160:90,format=gray`). Full resolution on the
  first pass is the difference between minutes and days.
- **Filenames containing `'` and `&` break shell loops.** A `find | while read` pipeline
  mangles them and silently skips files, so the count you trim disagrees with the count you
  detected. Walk the tree in Python and pass absolute paths.
- **Do not promise an exact cut time before measuring.** The honest output is the measured
  boundary per file plus the residual transition, not a single number for the whole library.
- **Date a dead run from its artifacts, because the destination may be dark when you ask.**
  A run can end because the destination volume stopped answering, and then every `cat` hangs
  — but `stat` still answers from the kernel's cached catalog entry for paths it has already
  seen. Size and mtime of the results JSONL, the run log, the summary and the output
  directory are enough to say when the last write landed, whether the supervisor reached its
  final step (a written summary file), and roughly how many files got through (results-file
  bytes against a per-record byte size — label that an estimate, not a measurement).
- **A progress report handed to you describes the run's first hour, not its state now — answer
  from the run's own artifacts, never by paraphrasing the snapshot.** Before replying, tail the
  supervisor log for its last line, `wc -l` the results file, check that file's mtime, and list
  any process still alive. A detached run that finished at 06:00 is routinely handed back as
  "44 of 681, ETA 02:30" fourteen hours later. Date an undated snapshot by its own fingerprints
  against the supervisor log, which records all of them: the launch free-space probe line (a
  snapshot quoting "internal 20.2GB free, 4TB 961GB" matched the log's `space [start]: internal
  20216MB free, 4TB volume 962012MB free`), the queue size, and the entries in the notify log
  (launch, gate, first-N milestone). When they match, the snapshot is that moment — and the run's
  FINAL summary, not the snapshot's projection, is what you report.
- **Verify "masters untouched" by mtime, not by count.** A count only proves the files are
  still present, and an in-place rewrite preserves the count. Compare master mtimes (and
  durations) against the copies; a master whose mtime moved was opened for write.

- **A reference set that misses the FIRST card of the block is worse than an empty one.** The
  leading-run rule cannot start if frame 0 is not a reference frame, so a block that OPENS with
  a full-screen text/disclaimer card the set does not contain scores as content, no run ever
  begins, and the file is written off as NO_INTRO and skipped — silently, without reaching the
  REVIEW list a human reads. Require positive evidence for NO_INTRO: no reference-range frame
  ANYWHERE in the scan window (the per-frame profile the detector already records is enough),
  otherwise REVIEW. Coverage, not the leading-run rule, is what makes NO_INTRO trustworthy.
- **"No mark found" is a claim about the detector's PLATE shape, not about branding.** A rule
  keyed on a compact centred low-lit-fraction run (a wordmark card) returns `no_mark_found` for
  files whose branding is text over the picture — a title lockup in a corner, a script-font
  watermark lower right — so those files are written off, never reach the REVIEW list a human
  reads, and surface later as masters with no output at all. Frame-check the first seconds of
  every excluded file before declaring the library done, and expect that family to need overlay
  removal (`references/overlay-removal.md`) rather than a trim.
- **A card that animates or fades stops matching the templates.** Mid-animation frames drift
  away from every static reference frame, so the score climbs past the content bar while the
  card is still fully on screen and the cut lands early, leaving a moving logo over the
  picture for a second or more. Raising the sustained-run requirement does NOT fix it — measured
  flat from 0.5 s to 2.5 s, because the deviation is stable rather than transient. Add frames
  sampled across the card window (roughly 2.5-6 s, ~0.5 s steps) of the affected files to the
  reference set, then re-validate: a bigger set is not automatically better, and de-duplicating
  away those animation samples brought the failures straight back.
- **Fix the file the user is actually looking at, and say its name back to them.** Near-miss
  names and sibling project trees both send you to the wrong artifact — one report of a still-
  present intro named a file one letter away from the real one, and pointed at a different
  library than the one being verified, on a different host. Search the tree for the name, stat
  it, print the absolute path, and confirm before changing anything.
- **Cut only what cannot be replaced.** A full-screen card has to go. A fixed-position overlay
  sitting on live footage can instead be replaced from a clean plate, which keeps the seconds a
  cut would throw away — so when most of the intro block is an overlay on the picture, cutting
  the whole block is the wrong default. See `references/overlay-removal.md`.
- **Write faststart if the output goes anywhere but a local player.** Sources and re-encoded
  outputs alike sat with the moov atom after mdat and nothing in the batch added it: the files
  are valid, decode clean, and still stall or fail to preview or ingest in a browser or on a
  course platform. `-movflags +faststart` is a stream-copy rewrite, no re-encode.

- **Never derive the content bar from a MAX over a lookahead window.** The fade rule here
  took `bar = PLATEAU_FRAC * max(score[onset : onset+4s])`. One transient spike in that window —
  a motion blur, a bright frame, someone leaning in — sets the bar above the level the content
  actually settles at, so the walk keeps going past the real transition and eats lesson. It hit
  300 of 926 files, including 20-27% of the bands that look perfectly healthy next to the median.
  Use a robust statistic of the settled level (median, or a 60-70th percentile of the window), or
  drop the walk entirely and track the thing that is actually disappearing — the mark's own region
  losing contrast — since the dissolve is short and measurable (~1.0-1.2 s).
- **A clump of boundaries at a round number is a detector artifact until frames prove
  otherwise.** 90 of 300 overshooting files landed in a single 0.8 s band, and eight files shared
  a byte-identical onset time. Real intros cluster because branding is standardised; artifacts
  cluster because the rule is. When a band holds a suspicious share of the library, sample frames
  inside it before accepting it.
- **A LATE boundary can be correct — frame-verify before "fixing" the tail.** Some files carry a
  THIRD branded element — a full-screen episode title card after the logo — and genuinely run to
  11.5 s; others have blocks ending at 8.0 s while their neighbours' end at 5.2 s. Blanket caps
  ("nothing past onset+1.5 s") silently reintroduce the mark on exactly those files. Frames decide,
  constants do not.
- **`pkill -f <driver>.py` orphans the encoder that is writing the output.** Killing the python
  driver leaves its ffmpeg child alive; the replacement pass then starts a second encoder on the
  SAME path and two writers can leave the moov atom or the file tail inconsistent. Kill the tree
  (`pkill -P <pid>`) or the child explicitly, and make the supervisor's stop and wedge paths do the
  same. After any such overlap, do not assume the file is fine: wait for the live encode, compare
  output duration against `src - cut`, run a full decode, and re-encode that one file alone if
  either check fails.
- **Keep every scratch path on the big volume, and floor the boot disk.** Detection and encoding
  scratch defaults to the boot disk, and on a machine already near full that fails mid-run as
  `/tmp` and `$HOME` writes returning ENOSPC while the batch itself keeps running and lying about
  progress. Export `TMPDIR` onto the media volume for every remote shell, keep results and logs
  there too, and have the supervisor refuse to start — and stop itself — below a free-space floor
  on both disks. This applies to agents you spawn as much as to the batch script.
  **A guard that only PRINTS free space is telemetry, not a guard.** One run logged "internal
  3505MB free" every 60 s for six hours and kept encoding; the 20 GB it had parked on the boot
  disk was found after the fact, not by the guard. Compare the probe value against the floor in
  the same breath and fire the stop path on it, set the floor well above what the batch needs,
  and treat a boot-disk number that has fallen steadily for hours as a failure the guard has
  already missed rather than as a healthy reading.
- **One heavy job per volume, and hand off with a flag file.** Two lanes on the same external disk
  is how it wedges. Sequence them explicitly: the second lane waits for a handshake file written
  by the first before it starts its heavy step, and writes one itself before it exits. The same handshake covers any READER that needs a stable tree — an uploader, an archiver, a checksum pass: it starts only after the writer's stop, because a bulk read of a file being rewritten mid-flight yields a wrong-size object or a failed transfer rather than an error a human notices (mechanism plus the self-correcting re-sync: `cloudflare-r2-private-delivery`).

- **The footprint must come from the mark that fades over the picture, not from the card.**
  Building the mark's mask from the frame at ~2.8 s picked up the full-screen SAFETY TEXT card, so
  the tracked series was the text card's disappearance (3.9 s) and the cut landed inside the logo
  fade that actually runs to ~5.3 s. Ask which element the mask holds before trusting its number:
  the safety card is bright text on black and ends in a hard cut, the fading mark is an overlay on
  live footage. Build the mask from the last card frame immediately before the content onset (the
  detection pass already reports that onset per file), and print both candidates' series so you can
  see which one persists longer.
- **A verification that reuses the detector's mask proves nothing.** The same wrong footprint that
  picked the cut also reported the finished output as clean while the wordmark was plainly on
  screen, because the mask was blind to it. Verify with something that CAN see the failure: look at
  the output's first frames, or measure the exact element being removed. Shared blind spots make a
  self-check worse than no check, because it manufactures confidence.
- **A boundary rule change can fix the tail and ruin the middle.** A rewrite that used a robust
  percentile of the lookahead instead of its maximum cut the overshoot population by 40% and moved
  the median 0.7 s earlier, yet a frame check found ghosts on 25% of a random sample - and on a file
  whose boundary matched its eye-measured truth to 0.002 s. Score every rule change on FRAMES at the
  boundary, on a random sample, not on the numbers it moves.
- **A "no mark found" verdict keyed on a wordmark footprint silently drops the files that open with
  a CARD instead.** A 681-file re-trim queue was built from a detector hunting a compact, centred,
  low-lit wordmark plate. Two `01-...Intro` files whose first 11 s run black leader -> a BRIGHT
  full-screen title card (cursive brand on a pink card) -> a dark full-screen safety-text card
  matched no plate, scored `no_mark_found`, and left the queue uncut - while the run still reported
  686/686 OK, zero failures. The batch was right about the files it ran and blind to two that needed
  it, and nothing in the run said so. Never close a file on an ABSENT detection when a frame can
  answer: any master with an EMPTY output is unreviewed by definition, so frame-check those first,
  and make "no mark" require positive proof of no card anywhere in the head. A bright card is not a
  low-lit plate, so the plate detector's own silence is not that proof.
- **Classify an untrimmed tail cheaply before touching it.** Two passes settle cut / overlay / clean
  for a couple of dozen files: (1) numeric - pull 2 fps `scale=48:27,format=gray` raw frames for the
  first ~20 s and print per-frame mean, std and abs-diff; black leader and static cards read as
  mean<18/std<12 and std<20, live footage as std>=20, and a diff>9 step marks the transition, which
  tells you whether a leading block exists at all; (2) eyes - `hstack` three files' 0.5/3.0/7.0 s
  frames into one 3x3 contact sheet and read three rows per vision call, which separates a full-screen
  card from a burned-in overlay (title lockup, watermark on live video) at three files per call.
  Eighteen of twenty-one files came back as overlay-on-live-footage, one as clean, two as a genuine
  uncut branded block - a distinction no detector verdict in the run had made.

- **A library-wide sweep that prints only a final summary is indistinguishable from a hung one.**
  A 1000-pair duration sweep that accumulates its results and writes them at the end ran for tens of
  minutes with an empty log, so progress and a stall looked identical from the outside. Emit one
  JSONL row per pair and flush it: `tail` then IS the progress bar, and a crash costs one row. Such a
  sweep is also a heavy READER on the same volume as the encoder — run it detached, chained behind the
  writer rather than in parallel with it, and read its partial file instead of making it a blocking
  call.

## Support files

- `references/boundary-detection.md` — per-frame boundary detector: scoring, thresholds, run
  logic, fade extension, reference-set coverage, and the validation harness.
- `references/audio-cut-placement.md` — moving a decided cut into a pause so no word is clipped.
- `references/overlay-removal.md` — deciding between cutting a branded block and replacing the
  mark with a clean plate or inpainting.
- `references/run-verification.md` — the post-run / "is it done?" battery for a detached batch:
  liveness, per-record integrity, whole-tree reconciliation, frame sampling of excluded rows,
  and dating a handed-over status snapshot.
- `references/bulk-trim-guardrails.md` — guard, space-floor and stop-path design for the
  unattended supervisor.
