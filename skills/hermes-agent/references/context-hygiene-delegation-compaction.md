# Parent-context hygiene for Hermes delegation and compaction

Session signal: Max objected that the parent/orchestrator was summarizing too often and carrying too much research/search/skill-finding context. Desired shape: parent stays mostly empty; workers do research and return compact evidence or artifacts.

## Durable lesson

Use the parent as router/synthesizer, not as the research transcript.

Delegate when the task involves:
- web/search/research loops
- docs reconnaissance
- large file scans
- skill discovery or broad skill-library inspection
- independent security/design/code-review lanes
- anything likely to produce bulky intermediate tool output

The parent should keep only:
- task routing decisions
- compact worker summaries
- artifact paths/URLs/IDs
- decisive evidence snippets
- final synthesis and verification results

## Configuration pattern

For Max's local Hermes, a better default for avoiding frequent compaction was:

```yaml
compression:
  enabled: true
  threshold: 0.75       # avoid early 0.38-style compaction
  target_ratio: 0.3
  protect_last_n: 8     # avoid protecting a huge recent tail
  protect_first_n: 3

delegation:
  max_iterations: 60
  child_timeout_seconds: 420
  max_concurrent_children: 4
  max_spawn_depth: 1
  orchestrator_enabled: false
  default_toolsets:
    - terminal
    - file
    - web
    - search
    - skills
```

These are not universal constants. The durable principle is: later compression, smaller protected tail, bounded leaf workers, and enough worker toolsets to do research without parent-side tool spam.

## Why compaction still appears with subagents

`delegate_task` isolates child intermediate tool calls, but not everything becomes free:

1. Child agents can compact their own context. UI lines like `[subagent-2] Session compressed 4 times` are often worker-local, not parent-local.
2. Each worker's final JSON summary still enters the parent conversation. Four verbose summaries can still fill parent context.
3. Existing sessions/gateway workers may keep old imports/config until a fresh session or gateway restart.
4. Nested delegation (`role=orchestrator`, high `max_spawn_depth`) can multiply worker-local compaction and result size.

## Operational pattern

When spawning workers, instruct them to return:
- 3–7 bullets max
- exact artifact path or URL for full findings
- confidence / caveats
- source/evidence pointers only, not pasted transcripts

For bigger research, have workers write a report file under a stable path and return only the path plus short digest. This is the closest current approximation to "artifact-only delegation" until Hermes has native delegate result modes.

## Pitfalls

- Do not solve frequent compaction by only raising `max_iterations`. That masks looping and increases context churn.
- Do not make every child an orchestrator. Use flat leaf workers unless the task truly needs nested decomposition.
- Do not paste full web extracts or long skill bodies into the parent when a worker can inspect and summarize them.
- For Hermes-agent questions, currently relevant skills may still load in the parent because system policy requires it; reduce damage by delegating broad follow-up inspection and keeping the parent response compact.
