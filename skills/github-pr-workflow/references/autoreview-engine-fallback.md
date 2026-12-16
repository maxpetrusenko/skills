# Autoreview engine fallback recipe

The Hermes autoreview skill at
`/Users/maxpetrusenko/.hermes/state/agentic-tool-watch/runs/20260605-0808-morning-summary-autoreview/skills/autoreview/scripts/autoreview`
runs LLM-based code review against a local repo checkout. It supports three engines: `codex`, `claude`, `droid`. All three can be unavailable at once.

## Engine failure modes (observed 2026-06-17)

| Engine | Failure mode | How to detect | Recovery |
|---|---|---|---|
| `codex` | Monthly usage limit on the OpenAI account | stderr: `ERROR: You've hit your usage limit. ... try again at <DATE>.` | Wait for reset or buy credits |
| `claude` | Credit balance too low / API key invalid | stderr: `Credit balance is too low` or `401 Invalid authentication credentials` | Top up credits; check `ANTHROPIC_API_KEY` env |
| `droid` | `FACTORY_API_KEY` not set | stderr: `Authentication failed. Please log into Factory or set a valid FACTORY_API_KEY environment variable.` | `export FACTORY_API_KEY=...` |

## Pre-flight check (run before dispatching agents)

```bash
# Are the binaries even installed?
which codex claude 2>&1
# Quick auth probe (codex)
codex exec --help 2>&1 | head -3
# Quick auth probe (claude) — needs ANTHROPIC_API_KEY or a configured login
claude --version 2>&1
# Quick env probe
echo "ANTHROPIC_API_KEY set: $([ -n "$ANTHROPIC_API_KEY" ] && echo yes || echo no)"
echo "FACTORY_API_KEY set: $([ -n "$FACTORY_API_KEY" ] && echo yes || echo no)"
```

If all three engines fail cleanly (no infrastructure issue, just auth/credit), expect review output to be empty. Don't dispatch agents that depend on autoreview unless you've confirmed at least one engine works.

## When all engines are down — switch to manual review

For each PR that was supposed to get autoreview'd, instead produce a manual review file at `/tmp/pr_status/{pr}.manual-review.md` containing:

```markdown
# {repo}#{number} — Manual Review (autoreview unavailable)

## Actual diff
`git diff origin/<baseRefName>...HEAD --shortstat` from local checkout
<file by file diffstat>

## What the PR does
<1-2 sentence summary based on diff>

## Review (manual, since autoreview engines all 401/limit)

### Correctness
<Does the implementation match the stated intent?>

### Real findings
- **P{0,1,2,3} — {file}:{line}**  
  {Issue description}
  {Suggested fix}

### What I cannot assess
- Type-safety, error handling, performance, design tradeoffs

## Recommendation
APPROVE / NEEDS FIXES / DO NOT PUSH / CLOSE

## To push
<exact git command sequence>
```

## Limits of manual review (be honest about it)

- Cannot assess type-safety without static analysis
- Cannot run the test suite to confirm "fix X works"
- Cannot assess security smells beyond the obvious (no authz check, hardcoded secret)
- Will miss subtle refactor regressions that autoreview's whole-file context catches
- Will be slower per-PR than autoreview but more honest

## When to wait vs fall back

- If Max is online and can authorize a codex credit top-up: wait, dispatch agents, re-run
- If Max is offline or task is urgent: fall back to manual review immediately
- If the PR is small (<200 LOC of real change): manual review is fine
- If the PR is large (>1000 LOC): manual review is unreliable; either wait for engines or recommend split

## Reporting engine failure to the user

When all engines fail, surface this clearly in the rollup:
```
AUTOREVIEW UNAVAILABLE — all 3 engines returned auth/rate/credit errors:
  codex: usage limit, resets YYYY-MM-DD
  claude: credit balance too low (or 401)
  droid: FACTORY_API_KEY not set
Switched to manual review for {N} PRs. Files at /tmp/pr_status/{pr}.manual-review.md.
Re-dispatch once credits are back.
```
