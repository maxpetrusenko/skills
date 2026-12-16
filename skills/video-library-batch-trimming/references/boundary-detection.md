# Per-frame boundary detection for batch trimming

The detector that feeds `video-library-batch-trimming`. It finds, for each video, the exact
frame where a known repeating visual sequence (intro card, logo, slate) ends and sustained
content begins.

## Why frame matching beats scene detection here

The card-to-content boundary in these libraries is a CROSSFADE, not a hard cut, so scene-cut
detection is weak on it. Template matching against a reference frame set is direct and gives
a signal that is easy to threshold and easy to inspect.

## Scoring

Decode the first N seconds at native frame rate, downscaled and grey, straight to stdout:

    ffmpeg -nostdin -v info -i FILE -t 14 \
      -vf "scale=160:90,format=gray,showinfo" -f rawvideo -pix_fmt gray -

`showinfo` writes per-frame `n:` and `pts_time:` to stderr while the frames go to stdout, so
a single pass yields both the pixels and an exact frame→timestamp map. Use the map for the
cut; do not divide the frame index by the average frame rate.

Score each frame as the minimum mean-absolute-difference against every reference frame:

    frames  (N, 14400) uint8     -> int16
    refs    (R, 14400) uint8     -> int16
    diff = |frames[:, None, :] - refs[None, :, :]|     # (N, R, 14400)
    minmad = diff.mean(axis=2).min(axis=1)             # (N,)

Do it in chunks of ~64 frames. The full product at once is hundreds of MB; the chunked
version is tens of MB and the same speed. This needs numpy — with a pure-Python loop the
scoring dominates the runtime by orders of magnitude.

## Thresholds

Measure the two populations on real files before fixing anything:

- reference frames land in a tight low band (~0.0-2.7 in the measured library)
- real content lands high and wide (~10-150)
- a middle band (~3-9) exists and is common

Set the reference bar just above the measured reference band, and set the content bar with a
deliberate margin above it — NOT just above the reference bar. A content bar of 5.0 when
references top out at 2.7 works and is far more robust than one of 10.0, which sends every
file whose content sits in the middle band to REVIEW. Expect to discover that margin only by
running the detector and looking at the verdict histogram: a large REVIEW bucket whose reasons
are "no sustained content run found" means the content bar is too strict, not that the files
are strange.

**The content bar cannot be raised to "fix" a stubborn case.** Real content in some libraries
plateaus as low as ~10-12, only a little above the reference band, so pushing the bar up to
catch a partially-faded card instead sends whole groups of genuine content to REVIEW (measured:
bar 5 -> good call, bar 12 -> REVIEW, bar 20 -> two of four truth files lost). When a card and
the content behind it score alike, no single threshold separates them; that is a coverage
problem in the reference set, not a tuning problem.

## Run logic

1. `card[i] = minmad[i] < REF_BAR`, `content[i] = minmad[i] >= CONTENT_BAR`.
2. Find the onset: the first index starting a run of `content` lasting RUN_SECONDS (~0.5 s).
   Requiring persistence rejects isolated false-positive content frames.
3. Find the leading reference run: the first index in the first ~3 frames that is `card`
   (tolerating a black lead-in), then the contiguous run of `card` from there.
4. Decide:
   - onset missing -> REVIEW
   - leading run shorter than ~0.2 s -> NO_INTRO only if there is NO reference-range frame
     ANYWHERE in the scan window; otherwise REVIEW (scattered matches or an unlisted card
     variant, and must not be called "no intro")
   - onset later than ~12 s -> REVIEW (implausible)
   - otherwise TRIM at `pts_time[onset]`
