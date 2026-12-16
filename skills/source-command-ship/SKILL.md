---
name: "source-command-ship"
description: "Run the installed gstack ship workflow for release readiness"
---

# source-command-ship

Use this skill when the user asks to run the migrated source command `ship`.

## Command Template

Use SlashCommand() to call `/gstack-ship` with any provided arguments.

Goal: run the release gate and prepare the branch for PR / ship with evidence.
