---
name: reviewing-concurrent-coding-agents
description: Use when reviewing what agents are doing in a workspace.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [codex, cursor, claude-code, hermes, supervision, split-brain, review, orchestration]
    related_skills: [coding-agent-delegation, autonomous-coding-agents, agent-session-introspection]
---

# Reviewing Concurrent Coding Agents

## When to Use

Use when Max asks to "review what agents are doing in this folder / repo", "what
are the agents working on", or when two or more coding agents (Codex, Cursor,
Claude Code, Hermes) are running at once on overlapping work. This is the
supervision mirror of delegation: delegation spawns agents, supervision locates
them, detects collisions, and verifies substance.

## Overview

Two agents "working" does not mean two agents in sync. The recurring failure is
**split brain**: two orchestrators hand two agents two different "canonical repo
path" for the same task, so both work in divergent copies and the losing side's
entire transcript/history is wasted. The playbook below finds the agents, detects
that collision early, and re-derives ground truth instead of trusting any agent's
self-report.

## Playbook

### 1. Locate the running agents

```bash
ps aux | grep -iE "codex|claude|cursor|hermes|agent-exec|kernel\.js" | grep -v grep
```

Readable signals:
- **Codex** (ChatGPT desktop/CLI): `/Applications/ChatGPT.app/.../Resources/codex`
  plus `kernel.js --session-id <uuid> --working-dir <dir>` — `--working-dir` is the
  live workspace. Also `codex app-server`.
- **Cursor agent:** `Cursor Helper (Plugin): extension-host (agent-exec)
  <workspace-name>` — the workspace name is the repo it is editing.
- **Hermes:** several `hermes` python processes (CLI + gateway + webui) are normal,
  not evidence of a specific task.

### 2. Map every working copy of the task

Codex stores per-session artifacts under `~/Documents/Codex/YYYY-MM-DD/<slug>/`
with `work/` and `outputs/` subdirs. The delegated brief/task plan usually lives
in `outputs/`; the repo copy lives under `work/` or a path the brief names.

```bash
find ~/Documents/Codex -maxdepth 3 -type d 2>/dev/null | sort
```

One task can have BOTH a canonical repo (Desktop) and a Codex copy, edited by
different agents. Confirm by diffing git state in each copy (next step).

### 3. Detect split-brain

Two orchestrators can hand two agents two different "canonical repo path" — e.g.
a `.agents/skills.task.txt` says "prefer Desktop" while a delegated brief
hardcodes a `~/Documents/Codex/...` copy. Symptoms: two copies of the same repo,
each with its own `.git`, `artifacts/`, `transcripts/`, and divergent history.

```bash
cd <copy1> && git --no-pager log --oneline --all && git status --short
cd <copy2> && git --no-pager log --oneline --all && git status --short
```

Resolve by picking ONE canonical copy and killing/redirecting the other BEFORE
either commits real work.

### 4. Check the transcript/artifact contract

A `transcripts/` or `artifacts/` directory existing is NOT proof of capture.
Confirm real files landed:

```bash
find transcripts -type f     # empty = nothing recorded yet
ls artifacts/*.txt           # baseline_* captures = agent ran the make targets
```

For screens/evals graded on the RAW transcript (dead ends included), an empty
`transcripts/` while agents are mid-run is the #1 submission risk — flag it.

### 5. Independently verify substance

Never report an agent's self-reported count as fact. Reproduce it yourself:

```bash
make demo; make test; make verify; make audit    # read the actual output
python3 -c "import json,collections; d=json.load(open('fixtures/x.json')); \
print(len(d), len({str(r['company_id']) for r in d}))"
```

### 6. Verify the roadmap-before-code gate (evals)

Many coding evals require a `ROADMAP.md` committed BEFORE any src/test edit. A
baseline commit ("chore: import starter") does NOT satisfy it.

```bash
git --no-pager log --oneline --all     # is ROADMAP committed, and first?
ls ROADMAP.md ISSUES.md                # do they exist yet?
```

### 7. Verify a claimed "final fix" is COMMITTED, not just in the working tree

An agent's SUBMISSION/DECISIONS will point at a "canonical commit" and say "the
final fix is done." That is a CLAIM. The fix is only real to a grader who checks
out the repo if it is in a commit reachable from HEAD — a green `make` run in
your current working tree does NOT prove it. Concurrent agents commonly leave the
true final state as *uncommitted drift* on top of a claimed-canonical HEAD.

```bash
git status --short            # does the working tree carry uncommitted changes?
git diff --stat <claimed_canonical> HEAD   # did HEAD move past the claim?
# The sharp check: is the fix in the committed HEAD, or only the working tree?
git show HEAD:<file> | grep -c "<the_symbol_the_fix_adds>"
grep -c "<the_symbol_the_fix_adds>" <file>   # working tree side
```

