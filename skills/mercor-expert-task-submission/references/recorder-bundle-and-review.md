# Task Recorder bundle: anatomy, evidence, review

Everything here works on the exported zip without opening the recorder app, so it is also the
way to audit a submission after the fact.

## Anatomy

```bash
unzip -l recording_<id>.zip | head -15
```

```
recording_<id>/video.mp4            the screen recording, hundreds of MB
recording_<id>/metadata.json        small; recording window, duration, apps, task description
recording_<id>/ax.jsonl             accessibility log, routinely 1-3 GB uncompressed
recording_<id>/screenshots/*.png    periodic frame grabs
```

A real bundle is a few GB zipped. A few-hundred-KB "recording zip" is not a bundle.

## metadata.json — the two fields that bounce submissions

```bash
unzip -p recording_<id>.zip recording_<id>/metadata.json
```

Fields: `recorder_version`, `recording_start_utc`, `recording_end_utc`,
`recording_task_duration` (float seconds), `apps`, `task_description`, `google_account`.

- `apps` and `task_description` come back **empty** when the goal was never entered in the app
  before recording. Reviewers read those fields; blank is an easy bounce.
- `recording_task_duration` is the honest runtime — compare it with the task's expected length
  and with `end - start` before describing the session in a review or a Notion log.

## Proving what happened on screen

Stream the log; never extract it:

```bash
unzip -p recording_<id>.zip recording_<id>/ax.jsonl \
  | head -c 400000000 \
  | grep -aoE "Import Records|Save Records as PDF|<ScriptOrFileName>" \
  | sort | uniq -c | sort -rn | head -12
```

- `head -c` bounds the work: `ax.jsonl` is often gigabytes and a full grep of a multi-GB archive
  is minutes of I/O for the same answer.
- `grep -a` is required — the log mixes UTF-8 with binary-looking payloads and plain `grep`
  reports "binary file matches" and returns nothing useful.
- Counts are the point: a script name appearing thousands of times across a recording proves it
  ran repeatedly; one occurrence proves only that it exists in a menu.
- An export label (`Save Records as PDF`) appearing at all is evidence the export step happened,
  even when the exported file itself has not been located yet.

## Building Deliverables.zip

The platform's own slot text prescribes the names, so use them: `input 1.csv`,
`input 2.csv`, `artifact 1.pdf` (optional in-betweens), `final output 1.fmp12`,
`final output 2.pdf`. Keep each extension; number only when a kind has more than one file.

```bash
cd <dir with the artifacts>
cp <App>.fmp12 "final output 1.fmp12"
cp <list>.pdf  "final output 2.pdf"
zip -j Deliverables.zip "final output 1.fmp12" "final output 2.pdf"   # -j flattens
unzip -l Deliverables.zip                                             # read back
```

- `input N` asserts the expert made that file before recording. Practice sets, platform-supplied
  files and another agent's output do not qualify — ship outputs only rather than relabel them.
- Keep it to the artifacts the description names. `Metadata.rtf`, screenshots and the recording
  belong in their own slots.

## Verify a PDF before it ships

```bash
qlmanage -t -s 1400 -o out/ file.pdf && ls out/    # renders page 1 to a PNG you can look at
```

- Look at the render, then count rows against the spec. A print of a three-column table
  extracts as a plausible list while carrying none of the required columns.
- Check the footer too: a summary row placed inside a table footer can land on the same
  baseline as the last data row. A summary line below the table avoids it.
- A pdf that disagrees with the description (missing columns, wrong row count) is a finding to
  report, not something to patch silently.

## Review write-up shape

- One line per slot: file name, size, present/absent.
- Evidence line: what the log proves (script name, import, export) with counts.
- Consistency line: metadata figures vs the approved description; recording duration vs expected.
- Blockers last, each with the exact action the human has to take.
