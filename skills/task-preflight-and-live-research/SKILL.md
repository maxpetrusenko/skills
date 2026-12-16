---
name: task-preflight-and-live-research
description: Before non-trivial or fast-moving tasks, run local skill preflight, inspect likely online skills/tools, and optionally spawn a focused research subagent to gather latest updates before implementation.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [skills, preflight, discovery, subagent, web-research, planning]
---

# Task Preflight and Live Research

Use this skill before starting non-trivial work, especially when:
- the domain changes rapidly
- MCP servers, tools, agent frameworks, or provider APIs may have changed
- there may be relevant skills outside the currently installed Hermes set
- subagents will be used and you want the parent to prepare the right context first

## Goal

Keep execution context clean while reducing missed updates.

The parent/orchestrator agent should:
1. discover relevant local and online skills/tools first
2. decide what to install/load
3. optionally gather latest external updates with a focused research subagent
4. save durable/reusable findings into the LLM Wiki when applicable
5. only then spawn implementation/review subagents

For Max's non-trivial tasks, preflight is the default lane, not an optional nicety: run skill discovery early, use subagents by default for separable research/implementation/review work, and preserve reusable findings in the shared LLM Wiki rather than leaving them only in chat.

## Local helper

Run the local helper first:

```bash
~/.hermes/scripts/skill-preflight "<task description>"
```

This checks:
- installed Hermes skills in `~/.hermes/skills/`
- local cloned registry at `/Users/maxsmacmini/Desktop/Projects/maxp-skills/skills`
- `skills.sh` via `hermes skills search`
- GitHub repo search for agent/skill/MCP/CLI candidates

Helper docs:
- `~/.hermes/scripts/README-skill-preflight.txt`

## Workflow

### 1. Preflight
- Run `skill-preflight` on the actual task description.
- Extract the top local matches, top `skills.sh` candidates, and any relevant GitHub repos.
- Prefer already installed/local skills first.
- If the helper errors because the `hermes` CLI is not present in `PATH`, treat that as a tooling-environment gap rather than a task blocker: continue with installed/local skill matches and any direct web/GitHub discovery you still have.

### 2. Decide scope
- If current installed/local skills cover the task, proceed with those.
- If a promising online skill exists, inspect it before installing.
- If the area is fast-moving or vendor-specific, do live research before implementation.

### 3. Live research via subagent
Spawn a focused subagent when the task needs latest information.

Recommended prompt shape:
- goal: research latest best practices, current APIs, active tools, recent changes, or competing implementations for the exact task
- toolsets: `web` or `browser` depending on the task
- output: concise summary + links + specific recommendations

Good targets for live research:
- MCP servers
- OAuth/browser automation workflows
- provider API changes
- fast-moving agent tooling
- new open-source repos that may solve the task directly

### 4. Install or load selectively
- Install only the minimum useful skills.
- Avoid bulk installation.
- Keep prompt context small and relevant.

### 5. Execute
- After discovery/research, spawn implementation/review subagents.
- Pass the discovered skill names, repo links, or key findings in the child context.

### 6. Preserve what proved useful
After a skill or workflow succeeds:
- keep the skill installed if broadly useful
- patch/update it if it was incomplete
- save a local Hermes skill when the workflow is durable and recurring

## Heuristics

### Prefer local first
Use this order by default:
1. installed Hermes skills
2. local maxp-skills registry
3. `skills.sh`
4. GitHub repos / web discovery

### Spawn live research when
- the task references a vendor product, API, or integration
- the task depends on the "best current" tool
- the task involves auth, browser automation, MCP, or model/provider changes
- the task is likely affected by changes in the last few weeks

### Avoid unnecessary research when
- the task is stable and already covered by installed skills
- the task is simple, local, and not ecosystem-sensitive

## Notes

- The parent should do discovery first; children should stay narrow.
- This reduces duplicated searching and keeps subagent context clean.
- For this user, prefer subagents more often because they reduce context pollution and information loss.