`git show HEAD:<file>` returning 0 while `grep -c` on the working tree returns
>0 means the "final fix" is **uncommitted** — every command passes locally but a
reviewer who clones/checks out HEAD or views the tree by commit sees the broken
version. Decide (and say so) whether to commit the working tree as a single
coherent state, or reset to the claimed canonical commit — never silently report
"complete" with a mixed tree. Also confirm whether the fix landed on BOTH the
harness and the tests that prove it (a harness fix with no regression test is a
half-submission).

### 8. Read the reporting harness, don't just run it

A harness like `make audit` is a REPORT, not a test — it never goes green or red,
it prints so a human decides. Running it and seeing output is not the same as
reading it. Verdicts for the edge shapes (handle vs refuse vs reject-by-check)
and the section that mutates clean plans to expose defects are where the actual
answer lives. Skim every column; a "returned 209 / complete True" row can still
carry a `False` in the coverage-check column — that pair is the whole point.

### 9. Count the OPEN LANES before reviewing any of them

"What are the agents working on" has a countable answer, and counting it first is what makes the
review tractable. Use the four flow measures from the Kanban Guide — WIP (items started, not
finished), Work Item Age (time since start, for items still open), Cycle Time (start to finish, for
finished items) and Throughput (items finished per unit time) — because WIP and Age describe the
present and Cycle Time and Throughput describe the past, so you need both pairs to say anything about
the system rather than about one lane. Little's Law ties them together: cycle time = WIP / throughput,
so a WIP number with no throughput number predicts nothing.

**Define where a lane starts and finishes before you count, or the number is meaningless.** ProKanban
is explicit that the boundaries come first and that WIP and WIP LIMITS are different things; adding
up limits does not give you WIP. On an agent repo the honest boundary is: a lane enters WIP at its
first commit that is not reachable from the base branch, and exits when that commit lands on the
base. Three surfaces then give three different numbers, and knowing which one you are quoting is the
whole discipline:

```bash
~/Desktop/Projects/agent-scripts/scripts/open-lanes.py <repo> [--days 14] [--stale-hours 6] [--json]
```

It reports WIP as unmerged remote branches (aged from each lane's first unreachable commit, with
idle hours, commit count and any open PR), throughput in lanes/day from merges plus commits/day
separately, cycle time from a lane's first commit to its merge, and the Little's Law drain time for
the current WIP. Measured on `tantraStudio` 2026-09-15: **WIP 16 lanes · 4 with open PRs · 22
worktrees on disk · 4 stale >6h · throughput 2.3 lanes/day · drain 6.9d**.

Why the three surfaces disagree, and which to trust:
- **Branches** (16) over-count: agents park a branch and stop, so a branch with no PR and no commit
  for hours is ABANDONED, not in progress — that is the `--stale-hours` flag, and an abandoned lane
  inflates WIP and makes throughput look worse than it is.
- **Open PRs** (4) under-count: many lanes never open one.
- **Worktrees with uncommitted files** is the truest "someone is mid-edit right now" signal:
  `git worktree list --porcelain | awk '/^worktree /{p=$2} /^branch /{print p"\t"$2}'` then
  `git -C <path> status --porcelain | wc -l`. Measured 22 worktrees, 14 dirty, and the CANONICAL
  shared tree dirty with 194 files — which is a finding in its own right (rule 0 elsewhere: measure
  against the base branch, never that tree).
- **Stuck ≠ failing.** A lane that keeps committing with nothing merged shows up in WIP and Age, not
  in an error rate; for agent fleets the same fingerprint is described in the observability
  literature as an agent that spent N minutes with no state change, or retried the same action N
  times. Flag idle-with-no-PR as the stuck shape and ask what it is waiting on.

