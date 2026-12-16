---
name: runtime-debugging-tools
description: "Use when attaching interactive language/runtime debuggers from Hermes: Python pdb/debugpy, Node.js --inspect/Chrome DevTools Protocol, breakpoints, stack inspection, and remote debug sessions."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [debugging, debugpy, pdb, node-inspect, chrome-devtools, breakpoints]
    related_skills: [systematic-debugging, python-debugpy, node-inspect-debugger]
---

# Runtime Debugging Tools

## Overview

Use this umbrella when the work requires attaching a live debugger or debugger protocol rather than only reading logs or adding print statements. It absorbs the former Python and Node debugger skills into one class-level tool workflow.

Keep this distinct from `systematic-debugging`: that skill is the investigation discipline; this skill is the mechanics of live runtime inspection.

## When to Use

- The user asks to step through Python or Node code.
- A bug requires breakpoints, stack/frame inspection, variable inspection, or live expression evaluation.
- You need to attach to a running Python process with debugpy or a Node process with `--inspect` / Chrome DevTools Protocol.
- Tests or servers need a controlled pause point to understand state.

Do not use for simple failing tests where reading the traceback and code is enough. Do not leave debug ports exposed on public interfaces.

## Lanes

### Python pdb/debugpy lane

Use `pdb` for local interactive stepping and `debugpy` when you need a DAP-compatible attach flow. Keep ports bound to localhost unless explicitly tunneling in a trusted environment. Add breakpoints surgically and remove them after the investigation.

Former root: `python-debugpy`.

### Node --inspect / CDP lane

Use Node's `--inspect`/`--inspect-brk` plus Chrome DevTools Protocol tooling when the bug is in Node/JS runtime behavior, async stacks, server startup, or browserless JS execution. Verify the debug WebSocket URL and do not rely on DevTools UI if CLI/CDP can answer the question.

Former root: `node-inspect-debugger`.

## Common Workflow

1. Use `systematic-debugging` first to define the hypothesis and target function/path.
2. Start the process/test in a debug mode with the narrowest reproduction.
3. Attach locally, set breakpoint(s), and step only until the target state is visible.
4. Record the real stack, variables, and branch decisions.
5. Stop the debug session and remove temporary breakpoints/instrumentation.
6. Apply a minimal fix and rerun the original failing command.

## Common Pitfalls

1. Opening debug ports on `0.0.0.0` or a public host.
2. Debugging an unreproducible broad server flow instead of a small test/path.
3. Forgetting to remove `breakpoint()`, `debugger`, or debug flags.
4. Treating live variable state as proof without rerunning the failing test.

## Verification Checklist

- [ ] Reproduction and hypothesis identified.
- [ ] Debug port/process scoped locally.
- [ ] Stack/variable observations recorded from real debugger output.
- [ ] Temporary instrumentation removed.
- [ ] Original failing command rerun after the fix.
