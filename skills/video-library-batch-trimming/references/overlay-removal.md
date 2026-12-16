# Cutting a branded block versus replacing the mark

Companion to `video-library-batch-trimming`. The detector tells you where the branded block
ends; this note is about what to do with it, because "trim to the boundary" is not always the
right output.

## The split that matters

- **Full-screen card** (safety/disclaimer text, logo card, slate, title card): there is nothing
  underneath it. It can only be cut.
- **Fixed-position overlay on live footage** (corner or centre watermark, a logo sitting over
  the picture as it fades): the footage exists, so the mark can be REPLACED instead of cut.

Blocks usually contain both. Cutting to the end of the block therefore throws away every second
of real footage the overlay covered — often several seconds of a lesson — while cutting to the
end of the card alone leaves the mark on the picture. Splitting the block into "cut this, repair
that" is the difference between losing 6 s and losing 3 s of a short lesson, which matters to a
user selling the result.

## Cheap repair: a clean plate from the same shot

When the mark is static in frame and the camera is static, the pixels behind the mark exist
elsewhere in the same shot, after the mark has gone (or before it appeared). Take those pixels
as a plate and composite them over the mark's box for the overlay window only, then re-encode
that window and join it back.

- Works when: mark fixed in frame, camera static, background continuous across the window.
- Fails when: the camera moves or pans, the background changes behind the mark, or content
  crosses the mark's box — the plate no longer matches and the result is a visible patch.
- Classically done per-frame with a temporal median over the window when a plate is not clean.

## Inpainting when the shot moves

Flow-guided video inpainting is the answer when a plate will not do, because it is temporally
consistent (a panning shot does not smear or flicker where the mark was).

- **ProPainter** (S-Lab) is the backend most wrappers, including the subtitle/logo removers,
  ultimately call. It needs torch, its optical-flow weights and its inpainting weights, plus a
  mask per frame — a single static mask is fine for a fixed mark.
- **VSR / video-subtitle-remover** wraps several backends behind a simpler CLI and a mask box,
  which is the low-setup route for "corner logo gone".
- Both are GPU-bound at 1080p. Budget for rented GPU compute and batch there; a laptop-class
  or Apple-silicon host without CUDA falls back to CPU and is minutes per second of video,
  which is not viable across a library.

## Before batching it

Not exercised end to end here — treat this as a decision frame, not a tested recipe. Prove it on
ONE file first: same source, same frame range, one output cut and one output repaired, and let
the user pick between them by name (the standing pilot gate in the skill). Judge a repair by
looking at the repaired frames, not by the absence of an error: a mismatched plate is subtle at
thumbnail size and obvious at a glance in a contact sheet across the repaired window, so sheet
the first seconds of the output as well as the join.

Keep both variants while the choice is open, and keep the masters regardless — the cut variant
is always reproducible from the master, a botched repair is not.

## What the plate method costs, measured end to end on one lesson

A 13-minute lesson: full-screen safety card, then a logo card, then the logo fading out over a
static two-person shot.

- **The card phase needs no repair at all.** Rendering the card window to uniform black and
  putting the replacement brand card in front of it is a cut with a card on top, and it was
  pixel-perfect: max 255 before, 0.0 after, and the share of pixels above 150 went 3.3% to 0%.
  Most of the perceived win comes from this part, and it is the cheap part.
- **The failure mode in the overlay window is a mask that never returns to zero.** Measured mask
  weight held 0.33-0.69 across 2.3 s of completely CLEAN footage past the mark — the repaired
  segment overran to 7.73 s when the mark was gone by 5.45 s — so the plate gets composited over
  live action. It reads as smearing, and it looks exactly like "the plate is too soft", which is
  the wrong diagnosis and sends you tuning the wrong knob.
- **Root cause, and it is a bias bug rather than a threshold:** gamma was estimated only from the
  frame region OUTSIDE the mark's box, an edge-only sample, so it wobbled 0.73-0.97 and settled
  at 0.855. `gamma*plate` then came out ~15% low everywhere, `clip(lum - gamma*plate)` reads
  positive on any normal bright pixel, and the mask can never settle to 0. Fix: estimate gamma
  over footage-only rows and columns, make it monotonic so it rises to 1.0 and STAYS, and gate the
  repaired window HARD at the measured end of the mark's window instead of extending it to
  `max(active)+0.25 s`.
- **Knobs that do not fix it:** plate window 13 -> 3 frames and feather 20 -> 10 px bought +12%
  high-frequency energy in the reveal and left the bad frames untouched; a `gamma>=0.93` gate was a
  no-op because gamma never reaches 0.93 in the tail. Fix the frame window, not the gamma knob.
- **The floor that remains.** Inside the mark's footprint the pixels are a temporal median, not
  real signal: noise-free, and measured ~2.4x lower Laplacian variance than the surrounding
  footage. Over a ~1 s cross-fade on a near-static subject that is acceptable; with movement behind
  the mark it is a visible dead patch, and closing it needs grain re-synthesised to match the source
  or a generative fill (GPU).
- **Assembling the parts silently stretched a pilot's timeline by ~7x.** Concatenating an x264
  part against a stream-copied tail joined a time base of 1/12800 to one of 1/90000; the demuxer
  stretched every timestamp, so 19650 frames claimed a 5526.9 s duration — 3.555 fps for 25 fps
  content — and nothing along the way errored. Stamp EVERY part with `-video_track_timescale
  90000` before the concat, then verify by PTS spacing (measured fixed: 19589 packets, 0 duplicate
  PTS, median delta exactly 0.0400 s), not by `r_frame_rate` — ffprobe derives that field from raw
  packet order and can still print `50/1` on a file whose presentation timestamps are a clean
  25.000, so that field alone will send you chasing a bug that is not there.
- **Prove the join rather than assuming it.** `ffmpeg -i OUT -vf freezedetect` over the first
  seconds should report exactly one static run — the intended brand card — ending at the seam,
  with nothing flagged after it; a second freeze means the join held a frame. Then compare
  consecutive frames across the seam by PSNR: a duplicated or held frame scores around 90 dB while
  real motion scores far below it (measured 7-57 across two lessons), so any post-seam pair
  sitting near 90 dB is a stalled picture. Expect a few frames of repeat at the join when the tail
  is stream-copied, because the seek lands on the keyframe at or before the cut — that repeats
  content WITHOUT duplicating timestamps, is harmless for most uses, and is fixable with an
  `-ss`/`-copyts` pass when it matters.
- **Cost, for the decision:** ~230 s per 13-minute lesson, single-threaded CPU, no GPU, output about
  the size of the input, which is cheap enough to batch over a small library. Judge it against what
  it buys: the seconds between the end of the card and the end of the mark, per lesson, which a cut
  throws away permanently.
