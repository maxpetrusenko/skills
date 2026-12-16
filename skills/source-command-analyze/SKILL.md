---
name: "source-command-analyze"
description: "Run a structured consistency, quality, and risk checkpoint on current work"
---

# source-command-analyze

Use this skill when the user asks to run the migrated source command `analyze`.

## Command Template

Use any provided command arguments if present.

Return:
1. What changed
2. What is consistent vs inconsistent
3. Missing tests or verification
4. Risks, regressions, and incomplete edges
5. Recommended next actions

Prefer concrete findings over generic praise.
