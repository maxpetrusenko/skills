# Planner brief handoff — presearch → plan → implement

The two-tier shape: the expensive model plans, a cheaper one implements, and the controller verifies
every claim at both ends. `references/second-model-review.md` covers the reviewer; this file covers the
PLANNER, where the failure mode is different — a reviewer is judged by its findings, a planner is
judged by the plan everyone downstream will execute.

## Why a fact-locked brief

A planner given an open question spends its turns rediscovering what you already know and answers with
citations you then have to re-check. The brief exists to move that reconnaissance from its budget to
yours, and to leave it only the DECISION. Write it in this order:

1. The ask, quoted from the owner, so the planner sees the real question and not your paraphrase.
2. The verified facts, numbered, each with `file:line` and, where relevant, live command output and the
   exact URLs. These are the floor: the planner may build on them, and may correct one with evidence.
3. One line of instruction: "build on these; do not re-discover them."
4. The decisions to be made, each as a question with the trade-off named ("doc before sign-in or after —
   the handoff constraint is X").
5. The constraints the answer must respect (reputation/claims, fields that must not be exposed, which
   halves of the product a change touches).
6. The deliverable's required shape and an explicit "no edits, no tests, no builds".

## Commands

Planner (read-only by capability — both flags are load-bearing; either one alone and it edits):

```bash
cd <repo> && cat brief.md | env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy \
  claude -p "The brief arrives on stdin. Explore the repo to confirm every touch point with real
  file:line citations, then output the PLAN ONLY exactly as the brief's deliverable section specifies.
  Do not edit, create or delete any file. Do not run any test or build. Write plainly for the owner,
  concrete and specific, no filler." \
  --model opus --permission-mode plan --allowedTools "Read,Grep,Glob" --max-turns 60 \
  > plan.md 2>plan.err
```

Run that as `background=true` with `notify=true` (a plan run takes many minutes), then check `EXIT=` in
`plan.err` before reading `plan.md`. Keep `env -u …PROXY` on every delegated call in sessions where a
shell proxy is set — without it the CLI answers "no response".

Implementer: same brief shape, `--model sonnet`, edits allowed, and the APPROVED plan fed in on stdin.
Hand it the plan plus the proof command — never the story of how you found the defect.

## Verifying the plan before it becomes a work order

- Re-check every claim that changes what gets built: a default, a route's real behavior, "this already
  shipped", "nothing links to it". A plan written against a review document a few days old re-proposes
  items that landed in between, and an implementation run briefed from it will rebuild them.
- Expect the plan to be stronger on structure than on state: it can read the repo, so it is usually right
  about WHERE the code is and unreliable about WHAT is currently live. Live state is yours to confirm.
- Say which findings you accepted, which you corrected, and which you are leaving to the owner's decision
  — a decisions block answered by silence becomes an assumption someone ships.

## Ending the handoff: the owner gets artifacts, not prose

When the plan's subject is something the owner will SEE (a signup/invite/onboarding journey, a page, a
flow), the deliverable that closes the loop is a folder of openable files, not a description: screenshots
of the real pages (`browser-use --session <name> open <url>` then `screenshot <path>`), the rendered
transactional emails built from their source templates rather than from a live send, and a txt capture of
the exact on-screen copy. Quote the absolute paths in the reply — a CLI has no attachment channel, so a
path he can open IS the delivery. Then bring the plan back with the open decisions attached, per decision,
and one recommendation each.
