# Auditing whether a repo's CI actually blocks a breaking change

The question to answer is never "are there tests?" — it is "if I push something that breaks, what stops it reaching production?". Answer it from the workflow files plus the Actions API, and answer it PER SURFACE (each deploy target has its own path).

## 1. Enforcement: can a check be required at all?

    gh api repos/<owner>/<repo> --jq '{private,visibility}'
    gh api repos/<owner>/<repo>/branches/main/protection
    gh api repos/<owner>/<repo>/rulesets

A 403 `Upgrade to GitHub Pro or make this repository public` on the last two means branch protection and rulesets do not exist: no check can be required, and a direct push to main is unblockable. Everything else then rests on the DEPLOY being fail-closed, because the MERGE cannot be. Say that plainly instead of implying the tests protect main.

## 2. Trigger and job graph, per workflow

Read `origin/main`'s copy, not the working tree — a long-lived checkout can sit dozens of commits behind while its files look current:

    git show origin/main:.github/workflows/<file> | sed -n '1,60p'      # on:, concurrency, comments
    git show origin/main:.github/workflows/<file> | grep -nE '^  [a-z-]+:|^    name:|^    if:|^    needs:|^    runs-on:'

The `if:`/`needs:` lines are the whole answer; the prose comments are often stale (see §7).

## 3. The question that decides everything: is the gate IN the deploy path?

Find the job that actually deploys, then classify:

| shape | verdict |
|---|---|
| gate steps earlier in the SAME job as the deploy | fail-closed. A failing gate aborts before the deploy step runs; production keeps the previous build. |
| separate job in the same workflow, deploy has `needs: <gate job>` | fail-closed. |
| gate in a SIBLING workflow triggered by the same event | gates nothing. The two workflows run in parallel; one being red does not stop the other. |
| separate job, no `needs:` | gates nothing. |
| gate runs only on `workflow_run` of the deploy | post-hoc. It reports, it does not prevent. |

"Gates (unit, typecheck, lint)" as its own workflow that runs on the same push as the deploy workflow is the classic false sense of safety: both are green-looking runs of "CI", and only one of them is on the path to production.

## 4. Did a deploy already run from a pull request?

    gh run list --event pull_request --limit 20 --json workflowName,databaseId,conclusion,headBranch
    gh run view <id> --json jobs --jq '.jobs[] | .name + " -> " + (.conclusion // "n/a")'
    gh run view <id> --json jobs --jq '.jobs[].steps[] | "\(.conclusion)  \(.name)"'

Read the STEPS, never the job conclusion. A job can be red overall because a sibling test failed while `Deploy to ...` inside it succeeded — the deploy already happened. Secrets are available to PRs opened from branches in the SAME repo (not forks), so a `pull_request` trigger combined with a deploy step is a production write from an unmerged branch.

## 5. What did a bad deploy actually ship?

    git diff --stat origin/main..<pr-head-sha> -- <deployed-dir>/
    git cat-file -e <sha>:<path> && echo PRESENT || echo ABSENT
    curl -s -o /dev/null -w '%{http_code} %{size_download}\n' -L <url>

An empty diff means the PR branch had no net change to the deployed tree (the deploy was a no-op — still a bug, but not yet a visible one). A diff full of DELETIONS means the branch is BEHIND main and the deploy ROLLED PRODUCTION BACK: the deployed directory lost files main had gained since the branch was cut. `git cat-file -e` on the PR sha proves a specific page was absent from what shipped; the curl on the live URL proves the surface is up now.

## 6. Bound the timeline

    gh run list --workflow "<name>" --event push --limit 10 --json databaseId,conclusion,headSha,createdAt

Pair each deploy run with the commit it deployed. A failed publish run for the commit that would have restored the content is what extends the bad window; the next green push run closes it. Report the window, not just the defect.

## 7. Stale workflow headers are a documentation defect

A workflow's header comment describes the design as it was when written. Repos that migrate runners or build hosts (GitHub-hosted → self-hosted → ssh-and-build-on-a-host) leave the header asserting the old arrangement, including claims like "nothing is built on the VPS". Grep the `run:` blocks before repeating any header claim back to the user.

## 8. Report shape

Per surface, state three things: which gates exist, whether they are in the deploy path, and whether a merge can be blocked at all. Then name the specific fix with the file and job it goes on (`if: github.event_name == 'push' && github.ref == 'refs/heads/main'` on the deploying job; a `gates` job with `needs:` wiring in the workflow that deploys). "Tests pass" is not "breaking changes cannot ship"; a green deploy job proves the artifact shipped, never that anything was tested.
