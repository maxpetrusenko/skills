# FaceFusion internals (read from source)

Read these before designing a run. Each one caused a wrong first attempt.

## The face selector is the thing that bites

`facefusion/face_selector.py::select_faces` returns the target faces a processor will act on.

- `many` -> `sort_and_filter_faces(source_faces, target_faces)` — every surviving face.
- `one`  -> the single first face from the same sorted+filtered list.
- `reference` -> detects faces in a reference frame, picks one by `--reference-face-position`,
  then matches it against targets by embedding distance.

`sort_and_filter_faces` is where faces disappear:

```python
if source_faces and face_selector_gender == 'auto' or face_selector_race == 'auto':
    source_face = get_first(sort_faces_by_order(source_faces, 'large-small'))
    if source_face:
        if face_selector_gender == 'auto':
            face_selector_gender = source_face.gender
        if face_selector_race == 'auto':
            face_selector_race = source_face.race

if face_selector_gender in facefusion.choices.genders:
    target_faces = filter_faces_by_gender(target_faces, face_selector_gender)
if face_selector_race in facefusion.choices.races:
    target_faces = filter_faces_by_race(target_faces, face_selector_race)
```

Consequences, in order of usefulness:

1. **`auto` means "copy the SOURCE's classification", not "any".** With defaults on, a
   synthetic source classified female/white silently drops every male or non-white face in
   the shot. No warning is logged — the run just swaps fewer people than you expect.
2. **`and` binds tighter than `or` in that condition.** It reads
   `(source_faces and gender == 'auto') or (race == 'auto')`. So setting only one of the two
   still triggers the derivation for the other.
3. **Set both explicitly and the block is skipped entirely**, so `face_selector_gender` and
   `face_selector_race` keep your values and the filters use them. This is the supported way
   to target one specific person.
4. `Gender = Literal['female','male']`, `Race = Literal['white','black','latino','asian','indian','arabic']`.
   The `auto` sentinel is in the *selector* choices but NOT in these literals — which is
   exactly why `auto` bypasses filtering and why no explicit value can disable it.
5. **Reference mode's filter SCOPE is the whole reason it survives small faces.**
   `sort_and_filter_faces` runs over `reference_faces` — the faces of ONE reference frame —
   and nothing else. The per-frame `target_faces` come from `track_faces(...)` (or
   `get_static_faces([get_middle(...)])` when `face_tracker_score` is 0) **unfiltered**, and
   are then chosen by `find_match_faces(..., reference_face_distance)` on embedding distance.
   So the gender/race classifier must succeed on that single reference frame, not on every
   frame — which is why reference mode keeps working across wide shots where `one`/`many`
   lose the face to a failed per-frame classification. Two consequences:
   - `get_one_face(reference_faces, reference_face_position)` indexes the SORTED (and
     filtered) reference list, so `--face-selector-order` decides which person each position
     is. `left-right` on a two-shot makes position 0 the leftmost person.
   - The filter still gates which reference face is eligible, so keep the explicit
     (gender, race) pair set — it now costs nothing per frame.

6. **`--reference-frame-number` is an index into the TARGET file, and is only honoured when
   `workflow_mode == 'image-to-video'`.**
   `workflows/core.py::conditional_get_reference_vision_frame` calls
   `read_static_video_frame(target_path, reference_frame_number)` in that mode and
   `read_static_image(target_path)` otherwise — so under `auto`/`image-to-image` the reference
   frame silently becomes a still read of a video path. Chained passes each need their own
   value: pass 2's target is the already-trimmed clip, so the same wall-clock instant is
   `original_frame - trim_frame_start`. An out-of-range number yields no reference face and no
   swap, with no error.

## The swapper applies ONE identity per frame

`facefusion/processors/modules/face_swapper/core.py::process_frame`:

```python
target_vision_frame = get_middle(target_vision_frames)
source_face = extract_source_face(source_vision_frames)
target_faces = select_faces(reference_vision_frame, source_vision_frames, target_vision_frames)

if source_face and target_faces:
    source_vision_frame = get_first(source_vision_frames)
    for target_face in target_faces:
        target_face = scale_face(target_face, target_vision_frame, temp_vision_frame)
        temp_vision_frame = swap_face(source_face, target_face, source_vision_frame, temp_vision_frame)
```

`extract_source_face` takes the largest face from EACH `-s` path and then
`average_face_identity(...)` over them — so multiple sources produce one blended identity,
not one identity per person. The same `source_face` is applied to every target. There is no
per-face source assignment in the stock processor; use sequential passes.

## Jobs concatenate, they do not chain

`facefusion/jobs/job_runner.py`: each step runs as an independent process, its output is
moved to a per-step path (`get_step_output_path`), and `finalize_steps` ->
`concat_video(output_path, temp_output_paths)` stitches those per-step outputs together.

So `job-create` + `job-add-step` xN + `job-run` is a BATCH model (process several sources /
segments and concatenate), not a pipeline model. Chaining two face_swapper steps this way
produces two clips joined end to end.

CLI shape: `job-add-step` takes `job_id` as a positional plus the full step argument set
(`-s`, `-t`, `-o`, `--processors`, the `--face-selector-*` group, models, `--trim-frame-*`).

## Driving FaceFusion from your own Python

To call its modules directly (e.g. to read a face's classified gender/age/race), initialise
state the way the CLI does, or the model sessions are `None`:

```python
from facefusion.program import create_program
from facefusion.args import apply_args
from facefusion import state_manager

ns = create_program().parse_args(["headless-run", "-t", target, "-o", "/tmp/none.mp4"])
apply_args(vars(ns), state_manager.init_item)   # <-- vars(); apply_args needs a dict

from facefusion.vision import read_static_image
from facefusion.face_creator import get_static_faces
for i, f in enumerate(get_static_faces([read_static_image(path)])):
    print(i, f.bounding_box, f.gender, f.age, f.race, f.score_set.get('detector'))
```

Two traps:

- `apply_args` expects a dict, not an `argparse.Namespace`. Pass `vars(ns)`.
- **Never run this with the cwd inside the `facefusion/` package directory.** Doing so puts
  `facefusion/types.py` on `sys.path` ahead of the stdlib and `import re` dies with
  `ImportError: cannot import name 'GenericAlias' from partially initialized module 'types'`.
  Run from the repo root or anywhere else and use absolute paths.

## `--face-tracker-score`

Must be `> 0` to engage `track_faces` (which stabilises the selected face across the frame
window). At `0` the selector falls back to faces from a single middle frame. `0.2` is
permissive and worked well for shots with two people.

## Reading the CLI's own help

`facefusion.py headless-run --help` and `job-add-step --help` are authoritative for the
installed build — enumerate the `--face-selector-*`, `--face-swapper-*`, `--face-enhancer-*`
and `--output-video-encoder` groups from there rather than from docs, which drift.
