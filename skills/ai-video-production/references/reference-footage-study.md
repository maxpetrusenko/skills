# Building a movement vocabulary from reference footage

Before prompting a movement the model has never rendered, read real video of it. Downloading footage and
framing it costs only CPU time and produces: named phrases with timestamps, a difficulty ranking, and a
shot grammar - so generated takes get scored against something real instead of against taste. This is
the study half of the job; the measurement tools live in `references/frame-evidence-checks.md`, the seam
and plate mechanics in `references/scene-handoff-chaining.md`.

## Pipeline

1. **Download sources you can actually keep**, one slug per video, into a project directory, with a
   manifest of URL + title beside them. Every later claim then cites `slug @ m:ss` and any reader can
   open the exact frame.
2. **Frames at a fixed rate**: `ffmpeg -i <slug>.mp4 -vf fps=1 frames/<slug>/s%04d.jpg`. 1 fps is enough
   for phrase-level shape and it is the rate the timestamps cite. Write the manifest's time base
   deliberately, because a fixed-rate sampler emits its FIRST frame at t=0: frame *i* (`s%04d` from 1) sits
   at `(i-1)/fps`, so a label written as `i/fps` puts every citation one interval late - small enough to
   survive review, large enough to send the reader to the wrong movement. Label once, at extract time, and
   spot-check one entry by opening the frame the manifest names before quoting any timestamp from it.
3. **Ten-frame labelled strips.** Tile consecutive frames into one image with each tile's timestamp burned
   in (`strips/<slug>/<slug>_020.jpg` = the 10 frames from 0:20). One look per strip beats ten file
   opens, and a vision model reads the label along with the picture.
4. **Read the strips, not the videos**, and write each observation with its citation. Anything not
   actually looked at is marked text-sourced or inferred - never quietly promoted to observed.
5. **Rank into a hard list, hardest first.** Sort the vocabulary by how much of the body is unsupported
   or inverted and by how much contact the shot needs: two bodies in overlapping volume, weight over a
   posted limb, interlocked grips, and carries are the class these models fake worst. That ranking
   decides the test order - the single safest entry first as the diagnostic, then upward - and it is what
   stops a first paid take from being spent on the hardest row.
6. **Document the limits inside the document**: what was not viewed, what is textbook mechanics rather
   than visible (weight, pressure, breath), which identity attributions are inferred (who is who in a
   duet), and where cut detection was unreliable. A vocabulary that advertises its gaps is used
   correctly; one that reads complete gets quoted downstream as measured.
7. **Carry it into the prompts by name** - "rolling point", "counterbalance sink-and-rise" - not as free
   prose, so a QC failure traces back to a specific vocabulary row and the row is fixed once.

## Verify an agent's observations before they steer a paid take

A document of observations drafted by a delegated agent is a claim set, and its citations exist so the
check is cheap. Re-read two or three LOAD-BEARING rows against the stored strips yourself.

- Expect at least one to be wrong. A cited "shoulder lift, legs trailing" was, on the frames, a piggyback
  carry with the legs wrapped at the carrier's waist - and it had been cited as evidence for the hardest
  row of the ranking. A wrong BODY CONFIGURATION is the expensive kind of error, because prompts and
  difficulty rankings get written from it; timestamp drift of a second or two is cheap and needs only
  noting.
- Correct in place: fix the row, promote a genuinely misread movement into its own observed row when it
  names something real, drop the bad citation from the row it wrongly supported, and add one short
  verification note saying what changed. Do not append an "UPDATE:" paragraph and leave the wrong claim
  standing above it - the next reader takes the first statement as the finding.

## When the footage also has on-screen words

Instructional footage pairs a caption with the movement it names, and either half alone misleads. Pair
them (OCR every sampled frame, collapse repeated text into spans, write each span beside its frame) with
the recipe and the confidence floor in `references/frame-evidence-checks.md`, then read the representative
frames to confirm the OCR. Words without pictures and pictures without words are both half-notes, not
findings.

## Pitfalls

1. **Starting the prompt work before the ranking exists.** Without a hard list, the first paid take goes
   to whatever movement looked most impressive in the reference - usually the carry or the inverted
   weight, which are the two worst rows.
2. **Quoting a reference video's framing as a shot grammar without checking its cut times.** What makes
   real footage of this kind read as real is long unbroken takes with the cuts landing BETWEEN phrases,
   never on the lift or the held peak; a scene list that cuts on every beat fights the source it claims
   to follow.
3. **Treating "it looks like a lift" as an observation.** Name the configuration from the frames (who
   carries whom, where the legs are, which limb takes the load) - the prompt is written from that phrase,
   so a vague verb becomes a wrong prompt, and a wrong row outranks a good one because it looked
   impressive.
4. **Letting the study pass become the deliverable.** The point is a ranked, cited, verified vocabulary
   the next session can prompt from; a polished write-up over unverified rows is the failure mode.
5. **Trusting a generated timestamp manifest's time base.** An extractor that samples every N seconds
   labels its first frame t=N if the loop counts from 1, so every OCR line, caption cue and `slug @ m:ss`
   citation derived from that manifest drifts by one interval - and the drift is invisible because the
   frames themselves are right. Re-label rather than re-extract when the sampler is the bug, and check one
   entry against its frame before the manifest becomes the basis of a ranking.
