# Placing the cut in a pause, not in the middle of a word

Companion to `video-library-batch-trimming`. The frame detector answers "where does the mark
end"; this note is about the last thing that moves the cut before it is written, because that
instant is arbitrary with respect to speech and a clipped word is audible immediately.

Standing user requirement: a cut that costs a word or two of greeting is fine, a cut that costs
several seconds of lesson is not. Prefer moving the cut a little later into the next pause over
cutting on a syllable.

## Recipe

One extra ffmpeg pass per file, mono 16 kHz PCM, at trim time — no second analysis tool needed:

    ffmpeg -nostdin -v error -ss <cut-1.5> -t 4.0 -i FILE -vn -f s16le -ac 1 -ar 16000 -

Reduce to a 10 ms envelope (`mean(abs(sample))` per hop; numpy), then:

1. Derive the quiet bar FROM THE WINDOW ITSELF: `bar = max(0.006, 0.18 * percentile(env, 90))`.
   An absolute dB threshold fails in both directions — it finds no pause at all in a quiet
   lesson and calls breathing a pause in a loud one.
2. A pause is a run of at least ~0.12 s below the bar, not a single low hop.
3. If the cut instant is already inside such a run, keep it and record that.
4. Otherwise walk FORWARD from the cut instant to the first qualifying run.
5. Cap the leading silence (~0.5 s): if the run is long, cut part-way into it — still silence, so
   still safe, and the lesson does not open on dead air.
6. If no run exists inside the window (~2.5 s), take the quietest hop in it and record that the
   snap was a fallback rather than a real pause.

Record per file in the results JSONL: the visual boundary, the final cut, the signed snap
delta, the method (`pause` / `already-in-pause` / `min-energy-fallback` / `no-audio`), and the
envelope level at the cut. Those fields are what make the batch auditable later without
re-decoding anything.

## Why forward only

The visual boundary is the end of the branded block. Snapping backward can land inside it and
put the mark back on the picture — undoing the whole pass to save half a second of silence.
Forward-only makes the audio step incapable of reintroducing the defect, which is the property
that lets it run unattended.

## Verifying without listening

Print the envelope for ~0.5 s either side of the cut as a one-line plot and check the cut sits
in a quiet run: `#` for speech, `.` for quiet, blank for silence, with the cut instant at a
fixed column. On a validated set the level at the cut was 0.0-0.017, i.e. real silence, and the
snap moved the cut 0.0-0.8 s later. That is checkable at a glance; "it sounded fine" is not.

## Interactions worth knowing

- A no-audio or music-only file must degrade to the visual boundary and say so, never fail and
  never silently pick an arbitrary offset.
- Keep the snap window small and forward-facing. A wide search finds a distant pause, and then
  the cut has eaten content to solve an audio problem.
- Do not stack corrections: if the visual boundary was already pushed late for a content reason
  (a fade, a transition), a further audio snap can compound past the start of the lesson.
