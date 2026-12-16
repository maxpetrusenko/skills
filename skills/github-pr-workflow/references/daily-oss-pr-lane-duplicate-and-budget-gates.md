# Daily OSS PR lane: duplicate and budget gates

Use this reference when running an unattended/long-yield issue-to-PR lane.

## Why this exists

Recent daily OSS lanes showed the same pattern twice: the selected issue was already covered by an open PR. In one gstack lane, overlap was discovered after a duplicate PR had already been created, so the lane had to close its own PR. In another Hermes lane, the duplicate gate fired early and avoided edits entirely. Two adjacent lanes also hit tool-call ceilings before gates/review/PR closeout.

## Class-level workflow

1. **Duplicate gate before edits**
   - Inspect the selected issue.
   - List open PRs against the repo.
   - Search PR titles/bodies for `Fixes #<issue>` / `Closes #<issue>` and issue keywords.
   - Inspect likely PR diffs for the same changed files or root-cause area.
   - If covered, stop with the overlapping PR URL. Do not branch/edit/open a duplicate.

2. **Budget checkpoint before implementation**
   - After reproducing RED and before broad implementation, check remaining context/tool budget.
   - If budget is tight, preserve exact next command/state rather than starting a half-finished fix.

3. **Duplicate gate again before PR creation**
   - Re-check open PRs immediately before `gh pr create`, because concurrent agents/users may have opened a fix while the lane was testing.
   - If overlap appears, stop or close any accidental duplicate with a short explanatory comment.

4. **Quality gate before PR**
   - Do not open weak PRs just because some local tests passed.
   - Require: regression/characterization test, focused tests, relevant broad gate, diff review/autoreview, and PR body with verification evidence.

## Report shape when blocked by overlap

```text
repo:
issue URL:
status: BLOCKED, duplicate/overlap found
overlapping PR:
PR URL: none opened OR duplicate closed <url>
confidence:
tests/verification used to prove overlap:
residual risk:
next best action:
```
