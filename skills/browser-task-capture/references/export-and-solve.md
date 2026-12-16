# Export folder and solve conventions

How an exported task folder is laid out, named, solved and reported. Companion to the
Routing and Output sections of SKILL.md.

## Layout

```
<slug>-<kind>/
  README.md              cleaned statement
  src/task.<ext>         code as loaded from the page — immutable
  src/solution.<ext>     written only by tasksolve
  tests/examples.md      samples lifted from the statement
  CHANGES.md             debug/review solves: one line per change
  ANSWER.md              model notes, prose capped
  task.json              id, mode, origin, checks, contentHash
  task.code-workspace
  .git/                  "task: <folder>" then one commit per solve
```

`src/task.<ext>` exists from the moment of export. `src/solution.<ext>` does not exist until
something solved it, so the presence of the file answers "was this worked?" without reading
metadata.

## Naming

`<slug>-<kind>`, slug from the problem name (page title with the site suffix cut, then the URL's
question segment, then the first short statement line), kind from what the task asks for:
`coding` | `debug` | `review` | `answer` | `sql` | `shell` | `test`.

A bare signature with no body is `coding`, not `debug` — no code was given, so there is nothing
to debug. `debug` requires an existing implementation plus failure language in the statement.
Collisions get `-2`, `-3` so a repeat reads as a repeat.

## Git

- Export: `git init`, add, commit `task: <folder>` (author `task-capture`).
- Solve: commit `solve: <folder> (<mode>)` (author `tasksolve`).
- `git diff HEAD~1` inside the folder is the answer; `git log --oneline` is the session history.
- Skip initialisation when `.git` already exists, so re-exporting into a folder does not stack
  repos.

## tasksolve output shape

Terse is the requirement; a paragraph per defect gets rejected. Per mode:

| mode | notes format | code |
| --- | --- | --- |
| `solve` | at most 3 lines, `<decision> -> <why, ≤10 words>` | one fenced block, complete file |
| `debug` | one line per defect: `L<n>: <what it does> -> <what goes wrong> -> <fix>` | complete file, every changed line carrying `<comment> <why, ≤8 words>` |
| `review` | severity-ordered, impact + fix on one line each | only when a fix is 1–2 lines |
| `answer` | correct option first, one sentence why, one line per wrong option | none |

`ANSWER.md` is the prose only (text before the first fence), blank-line padding collapsed.

## CHANGES.md renderer

Never ask the model to summarise its own diff. Build it with `difflib.SequenceMatcher` over
`task.<ext>` vs `solution.<ext>` and emit one row per changed line:

```
9: curSum += abs(a[j] - a[i])  # fix: distance to candidate x, not self
```

Rules:

- `<line number>: <new code>` using the NEW file's numbering.
- Keep the trailing comment the solution already carries; that comment IS the why.
- If the new line has no `#` comment and the old line differs, append `  ; was: <old code>`.
- A pure deletion renders `(removed) <old code>`.
- Print the first ~10 rows and the total count; the file holds them all.

## Reporting a solve

State the folder, the two files, and the change rows exactly as written — no paraphrase, no
paragraph. If the export could not prove completeness, say which lines are missing
(`captured/expected`) instead of calling the result done.