5. **Then extend past a fade, because the onset is not the instant the mark is gone.** When the
   mark is composited over live footage and fades out, the blended frames drift away from every
   reference frame while the mark is still plainly visible, so the onset lands early and the
   output opens on a ghost. Keep the onset, then walk forward to where the frame has reached its
   own content level: estimate the plateau as the max score in the next ~4 s and accept the first
   index whose score holds at `PLATEAU_FRAC * plateau` (with `max(CONTENT_BAR, ...)` as a floor)
   for ~0.2 s. Adaptive per file, so a file with no fade is unaffected — its plateau is reached
   at the onset itself.

   Calibrate the fraction against eye-measured boundaries; it is not a taste setting. Swept
   0.5 / 0.7 / 0.85 / 1.0 on six files whose boundary was read off contact sheets: 1.0 overshoots
   badly (boundaries at 10.0 s and 11.7 s, and a truth file pushed to REVIEW), 0.5 still leaves a
   faint ghost on the file with the longest fade, 0.85 put every file within ~0.5 s of the eye
   value and all on the late side. Expect this to cost up to ~1 s of content on some files —
   that is the trade for no visible mark, and the reason the safe direction has to be decided per
   boundary type instead of assumed.

Step 3 is the whole trick for avoiding false trims. Counting reference matches anywhere in the
window lets a handful of dark or bright content frames trigger a cut; requiring an unbroken run
that STARTS at the beginning does not.

Step 3 is also where false NEGATIVES come from, and they are silent. If the block opens with a
card the reference set does not contain, `card[0]` is false, no leading run can begin, and the
old binary rule answers NO_INTRO — which skips the file without putting it in front of anyone.
The evidence is already in hand: the per-frame profile. A NO_INTRO file whose profile dips into
the reference band anywhere inside the scan window is not a no-intro file, and belongs in
REVIEW.

RUN_SECONDS is not a general safety dial. It helps only when the false content frames are
transient; when a card variant scores stably above the content bar for seconds, lengthening the
run requirement changes nothing at all (measured identical boundaries at 0.5, 1.0, 1.5, 2.0 and
2.5 s).

**A guard that compares a reduction to a threshold never fires.** `arr[j:j+n].all() >= bar`
reduces to a single boolean and then compares THAT to a number, so the condition is a constant
(`True >= 11.0` is `False`) and the refinement silently no-ops — the code reports the unrefined
value while looking like it applied the rule. Compare first, reduce second:
`(arr[j:j+n] >= bar).all()`. Symptom to watch for: every file in a sweep returns an identical
value at every parameter setting, which is a code fault, not a stable dataset.

## Measuring the mark's own opacity

The plateau walk above is the fallback. When what you are removing is a fixed-position mark that
fades out over live footage, measure ITS OWN opacity instead of scoring how unlike a card library
each frame is — the distance score has no resolution exactly where the decision is made (a frame
still carrying the wordmark scored 11.59; a clean frame 0.75 s later scored 11.97).

Per file, from the file's own frames, nothing hardcoded:

1. **Find the mark's run** — the LAST frame run in the head whose lit band is compact and
   vertically centred: band height under ~50% of frame height, band not touching the top or
   bottom edge, lit fraction (pixels above ~60 luma) at or under ~0.12. That structural test is
   what separates the small wordmark from the cards — measured here, the leading safety card
   spans ~73% of frame height and a full-screen episode title card ~87%, so both are rejected
   while the wordmark (~15% height, lit fraction 0.027) is the only run that qualifies. It is a
   shape test rather than a template match, so a title element that is itself a compact centred
   low-opacity band could still be chosen; the run-end invariant in step 4 bounds the damage to
   an early cut rather than a ghost.
2. **Build the layer** from the LAST ~15 frames of that run, where the mark is at full opacity:
   per pixel, the MEDIAN across those frames. Median, not mean — it discards whatever moved
   underneath.
3. **Project each head frame onto that layer** over the layer's own pixels; the projection
   coefficient is the mark's alpha in that frame. Normalise against measured endpoints (the
   opaque card = 1.0, a clean late frame = 0.0) and force the series monotone non-increasing, so
   a bright frame cannot make the mark look like it intensified.
4. **Boundary** = the last frame whose normalised alpha is still above ~0.03, plus a small margin
   (~0.25 s). Because alpha falls to zero and the composite inverts exactly at zero, that is the
   instant the mark is genuinely gone — not the instant a proxy signal crossed a bar.

Cost is the other half of the win: only the head (~10-15 s) is decoded, and small (640x360).
Measured 2.18 s per file mean and 1.55 s median across 1018 masters, so measure EVERY file
(~40 min for the whole library) instead of sampling 6 and hoping — against 6-11 hours for the
trim itself, and ~55x cheaper than a full-resolution decode for the same window.

