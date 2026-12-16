---
name: elorm-loops-kickoff-format-2026-06-09
source: https://loops.elorm.xyz/  (elorm_elom, 2026-06-08; quote of @steipete "designing loops that prompt your agents")
hermes_skill: autonomous-ai-agents/agentic-tool-watch
session: x-bookmark-learning-scan 2026-06-08 23:06:09 UTC
type: pattern-extraction
---

# elorm `loops!` — agent loop kickoff format

## What it is

Closed-source web app (Next.js on Vercel) that catalogs 40 pre-baked
"agent loop" kickoff prompts for Cursor, Claude Code, Codex, and
other coding agents. Each loop is a structured prompt the user
pastes into an agent; the agent then self-paces:

    act → run shell check → read output → repeat → stop on exit condition

The directory is the execution of @steipete's recurring reminder
(2026-06-07, 17.7k likes): "you shouldn't be prompting coding
agents anymore. You should be designing loops that prompt your
agents."

## What is actually durable here

The closed-source product is fine. The durable artifact is the
**prompt shape** itself, which is a strong default for any
goal-driven self-pacing loop and slots directly above Hermes's
`/loop <interval>` (time-driven) and `continuous-claude` patterns.

Canonical kickoff template (paraphrased from
`https://loops.elorm.xyz/loops/ship-pr-until-green` and
`https://loops.elorm.xyz/loops/coverage-until-threshold`):

    Start the "<NAME>" loop.
    Goal: <observable end state>
    Max iterations: <N>
    Between iterations run: <shell check>
    Exit when: <exit condition>
    Step 1: <one-line first move>
    Self-pace this loop. After each iteration, run the check
    command, read the output, and only continue if the exit
    condition is not met. Stop when the exit condition passes
    or max iterations is reached. Give a short status update
    each pass.

Key fields:
- **Goal** is one observable end state, not a process.
- **Between iterations run** is a single shell command; the
  agent runs it, reads stdout/stderr, decides.
- **Exit when** is a boolean observable ("all PR checks are
  success", "coverage threshold is met", "build exits 0").
- **Max iterations** is a hard ceiling, not a soft target.
- **Step 1** seeds the first concrete move.
- The closing paragraph is the meta-rule: read output, decide,
  status, repeat.

## What elorm's product is NOT

- It does not install hooks. "Open in Cursor / Claude Code"
  buttons just pre-fill a prompt via deeplink. The "Install
  files" zip drops `.cursor/hooks.json` and `.claude/settings.json`
  for the loops that have event triggers, but most loops are
  prompt-only.
- It has no public API (404 on `/api/loops`) and no public
  GitHub repo. Treat the catalog as content, not as installable
  software.
- 26 loops at launch, 40 loops as of scan. Tag taxonomy spans
  `pr`, `ci`, `ship`, `review`, `quality`, `cleanup`, `coverage`,
  `testing`, `build`, `compile`, `database`, `prisma`, `migrations`,
  `hooks`, `git`, `pre-commit`, `e2e`, `playwright`, `format`,
  `prettier`. Agents tagged: Claude Code, Cursor, Codex.
- Copy count per loop is shown publicly (e.g. "Ship PR Until
  Green" 77 copies, "Coverage Until Threshold" 14). Trending
  loop is rotated manually on the home page.

## How this maps to Max's stack

- `gstack/plan` and `hermes-agent` already cover time-driven
  scheduling (`/loop 15m`). elorm's pattern is the **event /
  state-driven** sibling: trigger on shell output, not on a
  clock.
- `source-command-implement` and `subagent-driven-development`
  can adopt the four-field shape (Goal / Max iterations /
  Between iterations / Exit when) as a default kickoff scaffold
  when a task is naturally iterative. It is more honest than a
  single "implement X" prompt because the agent has explicit
  stopping conditions.
- For `gstack-qa` and `dogfood` loops, "between iterations run"
  is naturally the gstack browse snapshot, and "exit when" is
  the bug-free marker. The same template applies.
- For Codex PR-watch / `kanban-codex-lane`, the elorm "PR
  Babysitter" loop is the canonical shape; the existing
  `codex-watch` label is the same idea.

## What to steal

1. Use the four-field shape as a default for any
   self-pacing agent prompt in Max's flows. The shape forces
   the author to name the goal, the check, the exit condition,
   and a hard ceiling — all of which most ad-hoc prompts skip.
2. When a task is naturally iterative (test until green, fix
   CI, build until clean, coverage until threshold), write the
   kickoff in this format and let the agent loop.
3. Keep the closing meta-paragraph verbatim; it is the part
   that makes the loop actually self-pace instead of returning
   after one pass.
4. If a loop proves reusable, copy it into
   `~/.hermes/manager/loops/<name>.md` and reference it from
   the owning skill instead of re-pasting from the web.

## Safety / sourcing

- Source is a public web app with no install step beyond copy-
  paste. No credentialed commands, no auto-mutating hooks in
  the prompt-only path. The "Install files" zip is opt-in and
  limited to `.cursor/` and `.claude/`.
- Author `elorm_elom` is a public YouTuber / indie dev
  (@bonsai_state, @lumatool). No supply-chain or credential
  exposure from sampling the prompts.
- The 704-likes / 47-retweet / 32-reply post was a quote of
  @steipete's 17.7k-likes doctrine, so the pattern is already
  the X-developer consensus, not a fringe sample.
- No `npx skills add`, no global install, no `curl | sh` was
  needed to inspect the catalog. The format was extracted
  from public page HTML and r.jina.ai mirrored markdown only.

## Suggested durable update

Add a short "Loop kickoff shape" section to the
`hermes-agent-operations` reference for `gstack/plan` and to
`source-command-implement-plan`, with the four-field template
above. Max's existing skills can adopt the scaffold without
needing to install anything from elorm.
