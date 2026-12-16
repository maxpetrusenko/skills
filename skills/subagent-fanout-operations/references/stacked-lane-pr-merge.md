# Landing parallel lanes on one repo: the stacked-PR merge

Companion to the "Land multi-build work as a STACK" rule in SKILL.md. That rule says land lanes as
stacked PRs; this is the mechanical procedure, in the order it has to happen, plus the conflicts and
queues that actually cost time.

## Before dispatch: partition by SURFACE, not by feature

- Give every lane an exclusive file set and prove the sets are disjoint BEFORE merging, not after:
  `comm -12 <(git -C <a> status --short | awk '{print $2}' | sort) <(git -C <b> status --short | awk '{print $2}' | sort)`
  must print nothing.
- **Lane-authored INTEGRATION NOTES are a shared file too.** Two lanes that each need the
  orchestrator to wire something both reach for `docs/wiring-notes.md` and produce an add/add
  conflict. Either reserve ONE file with a per-lane section, or mandate per-lane filenames
  (`docs/wiring-notes-<lane>.md`). Same trap for a changelog, an index, or a coverage manifest.
- Files every lane legitimately needs (a validator registry, a check list, a generated output tree)
  are queue points: assign them to the integration step, or expect exactly one keep-both conflict
  there.
- Do not let lanes touch the chrome/discovery surfaces. On a hand-written static site the nav and
  footer are duplicated per page and no gate guards a partial edit, so ONE pass owns them and it
  edits every page or none. Lanes whose new pages need wiring return a wiring request instead.
- An interface the orchestrator decides must be frozen before fan-out and repeated verbatim in
  every brief that touches it (a shared data-file path and schema is the usual one), or two lanes
  invent two formats for the same contract.

## Merge order and the rebase

1. Merge the first PR (`gh pr merge <n> --merge`). Never delete its branch — the stack depends on it.
2. `git fetch`, then rebase the next lane's branch onto the moved base. If the lane left its own
   worktree checked out on that branch, REUSE that worktree: `git worktree add <new-path> -b <branch>`
   fails when the branch is already checked out elsewhere, and the failure reads like a missing
   directory rather than a git refusal.
3. Resolve conflicts by INTENT, not by side:
   - a registry where both lanes appended a call → keep BOTH entries;
   - lane-authored docs at the same path → merge the CONTENT of both into one authoritative doc;
   - generated output that auto-merged textually → take either side, then REGENERATE: git merged
     both lanes' text, which is a tree neither lane ever built.
4. Regenerate the build output, then re-run the FULL gate set on the merged tree. The merge is a new
   tree nobody has verified; a lane's green does not transfer to it.
5. Push the rebased feature branch with `--force-with-lease` — feature branch only, never the shared
   base, and never as a way to make CI re-run.
6. **A rejected push followed by a merge lands the STALE remote head.** A rebase rewrites the
   branch's commits, so a plain `git push` is refused as non-fast-forward; if you run
   `gh pr merge` anyway, GitHub merges the commit it already holds remotely and the rebase-local
   work is silently ABSENT from the base while every log line reads success. The push is part of the
   merge: it must succeed (`--force-with-lease`) BEFORE the merge call. Then prove the landing from
   the base, not from the merge result — `git show origin/<base>:<path> | grep <marker>` for a string
   only your commit introduces. If the marker is missing, re-land the work as its own branch and PR
   (cherry-pick onto a fresh branch cut from the base); never force-push the shared base to repair it.
7. Repeat. Each later PR's diff should show only its own files.

## Variant: a repo with NO PR path (direct push, private plan)

Some repos cannot use the stack above at all: on a private plan branch protection and rulesets do
not exist, so no check can be required and the documented ship path is a direct push to the base.
The PARTITION discipline is unchanged — it is what makes the landing safe — but the mechanics are
local integration rather than a PR queue:

1. Cut every lane from the same base into its own worktree/branch (one lane, one worktree).
2. **Verify each lane's file list before it is merged**, not after:
   `git show --name-only --format= <sha>` must be exactly the paths that lane was allowed to touch.
   A lane that swept a sibling's files in is invisible in a gate result and obvious here.
3. Integrate as `--no-ff` merges of the lane branches onto the base, resolving by INTENT (both
   entries for a registry, merged content for docs, regenerate for generated output) — the same
   conflict rules as the PR path.
4. **Re-run the FULL gate set on the merged tree before pushing.** The merge is a new tree nobody
   has verified, and the integrated count is usually HIGHER than any lane's alone (502 vs 453 in
   the measured case) — a number that only makes sense once you know the lanes were each green
   separately. A lane's green does not transfer to the merge.
5. Push once and deploy once. N lane commits are not N pushes, and stacking deploys on a flaky
   deploy path multiplies the failure surface for no benefit.
6. **Do not rebase a branch that already contains the base — check ancestry and push instead.**
   Once lanes have been merged into an integration branch, `git rebase origin/main` replays commits
   and destroys the merge's shape, re-litigating conflicts the merge had already resolved by hand.
   `git merge-base --is-ancestor origin/main HEAD` returning true means there is nothing to replay:
   push as-is. See the rule of the same name in SKILL.md for the commands.

## When landing is blocked on a shared runner

A repo with ONE self-hosted runner queues every job, including the deploy for the merge you just
pushed. `steps=0` with an empty `runner_name` is a QUEUE, not a failure: do not re-push, and do not
call the deploy broken. Diagnose with
`gh api repos/<owner>/<repo>/actions/runs/<id>/jobs --jq '.jobs[]|{name,status,runner_name,steps:(.steps|length)}'`
and `gh api repos/<owner>/<repo>/actions/runners`.

- Cancel ONLY your own superseded runs — the PR runs for branches you already merged. Cancelling a
  sibling lane's run throws away work nobody asked you to discard, and it is the same class of loss
  the stack exists to prevent.
- Probe the LIVE bytes before deciding to deploy by hand: a bounded wait frequently ends after the
  queued deploy already ran, and the served page is the evidence, not the run's status. Re-deploying
  an identical tree is harmless but unnecessary, and it is not what unblocked anything.
- If the deploy for the merge is still pending after a bounded wait, use the repo's OWN documented
  manual-deploy fallback instead of idling, and take it from a worktree pinned to the base:
  `git fetch`, then `git rev-list --count HEAD..origin/main` MUST be 0. Deploying from a tree that is
  behind the base DELETES live work while every page still answers 200.
- Verify on the custom domain, never the preview alias, and re-test a known redirect afterwards — a
  manual upload does not reliably remove a path an earlier deployment served.
- A brand-new path can 404 for a minute after a green deploy while the sitemap already lists it.
  Re-probe before concluding the deploy failed.

## Verifying the landed stack

- Prove the served page is the committed page by hashing both
  (`curl -sS <url> | shasum` vs `shasum <path>`) rather than re-grepping the live HTML.
- After the LAST lane lands, do the single orchestrator-owned pass over anything computed from the
  WHOLE tree (structured-data baselines, sitemaps, coverage manifests). Run it once, last, and check
  its diff moves only for the routes that actually changed.
- Re-verify the one claim each lane called a blocker yourself; a lane's blocker list is often the
  most valuable output of the batch and it is still a claim.
