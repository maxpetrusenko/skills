---
name: "source-command-github-pr-reviewer"
description: "Perform a structured review of a GitHub pull request or branch"
---

# source-command-github-pr-reviewer

Use this skill when the user asks to run the migrated source command `github-pr-reviewer`.

## Command Template

Use any provided command arguments as the PR number, URL, or branch hint.

Output findings first, ordered by severity:
1. Bugs / regressions
2. Missing tests
3. Risky design choices
4. Performance / security concerns
5. Brief summary after findings

Use `gh` when possible.