Two residual limits, worth carrying per row rather than hiding:

- **Bounded, not measured.** When bright motion-blurred footage inside the mark box lifts the
  clean-tail baseline (alpha_tail 0.30-0.37 was measured), the alpha threshold loses sensitivity
  and the boundary degrades to the end of the provably-opaque run plus margin. Frames confirmed
  those cuts were still clean, but the dissolve LENGTH is only bounded there, so flag it per row
  (a `boundary_basis` field) and put those rows in the gate sample instead of treating them as
  measured.
- **"No mark found" is not "no intro".** Rows where the run finder finds nothing carry no
  boundary; skip them rather than guessing, then count them against the earlier detector's TRIM
  verdicts to size the coverage gap (measured here: 242 of 1018 with no boundary, against ~65
  that genuinely have no mark).

**Resolve disagreements with a tight crop, not by adjusting the measurement.** Agreement with a
listed truth is not the test: those truths are human "clean from about Xs" eyeballs with ~0.2 s
resolution, so a measurement 0.2-0.4 s away from one is inside the truth's own error bar. Where
they differed here, the frames decided it — a 2x crop of the mark box stacked in time showed the
wordmark FULL at 8.70 s and 8.80 s, faint at 8.90 s, gone by 9.00 s, which made the measurement's
9.21 correct and the listed 8.8 optimistic. Build the crop stack before touching the method.

## Validation harness

Before letting the detector near a batch:

- assemble a set that mixes files with hand-measured boundaries and files known to have
  nothing to remove, plus the cases an earlier rule got wrong
- print predicted boundary, ground truth and the signed delta (`predicted - truth`), so the
  error direction is visible: negative is an early cut and merely keeps some transition,
  positive eats content
- a mixed verdict set is the goal, not all-TRIM: NO_INTRO and REVIEW on the known-clean files
  is the detector working
- re-run the whole set after ANY threshold change, and only then expand to the library
- never validate a change with the detector that made it. Its own verdict on its own output
  only proves the output holds none of the reference set's frames — which is exactly the
  question a missing variant gets wrong. Ground truth comes from contact sheets (below).

Report both the verdict counts and the distribution of cut lengths (min / quartiles / max)
before starting the batch — the distribution is what reveals whether the rule is trimming
sanity (seconds) or something pathological.

## Ground truth from contact sheets

One ffmpeg call plus one look gives you the truth for a file, cheaply enough to sample tens of
them:

    ffmpeg -y -t 8 -i FILE -vf "fps=2,scale=240:135,tile=4x4" sheet.png

Read left-to-right, top-to-bottom, so tile `n` is second `n/2` at 2 fps — always state the
timeline in the prompt when asking about the sheet, or the answer comes back describing tiles
instead of seconds. `fps=1` over 6-8 s is enough to see a card block; `fps=2` over the window
around the boundary (pass `-ss` first) is what pins the second where the mark disappears. Make
the sheet for master and output and compare: the master says where the boundary IS, the output
says whether the last change actually fixed it.

Contact sheets are also the only practical way to calibrate a fade. A card that fades out over
live action stays visible to a human (and to the viewer) for up to a second after every numeric
signal has stopped separating it from the content, so "the frame stopped matching" and "the mark
is gone" are different instants — read the fade off the master at 2 fps and cut at the last
tile that still shows a trace, not at the threshold crossing.

## Building the reference set

The reference frames are the detector's whole world, so their coverage bounds accuracy:

- cover the WHOLE branded block, not its most distinctive frame. These blocks typically run
  full-screen card -> logo card -> crossfade into content, and a set built only from the logo
  card will classify every file whose block opens on the text card as having no intro at all
- build from seeds that deliberately span every visual variant observed
- de-duplicate as you add (`skip any frame within MAD ~3 of one already in the set`) — but not
  so aggressively that the samples covering an animated card collapse into one, which is the
  variant that needs several frames
- resolve seeds through the library index rather than by literal path — a rename pass will
  break hard-coded names
