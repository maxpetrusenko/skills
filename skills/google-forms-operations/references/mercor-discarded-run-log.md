# Mercor pre-work: Discarded Run Log form

A dropped task still has to be reported. The form lives at
`https://docs.google.com/forms/d/e/1FAIpQLScfyZAJV43A6232bpyOZsNhxSTPKCtrsv9Jat1y1YJ8yMiuOg/viewform`
and is titled **"Code Prefs Pre-Work: Discarded Run Log"**.

Its description is the reason to bother: failed ideas are as useful to the client as submitted ones,
because they show where the model does and does not struggle.

## Finding the link

The onboarding guide and FAQ do not carry it. It is posted in the workspace announcements channel
next to the "Passing scores" rule (which says: fix the prompt and rerun, or log the failure here and
move on). Grep the archived channel history for `Run Log` rather than asking the user for a URL. The
neighbouring `forms.gle` link in those channels is the Claude subscription reimbursement form — a
different form, easy to misfile.

## Fields

| Question | entry id | Kind |
| --- | --- | --- |
| Name | 688359476 | short text, required |
| Studio task name (if you have one) | 1629887431 | short text, e.g. `Task 721cy481` |
| Repo URL | 1393495501 | short text, required; include the pinned commit |
| Why did you discard it? | 1449916946 | radio: `Too easy: the model solved it`, `Model failed, but the task was unfair or ambiguous`, `Repo or environment problems`, `Took too long to set up or run`, `Other` |
| Codebase type | 143860987 | radio: `Personal-scale`, `Enterprise-grade` |
| Action | 1012973942 | radio: `Create`, `Modify`, `Operate`, `Understand / Assess` |
| Task type | 416587186 | dropdown: Feature Development, Debugging, Refactoring, Testing, Migration, Deployment / DevOps, Code Review, System Design, Requirement Scoping, Product Interaction, Other |
| Domain | 524197427 | dropdown: Backend / API, Web frontend, DevOps / cloud, Dev tooling, Data / DB, Games, Other software, AI agents |
| Primary language | 577175295 | dropdown: Typescript … Other |
| Prompt style | 190885126 | radio: `Casual prose`, `Explicit spec`, `Error / artifact brief` |
| Interaction mode | 1716787012 | radio: `Interactive/pairing`, `Async/autonomous` |
| Model and effort | 1265722918 | dropdown: `Opus 5.5 - high`, `- xhigh`, `- medium`, `Fable 5.1`, `Other` |
| Outcome | 1167518327 | radio: `Solved on the first try (one-shot)`, `Solved after steering`, `Partially solved`, `Failed` |
| Number of turns | 56055811 | short text |
| What steering did you give? | 1292663648 | checkboxes incl. `None` |
| Where did the model struggle? | 1149220368 | checkboxes incl. `It didn't struggle` |
| Task description (1–2 lines) | 1836754756 | paragraph |
| Why you thought it would be hard | 1122698848 | paragraph |
| Any mistakes the model made | 1072169673 | paragraph |
| Minutes spent (designing + running) | 1910140360 | short text |

## How to fill it

Prefill the objective fields (name, repo + commit, why discarded, codebase type, action, task type,
domain, language, interaction mode, model/effort, outcome, where it struggled) and leave the
observation fields (turns, steering, description, why-hard, mistakes, minutes) to the author — those
are testimony, not data. The form is paginated, so page one is the only page verifiable by copying
the rendered text; say "prefilled" for the rest.

The form records the signed-in Google account; confirm the `Switch account` line shows the project
identity before submitting.