**Collision hotspots are the output that matters.** Two open lanes touching the same surface is a
merge conflict that has not happened yet. Diff the lanes against recent merges on the base branch
(`git diff --name-only <merge>^ <merge> -- <dir>` vs the same for the lane) and say which files are
contended. Measured case: `seo/city-page-distinctness` (open PR, 22h stale, "give each jam city page
its own city, and gate near-duplicates") contending with a just-shipped commit on the same city
surface, and `gsc/ubud-consolidation` which had already merged and touched the same `site/faq.html`.

### 10. Agent-lane telemetry: which channel actually carries the data (verified, not read)

When you want per-lane tokens, cost, latency and tool calls, OTLP is the route — but the two coding
agents emit very different content, and one of them is worthless on the channel you would assume:

- **Codex CLI**: `[otel]` has THREE independent channels — `exporter` (logs), `trace_exporter`
  (traces), `metrics_exporter`. Its TRACE channel emits **hyper/tonic transport spans only**:
  measured names were `poll_ready`, `FramedRead::poll_next`, `FramedRead::decode_frame`,
  `try_reclaim_frame`, `pop_frame`, `FramedWrite::flush`, with `usage {input:0, output:0}` and zero
  `gen_ai.*`, zero `conversation.id`, zero tool spans. Wiring traces to a backend just pollutes that
  project. The agent-meaningful data (`codex.conversation_starts`, `codex.api_request`,
  `codex.sse_event` with input/output/cached/reasoning token counts, `conversation.id`) is on the LOG
  channel. Endpoints are passed to the exporter VERBATIM — always write the full `/v1/logs`,
  `/v1/traces`, `/v1/metrics` path yourself. `codex exec --strict-config "..."` is the cheap way to
  prove a new `[otel]` key is recognised by the installed version.
- **Claude Code**: emits all three signals; `OTEL_TRACES_EXPORTER=otlp` needs
  `CLAUDE_CODE_ENHANCED_TELEMETRY_BETA=1` alongside `CLAUDE_CODE_ENABLE_TELEMETRY=1`. The trace is a
  real tree: `claude_code.interaction` (parent, `interaction.duration_ms`, `user_prompt_length`) with a
  `claude_code.llm_request` child carrying `model`, `duration_ms`, `input_tokens`, `output_tokens`,
  `cache_read_tokens`, `cache_creation_tokens`, `session.id`.
- **Langfuse has no OTLP `/v1/logs` or metrics ingest** (measured: `POST /api/public/otel/v1/logs` →
  **404**; traces → 200 and queryable within ~10s). So a logs-only agent (Codex) cannot be measured
  there, and setting `OTEL_LOGS_EXPORTER=otlp` against it just retries into a 404. Traces ingest fine
  and Langfuse's OTLP endpoint is `<base>/api/public/otel` with `Authorization: Basic
  base64(public:secret)`.
- **A read-back is the only proof.** POST the trace, then read it with `GET /api/public/traces` and
  `GET /api/public/traces/<id>` — Langfuse processes OTLP asynchronously, so the first query can
  return 0 rows on a payload that landed. And **check the attribute NAMES, not just that a trace
  exists**: Claude Code's `input_tokens`/`cache_read_tokens` arrive as span attributes, NOT as
  `gen_ai.usage.*`, so Langfuse's own usage/cost rollups read `0`/`null` while the real counts sit in
  metadata — visible only by reading an observation. Remapping those four attribute names through an
  OTLP transform is what makes dashboards work; the ingest alone does not.
- **An ingest-only vendor token cannot be queried back.** A Weave/W&B key found in a config was
  `401` on the identity and GraphQL endpoints even though its log ingest was live — so data flowing to
  a vendor you cannot read is not measurement. Check read access before recommending a backend.

### 11. Read the attributes; do not wait on a vendor's usage rollup

When an agent's OTel payload lands in a backend that does not speak that agent's attribute names, the
fix is NOT necessarily a collector or a transform pipeline. The raw attributes are stored and readable
through the backend's API, so aggregate them yourself and skip the new daemon:

- Claude Code's `input_tokens`, `output_tokens`, `cache_read_tokens`, `cache_creation_tokens`,
  `duration_ms`, `model`, `span.type`, `session.id` are plain span attributes. Reading
  `GET /api/public/observations?limit=100&page=N` and grouping by `session.id` reproduces everything a
  dashboard would show. A backend's own usage/cost panel reading `0`/`null` does not mean the data is
  missing — it means the names were not mapped.
- Pull `observations`, not `traces`, when aggregating: one paginated observations call carries usage and
  metadata for every span, while per-trace detail costs one request per trace.
- `scripts/lane-telemetry.py` in the agent-scripts repo does exactly this (per-session turns, tool
  calls, tokens by type, cache-read ratio, avg/max turn ms, models). Run it with the git-level
  `open-lanes.py` for the full picture: open-lanes answers "what is in flight and where", lane-telemetry
  answers "what did each lane actually consume".
- Do not invent prices to produce a cost column. Reach for `cache_read_ratio` and token counts instead:
  they are real numbers from the payload, and cache-read ratio is the strongest single signal of agent
  configuration health.

## Pitfalls

- `git init` + a baseline commit by an agent is progress, but not proof it hit
  the roadmap-before-code gate.
- Two agents both "running" is not "in sync" — check git divergence, not process
  liveness.
- "There is a transcripts folder" is not "transcripts are being written." Look for
  actual files.
- Treat every agent-produced number as a claim until a command reproduces it. A
  loader returning 67 rows while the agent reported 209 is a real observed
  hallucination the shipped check agreed with — only independent reproduction
  caught it.
- A green run in your working tree is NOT proof the fix is committed. The
  uncommitted-drift trap: the agent's submission names a canonical commit and
  says "fix done," but `git show HEAD:<file>` shows the fix absent. Checkout
  reproduces the bug. Verify the fix's symbol is reachable from HEAD and that a
  regression test for it is committed too.
- Don't conflate "the harness ran" with "I read the harness." A reporting harness
  prints verdicts for a human; the edge-shape and defect-mutation columns are the
  answer, not the fact it returned.

## Reference

`references/worked-example.md` — a concrete split-brain + fabricated-count case
with the exact commands and outputs.

`references/uncommitted-final-fix.md` — the case where a "complete" submission's
final fix lived only in the working tree (green locally, absent from HEAD), with
the symbol-reachability checks and the harness-grouping-key pitfall.
