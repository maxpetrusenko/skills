# Presenter-face and channel-name: how they hide (2026-08-24)

Two Hard Rules (#1 no author names, #3 no presenter-face images) are easy to "pass" against the literal grep/alt-text while the violation is still live in the artifact. This reference captures how it actually slipped through on one article so the audit is thorough next time.

## The presenter-face that looked innocent

The image was referenced in the markdown as:

    ![A textless visual bridge for social ignition and group emotion.](assets/youtube-frames/selected/06-social-fire.jpg)

and listed in `version.json.images.selected` the same way. Filename `06-social-fire.jpg`, ALT "textless visual bridge" — every text signal said "abstract decor." The actual image was the presenter's face (a person in a black turtleneck against purple flame graphics).

Lesson: **an image is face-free only when the bytes are checked.** Filename, ALT string, and `version.json.images.selected` are all untrusted labels. Run `vision_analyze` on the actual image file for every hero AND every body image. Do it even when the label sounds decorative — decorative is exactly where a talking-head frame hides.

## The channel name that the ASCII grep missed

The hard-rule grep list is `Veritasium, Kurzgesagt, SciOne, Big Think, Asian Boss, Modern Wisdom, ...` — all Latin-script. The channel here was **ФАЙБ** (Cyrillic). A `grep -i 'veritasium|kurzgesagt|...'` returns 0, and the violation is still there in `## Sources` ("Source video: [ФАЙБ — ...]").

Lesson: **pull the real source identity from `version.json.source.channel` / `source.title`** (the exporter puts it there from the source package) and grep for EXACTLY that value, not just the ASCII list. Also manually scan the `## Sources` block and the subtitle. The rule is "no source creator/channel name in body or Sources" — the list is an example, not a complete set.

## Repeatable audit for these two rules

1. `vision_analyze` every image file referenced in the markdown (hero + body). Confirm no presenter/host/guest face.
2. Read `version.json.source.*` for the real channel/presenter name; grep the article for that exact string (and common transliterations).
3. Manually read the `## Sources` block and subtitle for any source-creator name.
4. Confirm the same hero image is not referenced twice (`grep -c '!\[\]('` on the hero line).

Both violations above were caught and fixed by this four-step audit in one session; it keeps the no-name / no-face rules from silently passing.
