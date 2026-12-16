---
name: "source-command-github-issue-fixer"
description: "Read a GitHub issue, plan the fix, implement it, verify it, and prepare PR notes"
---

# source-command-github-issue-fixer

Use this skill when the user asks to run the migrated source command `github-issue-fixer`.

## Command Template

Use any provided command arguments as the issue number, URL, or reference.

Workflow:
1. Read the issue with `gh`
2. Clarify scope and acceptance criteria
3. Inspect relevant code
4. Produce a short plan
5. Implement the fix
6. Run verification
7. Draft PR notes

If `gh` auth or issue access is missing, stop and say exactly what is blocked.