- grow the set from the files a better rule later pulls out of NO_INTRO and REVIEW. Those two
  buckets are the detector telling you which variant it is missing — but an absent variant is
  NOT automatically safe: it is safe when it lands in REVIEW, and destructive when it lands in
  NO_INTRO

## Locating a branded asset by fingerprint + template

When a library reuses a handful of card assets instead of varying every intro, match the ASSET
rather than modelling "branding".

1. **Seed one template per variant from a MASTER frame** where the card is fully on screen (~0.5-1 s
   inside the card window). Keep the luma image at 160x90 plus that frame's fingerprint: mean luma,
   mean chroma, fraction of pixels with chroma > 40, luma SD. Measured assets sit far apart — a
   plain logo card at 44.9 / 18.6 / 29.5% / 57.6, a slate-text card at 34.4 / 20.3 / 32.5% / 38.8
   — so the fingerprint is a real prefilter, not decoration.
2. **Scan: fingerprint first, correlation second.** Keep frames inside a tight fingerprint
   tolerance (~+-8 luma, +-6 chroma, +-5 points of saturated fraction, +-8 SD) and require
   normalised cross-correlation >= ~0.90 on luma against that variant's template. The fingerprint
   rejects ordinary footage cheaply; the correlation makes the call. One head decode (6 s for an
   output, 30-60 s for a master) answers the whole question per file.
   **Compute chroma over the CHANNEL axis.** On an `(n, H, W, 3)` array `A.max(axis=2) -
   A.min(axis=2)` reduces the WIDTH axis and returns nonsense — measured 114.7 for an asset whose
   chroma is 18.6 — which then matches nothing. Use `axis=3`. A template that matches zero files is
   usually this bug, not an absent asset.
3. **The output says WHAT is wrong; the master says WHERE to cut.** Scan outputs to find the files
   still wearing the card, then scan each master for its LAST matching frame and cut just past it
   (+~0.5 s), letting the audio-pause snap place the cut. That is the whole boundary rule for this
   class.

## Card-chain walker (multi-element heads)

Heads are usually a CHAIN — black leader -> safety slate -> logo card -> live lesson — and cutting
after the FIRST card lands inside the slate, which is exactly what the user sees as "still has the
intro". Walk the chain:

1. `S(t) = mean|frame(t) - frame(t-1)|` on 160x90 grey at native fps over 30-45 s.
2. Card runs = maximal runs with `S <= ~0.06` lasting >= ~0.3 s, tolerating a couple of noisy
   frames (`p90 <= 0.10`). The bar is tight because a card is FROZEN: measured cards sat at
   S 0.003-0.06, while a static interview shot — which a loose 0.5 bar happily calls a card — sat
   at 0.1-0.5. Let the first run start up to ~2 s in, so a card that opens with a fade from black is
   not missed.
3. Keep only runs followed by ~2 s of live activity (`median S > ~0.12`, calibrated per library),
   and take the LAST such run: that rejects the black leader (followed by the slate, still frozen)
   and the slate (followed by the logo card), and keeps the last card before the lesson.
4. For that card, project the following frames onto its own layer and take where `D` settles:
   `D(t) = mean|frame(t) - card|`, boundary = first frame where `D >= 0.95 * settled_level` holds
   for ~0.2 s, with the settled level as the MAX of [median just after the transition] and [median
   at the window end] — either alone mis-fires on one of the two head shapes.
5. Add ~0.1 s margin, then hand the number to the audio-pause snap.

**Expect this to overshoot on chain heads that end with a title lockup over live footage** (card ->
live + episode title -> clean): the `D` projection keeps rising until the whole picture stops
changing, which is after the lockup clears — 13.6 s on a head whose first live frame is 6 s. That
removes more branding and costs a few seconds of lesson; cutting at the first live frame keeps the
seconds and keeps the lockup. Both are defensible, they are different products, and the user's own
trim of that family is the tiebreak — surface the choice instead of letting the walker decide it
silently.

**Cost:** ~2-4 s per file for a 30-45 s head decode, so walking a 1000-file library is a 1-2 h
read-only job: run it detached, never as one blocking call.
