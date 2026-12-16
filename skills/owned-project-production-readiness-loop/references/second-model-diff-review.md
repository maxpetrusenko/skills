# Second-Model Diff Review

## When to Use

No `autoreview` / `gstack-review` binary is installed, or you want an independent read of a diff you wrote yourself. The point is a severity-gated verdict that a later pass can be compared against, not a chatty critique.

## Procedure

1. **Probe the engine once, cheaply.** `claude -p "Reply with exactly: PROBE_OK"`. One probe. If it fails, record the degraded lane and fall back to a manual read; do not retry auth mid-loop.
2. **Write the diff to a file.** `git diff origin/main...HEAD > <abs>/x.diff`. Keep the diff and every result file in absolute scratch paths.
3. **Fix the output contract in the prompt** so passes are comparable:

   ```
   VERDICT: APPROVE | APPROVE_WITH_NITS | REQUEST_CHANGES
   BLOCKING:
   - <file:line> <issue> <why it matters> <fix>
   NON_BLOCKING:
   - <file:line> <issue>
   TESTS_GAPS:
   - <what is untested that matters>
   ```

   Add: cite file:line, do not restate the diff, do not invent problems — say APPROVE if the code is sound.
4. **Feed verified facts and forbid re-reporting them.** A diff-only reviewer guesses at infrastructure. Put the truths you already checked under a `VERIFIED FACTS (do not re-report these as blocking)` heading: which runner labels the repo already uses, which statuses actually appear in the real data, the runtime version floor, whether a flag is exercised. This removes most false BLOCKING without weakening the review.
5. **Run with output to a file; never pipe it through a truncating filter.**

   ```bash
   claude -p "$(cat prompt.txt)" < x.diff > result.txt 2>&1
   ```

   The verdict and BLOCKING list are at the head, so load the result with `read_file`; piping the run through a truncating filter loses exactly the part you need. A foreground timeout near the cap can promote the call to a background process, so set the timeout under the cap, or poll and `sleep` between polls (a background poll can return immediately).
6. **Disposition every finding in one of three buckets**, and put the table in the PR body:
   - **fix** — with a red-first test that fails on the current code;
   - **reject** — with the repo evidence that disproves it (`grep -l` across workflows, a green run, the real data's distinct values);
   - **accept** — state the rationale and the bound.
7. **Bound the loop.** Each fix can surface the next nit; the review can run for many passes. Fix gate-integrity defects (a gate that can pass on bad data) and crash paths; accept cosmetic and coverage-only nits with a written rationale. Stop at `APPROVE_WITH_NITS` with an empty BLOCKING.

## Pitfalls

- A reviewer will propose a numeric threshold where an explicit rule is better ("surface invalid lines above some threshold"). Prefer a rule with a mechanism: fail on any unparseable line beyond one tolerated truncated tail, because an append-only log can legitimately be caught mid-write.
- Findings about *your tests* outrank findings about style. "This test would pass on a broken implementation" is a real hole; "this variable name is terse" is not worth a commit.
- Anything the reviewer says about runners, credentials, deployed state or git history is a hypothesis — it only saw the diff. Verify before acting, and record the refutation so the next pass does not repeat it.
- The same defect class usually appears more than once. When a reviewer finds `0` counted as a real measurement, check `NaN`, negatives and string numerics in the same predicate before declaring the fix done.
